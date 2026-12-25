"""Пробный стенд Chogul (выдуманные данные, не настоящий сайт): раздаёт public/ и отвечает выдуманными данными на /api/*.
Запуск: python mock_server.py <папка public> <порт>"""
import json, sys, time, os, re
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial

# сайт лежит одним архивом site.zip: распаковываем при запуске
import zipfile, tempfile
ROOT, PORT = tempfile.mkdtemp(), int(os.environ.get('PORT') or 8900)
zipfile.ZipFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site.zip')).extractall(ROOT)
NOW = int(time.time() * 1000)
ME = {"gbox": 1, "hats": [{"i": 0, "id": "kalpak", "n": 1, "at": NOW, "from": None, "pg": True}], "hat": "kalpak", "pro": "year", "id": "u1", "name": "Канимет", "uname": "kanobro", "role": "Стартапер", "about": "Делаю платформу для стартапов в Кыргызстане.", "contact": "test@example.com", "links": ["https://t.me/kanobro"], "pro": "month", "proUntil": NOW + 20 * 86400000, "pins": ["s3"]}
ST = [
    {"id": "s1", "title": "SnapSeoul", "short": "Корейские фотобудки", "full": "Сеть корейских фотобудок в торговых центрах Бишкека: стильные кадры, рамки и печать за минуту.", "by": "Фатима А.", "own": "u2", "look": ["Инвестор", "Маркетолог"], "cat": "Торговля", "city": "Бишкек", "ts": NOW - 86400000, "members": 3, "pay": [{"t": "bank", "v": "MBank +996 700 000 000"}], "invs": [{"id": "i1", "uid": "u3", "name": "Азамат", "amount": 50000, "cur": "сом", "st": "confirmed", "ts": NOW - 3600000}], "promo": {"until": NOW + 3 * 86400000, "views": 120, "clicks": 14}, "bp": True},
    {"id": "s5", "title": "Bishkek Bikes", "short": "Прокат велосипедов", "full": "Прокат.", "by": "Канимет", "own": "u1", "look": ["Инвестор"], "cat": "Транспорт", "city": "Бишкек", "ts": NOW - 5 * 86400000, "members": 1},
    {"id": "s2", "title": "Сэндвичи сандо", "short": "Вкусный перекус", "full": "Японские сэндвичи сандо навынос. Ищем дизайнера упаковки и бизнесмена-партнёра.", "by": "Эрлан Б.", "own": "u3", "look": ["Бизнесмен", "Дизайнер"], "cat": "Доставка", "city": "Ош", "ts": NOW - 2 * 86400000, "members": 1, "promo": {"until": NOW + 86400000, "views": 5, "clicks": 1}},
    {"id": "s3", "title": "AppleCatch", "short": "Устройство для сбора фруктов", "full": "Устройство, которое помогает собирать фрукты с высоких веток без лестницы.", "by": "Канимет", "own": "u1", "look": ["Инвестор", "Студент"], "cat": "Сельское хозяйство", "city": "Каракол", "ts": NOW - 3 * 86400000, "members": 2, "pay": [{"t": "card", "v": "4169 0000 0000 0000"}, {"t": "cash", "v": ""}], "media": [{"id": "md1", "type": "image/png", "name": "a.png"}, {"id": "md2", "type": "image/png", "name": "b.png"}], "invs": [{"id": "i9", "uid": "u3", "name": "Азамат", "amount": 1000, "cur": "сом", "st": "pending", "ts": NOW}]},
    {"id": "s4", "title": "KG Tutor", "short": "Онлайн-репетиторы для школьников из регионов", "full": "Платформа репетиторов.", "by": "Айгерим К.", "own": "u4", "look": ["Преподаватель", "IT-специалист"], "cat": "Репетиторство", "city": "Нарын", "ts": NOW - 4 * 86400000, "members": 5, "promo": {"until": NOW + 86400000, "views": 2, "clicks": 0}},
]
GROUP = {"title": "AppleCatch", "members": [{"id": "u1", "name": "Канимет", "uname": "kanobro", "owner": True}, {"id": "u2", "name": "Фатима А.", "uname": "fatima", "pro": True}, {"id": "u3", "name": "Эрлан Б.", "uname": "erlan"}],
         "messages": [{"k": "m1", "from": "u2", "name": "Фатима А.", "text": "Привет! Когда созвон по прототипу?", "ts": NOW - 600000},
                      {"k": "m2", "from": "u1", "name": "Канимет", "text": "Давай завтра в 15:00 @fatima", "ts": NOW - 300000},
                      {"k": "m3", "from": "u3", "name": "Эрлан Б.", "text": "Подготовлю расчёты по себестоимости к встрече", "ts": NOW - 120000}],
         "pins": [], "owner": True, "admin": True, "mute": False, "meta": {"photo": None, "desc": "", "perm": {"info": False, "media": True}, "slow": 0}}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
tgv = lambda x: None  # вход через Telegram на стенде не нужен
import guest, threading, demo
demo.fill(ST)
LOCK = threading.RLock()
BODY = {}
BAN = {"u2": None}
EVGO = {"me": False}
LIM = {"u2": {"until": NOW + 20 * 3600000}}
MODE = {"banned": False}
SENT = {}  # отправленное с пробного аккаунта: живёт, пока стенд не перезапущен
def route(m, p):
    p = p.split("?")[0]
    if p == "events/ev1" and m == "PUT":
        nb = BODY.get("b", {}); nr = [z for z in (nb.get("plan") or []) if isinstance(z, dict)]; ol = EVGO.get("plan", PLAN0); lg = nb.get("lang") or "ru"
        EVGO["plan"] = [{"t": z.get("t"), "l": dict(ol[i]["l"] if len(ol) == len(nr) else {}, **{lg: z.get("x")})} for i, z in enumerate(nr)]
        ED = EVGO.setdefault("ed", {}); ED.update({k: nb[k] for k in ("title", "place", "when", "seats") if k in nb}); dl = dict(ED.get("descL") or {"ru": "Питчи стартапов и знакомство с инвесторами."}); dl[lg] = nb.get("desc", ""); ED["descL"] = dl; ED["desc"] = dl.get("ru") or nb.get("desc", "")
        return {"ok": True, "event": dict(ED, plan=EVGO["plan"]), "told": 0}
    if p == "events": return {"events": [dict({"id": "ev1", "plan": EVGO.get("plan", PLAN0), "title": "Chogul Meetup · зима", "when": NOW + 20 * 86400000, "place": "Бишкек, коворкинг", "desc": "Питчи стартапов и знакомство с инвесторами.", "price": 200, "going": 12 + EVGO["me"], "me": EVGO["me"], "entry": "pass", "pass": 13 if EVGO["me"] else None, "tc": "0123456789abcdef" if EVGO["me"] else None}, **EVGO.get("ed", {}))]}
    if p == "events/ev1/check": was = EVGO.get("in"); ok = BODY.get("b", {}).get("c") == "0123456789abcdef" and EVGO["me"]; EVGO["in"] = (was or NOW) if ok else was; return {"st": ("was" if was else "in") if ok else "bad", "at": was or NOW, "n": 13, "user": {"id": "u1", "name": "Канимет"}}
    if p == "events/ev1/go": EVGO["me"] = not EVGO["me"]; return {"ok": True}
    if p.startswith("startups/public/"):
        y = [z for z in ST + list(guest.OWN) if z["id"] == p[16:]]
        return {"startup": {"id": y[0]["id"], "title": y[0]["title"], "short": y[0].get("short", ""), "look": y[0].get("look", [])}} if y else (404, {"error": "notfound"})
    if p == "events/public/ev1": return {"event": {"id": "ev1", "title": "Chogul Meetup · зима", "when": NOW + 20 * 86400000, "place": "Бишкек, коворкинг", "desc": "", "price": 200, "going": 12}}
    if p == "notifs": return {"items": [{"k": "inv", "n": "Азамат", "a": "1000 сом", "t": "AppleCatch", "sid": "s3", "ts": NOW - 60000}, {"k": "news", "text": "Добавили уведомления!", "ts": NOW - 120000}, {"k": "payok", "a": "Pro на месяц", "ts": NOW - 9000000}, {"k": "req", "n": "Айгерим К.", "t": "AppleCatch", "sid": "s3", "ts": NOW - 99000000}], "seen": NOW - 100000}
    if p == "payimg": return {"id": "q%d" % int(time.time() * 1000)}
    if m == "PUT" and re.match(r"startups/[^/]+/media/[^/]+$", p) and "at" in (BODY.get("b") or {}):
        L = demo.P.get(p.split("/")[1], []); j = next((i for i, z in enumerate(L) if z["id"] == p.split("/")[3]), -1)
        if j >= 0: z = L.pop(j); L.insert(max(0, min(len(L), int(BODY["b"]["at"] or 0))), z)
        return {"media": L}
    if p.startswith("startups/") and m == "PUT" and p.count("/") == 1:
        sid = p.split("/")[1]
        for s in ST:
            if s["id"] == sid: s.update({k: v for k, v in BODY.get("b", {}).items() if k in ("title", "short", "full", "look", "cat", "city", "links", "logo", "pay", "need", "priv", "hidM", "hidP", "ronly")})
        return {"ok": True}
    if p == "__lim": ME["lim"] = None if ME.get("lim") else {"until": NOW + 20 * 3600000}; return {"lim": ME["lim"]}
    if p == "__ban": MODE["banned"] = not MODE["banned"]; return {"banned": MODE["banned"]}
    if p == "config": return {"google": None, "sms": False, "firebase": None}
    if p == "auth/check": return {"exists": "555" in BODY.get("b", {}).get("contact", "")}
    if p == "auth/sms/verify": return {"ticket": "tk", "phone": "+996700123456"} if BODY.get("b", {}).get("idToken") == "ok" else (401, {"error": "code"})
    if p == "auth/telegram":
        g = tgv(BODY.get("b", {}).get("initData", ""))
        if not g: return (401, {"error": "telegram"})
        if g["id"] == 1: return {"token": "x", "user": ME}
        return {"ticket": "tk", "name": g["name"]}
    if p == "register": return {"token": "x", "user": ME}
    if MODE["banned"]: return (403, {"error": "banned", "until": NOW + 7 * 86400000, "reason": "Мошенничество"})
    if p == "admin/users": return {"users": [{"id": "u2", "name": "Фатима А.", "uname": "fatima", "role": "Инвестор", "ts": NOW - 3600000, "ban": None, "refs": 3, "same": ["Эрлан Б."], "proInfo": {"plan": "month", "until": NOW + 20 * 86400000}}, {"id": "u3", "name": "Эрлан Б.", "uname": "erlan", "role": "Бизнесмен", "ts": NOW - 2 * 86400000, "ban": {"until": 0, "reason": "Спам"}, "proInfo": None}]}
    if p == "users/u2/pro": return {"ok": True}
    if p == "admin/stats": return {"users": 1234, "d1": 5, "d7": 48, "d30": 210, "pro": 12, "banned": 2, "multi": 2, "refs": 5, "startups": 87, "startups7": 9, "buys": {"approved": 17, "pending": 3, "sum": 214.83, "pro": 13, "promo": 4, "d30": 6}}
    if p == "reports": return {"reports": [{"cat": "Мошенничество", "sub": "Ложные финансовые обещания", "comment": "Обещает 300% за месяц", "ts": NOW - 7200000, "by": {"id": "u3", "name": "Эрлан Б."}, "target": {"id": "u2", "name": "Фатима А.", "ban": BAN["u2"], "lim": LIM["u2"], "plat": False}}]}
    if p == "users/u2/lim": LIM["u2"] = None; return {"ok": True}
    if p == "users/u2/ban":
        if m == "DELETE": BAN["u2"] = None; return {"ok": True}
        BAN["u2"] = {"until": NOW + 7 * 86400000, "reason": "Мошенничество"}; return {"ok": True, "ban": BAN["u2"]}
    if p == "hats/gbox":
        import random
        W = {"grad": 11, "helm": 10, "bulb": 10, "chef": 10, "santa": 10, "elf": 9, "pirate": 8, "astro": 8, "kalpak": 5, "tebetei": 5, "team": 4, "tophat": 4, "laurel": 3, "halo": 2, "crown": 1}
        h = random.choices(list(W), weights=list(W.values()))[0]; ME["gbox"] = 0; ME["hats"].append({"i": len(ME["hats"]), "id": h, "n": 1, "at": NOW, "from": None}); return {"ok": True, "hat": h}
    if p == "hats/wear": ME["hat"] = BODY.get("b", {}).get("id") or None; return {"ok": True, "hat": ME["hat"]}
    if p == "me/viewers": return {"n": 12, "pro": True, "users": [{"id": "u2", "name": "Фатима А.", "uname": "fatima", "role": "Инвестор", "at": NOW - 3600000}, {"id": "u3", "name": "Эрлан Б.", "uname": "erlan", "role": "Разработчик", "at": NOW - 86400000}]}
    if p == "me/pins": ME["pins"] = BODY.get("b", {}).get("pins", []); return {"pins": ME["pins"]}
    if p == "me": return {"user": ME, "admin": True, "followers": 12, "following": 7, "refs": 2}
    if p == "startups": return {"startups": ST}
    if p == "joins": return demo.joins("u1", {"ids": ["s1"], "pending": ["s2"], "rejected": []})
    if p == "chats": return {"chats": [{"cid": "dm_u1_u2", "title": "Фатима А.", "with": "Личные сообщения", "wid": "u2", "wph": "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><rect width='10' height='10' fill='%23e08a2e'/><circle cx='5' cy='4' r='2' fill='%23fff'/></svg>", "last": "🔥", "unread": 0}, {"cid": "s1_u1", "title": "SnapSeoul", "with": "Фатима А.", "last": "Здравствуйте!", "unread": 1}], "groups": [{"sid": "s3", "title": "AppleCatch", "unread": 2, "lby": "Фатима А.", "last": "Давай завтра в 15:00"}]}
    if p == "requests": return {"requests": [{"sid": "s3", "uid": "u4", "name": "Айгерим К.", "role": "Студент", "title": "AppleCatch", "about": "Учусь на инженера."}]}
    if p == "investments/pending": return {"pending": []}
    if m == "POST" and p.endswith("/messages") and p.count("/") == 2 and p.split("/")[0] in ("chats", "gchat"):
        b, t, cid = BODY.get("b") or {}, int(time.time() * 1000), p.split("/")[1]; tx = str(b.get("text") or "")[:2000]
        if tx: L = SENT.setdefault(cid, []); L.append({"k": "%s:%d:x%d" % (cid, t, len(L)) + demo.tail("u1", cid, b), "from": "u1", "name": "Канимет", "text": tx, "ts": t}); del L[:-50]
        return {"ok": True}
    if p.startswith("gchat/") and m == "GET" and p.count("/") == 1: return dict(GROUP, meta=dict(GROUP["meta"], topics=demo.TOP.get(("u1", p.split("/")[1]), [])), messages=GROUP["messages"] + SENT.get(p.split("/")[1], []))
    if p.startswith("chats/") and p.endswith("/messages") and m == "GET": return {"messages": [{"k": "s1_u1:1:a", "from": "u2", "text": "Здравствуйте! Интересная идея.", "ts": NOW - 900000, "rx": {"👍": ["u1"]}}, {"k": "s1_u1:2:b", "from": "u1", "text": "Спасибо!", "ts": NOW - 600000, "ed": NOW - 500000, "re": {"k": "s1_u1:1:a", "name": "Фатима А.", "text": "Здравствуйте! Интересная идея."}}, {"k": "s1_u1:3:c", "from": "u2", "text": "Смотрите расчёт", "ts": NOW - 300000, "fw": {"name": "Эрлан Б."}, "rx": {"❤️": ["u1", "u2"], "😂": ["x%d" % i for i in range(1500)], "🔥": ["u3"]}}, {"k": "s1_u1:4:d", "from": "u2", "text": "🔥", "ts": NOW - 200000}, {"k": "s1_u1:5:e", "from": "u1", "text": "Отлично 👍😎 договорились!", "ts": NOW - 100000}] + SENT.get(p.split("/")[1], []), "pins": [{"k": "s1_u1:1:a", "text": "Здравствуйте! Интересная идея."}]}
    if p.startswith("chats/"): return {"ok": True}
    if p.startswith("users/"): return {"user": {"id": "u2", "name": "Фатима А.", "uname": "fatima", "role": "Инвестор", "about": "Инвестирую в ритейл.", "pro": True, "pins": ["s1"]}, "projects": [ST[0], dict(ST[2], id="s9", title="Второй проект Фатимы", own="u2")], "followers": 40, "following": 3, "isFollowing": False, "ban": BAN["u2"], "plat": False, "same": [{"id": "u3", "name": "Эрлан Б.", "role": "Бизнесмен"}], "invited": [{"id": "u4", "name": "Айгерим К.", "role": "Студент", "ts": NOW - 86400000}, {"id": "u5", "name": "Нурбек Т.", "role": "Студент", "ts": NOW - 2 * 86400000}], "invitedX": [{"id": "u6", "name": "Тест Тестов", "role": "Студент", "ts": NOW - 3600000}], "proInfo": {"plan": "month", "until": NOW + 20 * 86400000}}
    if p == "pay/info": return {"card": "MBank 0700 000 000, Канимет У.", "rate": 88, "hasQr": False}
    return {"ok": True}

BLKS, BLKN = {}, {}

GO = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Chogul</title>
<style>html,body{height:100%;margin:0}body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:linear-gradient(135deg,#7C74FF,#2B1BB0);color:#fff;font:600 20px system-ui,sans-serif;text-align:center;padding:24px;box-sizing:border-box}button{border:0;border-radius:16px;padding:14px 28px;font:inherit;background:#fff;color:#3525B8}small{font-weight:400;opacity:.85}</style>
<div id="t">Открываем Chogul…</div><small>Пробная версия: регистрация не нужна</small><button id="b" hidden onclick="go()">Ещё раз</button>
<script>
var L=localStorage,rnd=function(n){return Array.from(crypto.getRandomValues(new Uint8Array(n)),function(x){return x.toString(16).padStart(2,"0")}).join("")};
function api(p,b,t){return fetch("/api/"+p,{method:b?"POST":"GET",headers:Object.assign({"content-type":"application/json"},t?{authorization:"Bearer "+t}:{}),body:b?JSON.stringify(b):undefined}).then(function(r){return r.json().then(function(d){return{ok:r.ok,d:d}})})}
function enter(t){L.setItem("chogul_tok",t);location.replace("/")}
async function go(){var B=document.getElementById("b"),T=document.getElementById("t");B.hidden=true;T.textContent="Открываем Chogul…";
try{var k=L.getItem("chogul_tok");if(k&&k!=="x"){var me=await api("me",null,k);if(me.ok)return enter(k)}
var g=L.getItem("stand_google");if(!g){g=rnd(8);L.setItem("stand_google",g)}
var a=await api("auth/google",{credential:g});if(a.ok&&a.d.token)return enter(a.d.token);if(!a.ok)throw 0;
var n=rnd(3),q=await api("register",{ticket:a.d.ticket,name:"Гость "+(1000+parseInt(n,16)%9000),uname:"guest_"+n,role:"Инвестор"});
if(!q.ok)throw 0;enter(q.d.token)}catch(e){T.textContent="Не получилось открыть. Проверьте интернет";B.hidden=false}}
go()</script></html>"""

PLAN0 = [{"t": "18:00", "l": {"ru": "Встреча гостей"}}, {"t": "18:30", "l": {"ru": "Питчи стартапов"}}, {"t": "19:30", "l": {"ru": "Знакомство с инвесторами"}}, {"t": "20:30", "l": {"ru": "Лотерея и свободное общение"}}]

class H(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def _api(self, m):
        if not self.path.startswith("/api/"): return False
        pp = self.path[5:]; pp = pp.split("?")[0] if (pp.startswith("chats/") or pp.startswith("gchat/")) else pp; tk = (self.headers.get('authorization') or '').replace('Bearer ', '').strip(); q = self.path.partition('?')[2]; code = 200
        with LOCK:
            b = getattr(self, '_b', None) or {}; BODY['b'] = b; pq = pp.split('?')[0]; res = guest.auth(m, pq, dict(b, _q=q))
            _gu = guest.USERS.get(guest.TOK.get(tk)) if tk != 'x' else None; _me = _gu['id'] if _gu else 'u1'
            if res is None and (_gu or tk == 'x'): res = demo.first(m, pq, q, b, _me, _gu['name'] if _gu else 'Канимет', ST + list(guest.OWN))
            if res is None and re.match(r'startups/[^/]+/(people|invited)', pq):
                gu = guest.USERS.get(guest.TOK.get(tk)) if tk != 'x' else None
                res = demo.people(m, pq.split('/'), b, gu['id'] if gu else 'u1', ST + list(guest.OWN), '') if (gu or tk == 'x') else (401, {'error': 'unauthorized'})
            if res is None and pq.split('/')[0] in ('posts', 'contracts'):
                gu = guest.USERS.get(guest.TOK.get(tk)) if tk != 'x' else None
                res = demo.route(m, pq, q, b, gu['id'] if gu else 'u1', gu['name'] if gu else 'Канимет', ST + list(guest.OWN)) if (gu or tk == 'x') else (401, {'error': 'unauthorized'})
            if res is None and re.match(r'gchat/[^/]+/(topics|move)', pq):
                gu = guest.USERS.get(guest.TOK.get(tk)) if tk != 'x' else None
                res = demo.topics(m, pq.split('/'), b, gu['id'], guest.MSG.get((gu['id'], 'g', pq.split('/')[1]), [])) if gu else demo.topics(m, pq.split('/'), b, 'u1', GROUP["messages"] + SENT.get(pq.split('/')[1], [])) if tk == 'x' else (401, {'error': 'unauthorized'})
            if res is None and re.match(r'gchat/[^/]+/tasks', pq):
                gu = guest.USERS.get(guest.TOK.get(tk)) if tk != 'x' else None
                res = demo.tasks(m, pq.split('/'), b, gu['id'], gu['name'], [{"id": gu['id'], "name": gu['name']}]) if gu else demo.tasks(m, pq.split('/'), b, 'u1', 'Канимет', GROUP["members"]) if tk == 'x' else (401, {'error': 'unauthorized'})
            if res is None and tk and tk != 'x': res = guest.route(m, pq, q, b, guest.TOK[tk], ST) if tk in guest.TOK else (401, {'error': 'unauthorized'})
            if m != 'GET' and tk != 'x': guest.save()
            if res is None: res = route(m, pp)
            res = json.loads(json.dumps(res))
            if _gu and pq == 'events' and isinstance(res, dict):
                for _e in res.get('events', []):
                    if _e['id'] == 'ev1': _c = demo.GOING.get(_me); _e.update(going=12 + len(demo.GOING), me=bool(_c), tc=_c, **{'pass': 13 if _c else None})
            _z = pq.split('/'); _bk = BLKS.setdefault(tk, {})
            if len(_z) == 3 and _z[0] == 'users' and _z[2] == 'block' and not isinstance(res, list):
                (_bk.pop(_z[1], None) if m == 'DELETE' else _bk.__setitem__(_z[1], BLKN.get(_z[1], {'id': _z[1], 'name': 'Пользователь'}))); res = {'ok': True}
            elif len(_z) == 2 and _z[0] == 'users' and m == 'GET' and isinstance(res, dict) and res.get('user'): BLKN[_z[1]] = res['user']; res['iBlocked'] = _z[1] in _bk
            elif pq == 'blocks' and m == 'GET' and isinstance(res, dict): res = {'users': list(_bk.values())}
        if isinstance(res, list): code, res = res
        body = json.dumps(res, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(body))); self.end_headers(); self.wfile.write(body); return True
    def do_GET(self):
        if self.path.split("?")[0] == "/go":
            # QR на презентации: у каждого телефона свой пробный аккаунт инвестора без регистрации (только тест-стенд); повторный заход — в тот же аккаунт
            b = GO.encode()
            self.send_response(200); self.send_header("content-type", "text/html; charset=utf-8"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        if self.path.split("?")[0] == "/test":
            # вход на тест-стенд одной ссылкой (только тест-стенд): ставит тестовый токен и открывает приложение
            b = "<!doctype html><meta charset=utf-8><script>localStorage.setItem('chogul_tok','x');location.replace('/')</script>".encode()
            self.send_response(200); self.send_header("content-type", "text/html; charset=utf-8"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        _t = (self.headers.get('authorization') or '').replace('Bearer ', '').strip(); _g = demo.blob(self.path.split('?')[0], self.path.partition('?')[2], 'u1' if _t == 'x' else guest.TOK.get(_t)) if '/media/' in self.path else None
        if _g:
            b, ct, n = _g; self.send_response(200); self.send_header('content-type', ct if n < 2 else 'application/octet-stream'); self.send_header('x-type', ct); self.send_header('x-parts', str(n)); self.send_header('x-content-type-options', 'nosniff'); self.send_header('content-length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        dm = demo.media(self.path.split("?")[0])
        if dm:
            b, ct = dm; r = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("range") or ""); n = len(b)
            if r: x, y = int(r[1]), min(int(r[2] or n - 1), n - 1); b = b[x:y + 1]; self.send_response(206); self.send_header("content-range", "bytes %d-%d/%d" % (x, y, n))
            else: self.send_response(200)
            self.send_header("accept-ranges", "bytes"); self.send_header("cache-control", "max-age=86400"); self.send_header("content-type", ct); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        if "/media/" in self.path or "/payimg/" in self.path:
            import zlib, struct
            w = h = 64; raw = b"".join(b"\x00" + bytes([47, 107, 255] * w) if y % 16 < 8 else b"\x00" + bytes([255, 181, 71] * w) for y in range(h))
            def ch(tg, d): return struct.pack(">I", len(d)) + tg + d + struct.pack(">I", zlib.crc32(tg + d) & 0xffffffff)
            png = b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")
            self.send_response(200); self.send_header("content-type", "image/png"); self.send_header("content-length", str(len(png))); self.end_headers(); self.wfile.write(png); return
        if not self._api("GET"):
            self.path = self.path.split("?")[0]
            if self.path in ("/", "/index.html"):
                b = open(os.path.join(ROOT, "index.html"), "rb").read() + guest.HINT.encode()
                self.send_response(200); self.send_header("content-type", "text/html; charset=utf-8"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            super().do_GET()
    def do_POST(self):
        n = min(int(self.headers.get("content-length") or 0), 6000000); raw = self.rfile.read(n)
        try: self._b = json.loads(raw or b"{}")
        except Exception: self._b = {}
        self._api("POST")
    def do_PUT(self):
        n = min(int(self.headers.get("content-length") or 0), 6000000); raw = self.rfile.read(n)
        try: self._b = json.loads(raw or b"{}")
        except Exception: self._b = {}
        self._api("PUT")
    def do_DELETE(self):
        n = min(int(self.headers.get("content-length") or 0), 6000000); self.rfile.read(n); self._api("DELETE")
    def end_headers(self):
        self.send_header("cache-control", "no-store"); super().end_headers()

ThreadingHTTPServer(("0.0.0.0", PORT), partial(H, directory=ROOT)).serve_forever()
