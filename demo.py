# Демо-данные стенда: фото и видео проектов, публикации, договоры. Всё выдумано, картинки-примеры лежат в папке media.
import os, time, re, secrets, hashlib
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")
NOW = int(time.time() * 1000); DAY = 86400000
now = lambda: int(time.time() * 1000)
J = lambda *a: [{"id": x, "type": "video/mp4" if x == "acv" else "image/jpeg", "name": x} for x in a]
P = {"s3": J("ac1", "ac2", "ac3", "acv"), "s5": J("bk1", "bk2"), "s1": J("ss1", "ss2"), "s2": J("sd1", "sd2"), "s4": J("kt1", "kt2")}
STG = {"s3": [{"t": "Чертёж и расчёты", "d": True}, {"t": "Первый прототип", "d": True}, {"t": "Испытания в саду", "d": False}], "s5": [{"t": "Договор с мэрией", "d": False}, {"t": "10 велосипедов", "d": True}], "s1": [{"t": "Первая будка", "d": True}, {"t": "Три точки в Бишкеке", "d": False}]}
def fill(ST):
    for s in ST:
        s["media"] = P.get(s["id"], [])
        if s["id"] in STG: s["stg"] = STG[s["id"]]
        if s["id"] == "s3": s["ctn"] = 1
def media(path):
    m = re.search(r"/media/([a-z0-9]+)", path)
    if not m: return None
    for e, t in ((".jpg", "image/jpeg"), (".mp4", "video/mp4")):
        f = os.path.join(D, m[1] + e)
        if os.path.exists(f): return open(f, "rb").read(), t
    return None
def post(i, a, text, mids, sp, ago, lk, cm, vw):
    t = {"s1": "SnapSeoul", "s2": "Сэндвичи сандо", "s3": "AppleCatch", "s4": "KG Tutor", "s5": "Bishkek Bikes"}
    return {"id": i, "kind": "post", "a": a, "sid": None, "ts": NOW - int(ago * DAY), "items": [{"mid": x, "type": "video/mp4" if x == "acv" else "image/jpeg"} for x in mids], "text": text, "tags": [], "sp": [{"id": s, "t": t[s]} for s in sp], "likes": lk, "liked": False, "comments": cm, "views": vw}
POSTS = [
    post("p1", "u1", "Первые испытания в саду: сняли яблоки с четырёх метров без лестницы. Ни одно не упало.", ["acv", "ac1"], ["s3"], .4, 34, 2, 210),
    post("p2", "u1", "Собрали второй прототип. Захват теперь мягкий, яблоки не бьются.", ["ac2"], ["s3"], 3, 21, 1, 148),
    post("p3", "u1", "Урожай за один день. Ищем программиста: научить захват узнавать спелые яблоки.", ["ac3"], ["s3"], 6, 47, 3, 305),
    post("p4", "u1", "Первые велосипеды на улице. Разблокировка через телефон работает.", ["bk1", "bk2"], ["s5"], 9, 15, 0, 96),
    post("p5", "u2", "Так выглядит первая фотобудка изнутри. Открываемся в январе.", ["ss1", "ss2"], ["s1"], 1, 52, 4, 390),
    post("p6", "u3", "Новая упаковка и два вкуса: клубника и яйцо.", ["sd2", "sd1"], ["s2"], 2, 18, 1, 120),
    post("p7", "u4", "Провели первые десять уроков онлайн: Нарын, Ош и Талас.", ["kt1", "kt2"], ["s4"], 2.5, 29, 2, 174)]
COM = {"p1": [("u2", "Фатима А.", "Выглядит надёжно. Сколько весит?"), ("u3", "Эрлан Б.", "Хочу такой для дедушкиного сада")], "p2": [("u2", "Фатима А.", "Захват стал намного лучше")], "p3": [("u4", "Айгерим К.", "Знаю программиста, напишу вам"), ("u2", "Фатима А.", "Впечатляет"), ("u3", "Эрлан Б.", "Сколько собрали за день?")]}
CT = {}
CMS = {}
for _p in POSTS: _p["comments"] = len(COM.get(_p["id"], []))
KN = {"inv": "Договор об инвестиции в проект", "team": "Договор об участии в команде", "nda": "Соглашение о неразглашении"}
def text(d):
    f = d["f"]; L = [KN[d["kind"]].upper(), "№ " + d["no"], "", "СТОРОНЫ", "Сторона 1: " + (d["a"].get("full") or d["a"]["name"]), "Сторона 2: " + d["b"]["name"], "Проект: «" + d["title"] + "»", ""]
    if d["kind"] == "inv": L += ["1. О ЧЁМ ДОГОВОР", "1.1. Инвестор передаёт Создателю %s %s на развитие проекта." % (f.get("sum"), f.get("cur") or "сом"), "1.2. Создатель предоставляет Инвестору долю %s%% в проекте." % f.get("share"), "", "2. ДЕНЬГИ", "2.1. Перевод напрямую Создателю в течение %s дн. после второй подписи." % (f.get("days") or 14), "2.2. Деньги идут на: %s" % f.get("goal")]
    elif d["kind"] == "team": L += ["1. О ЧЁМ ДОГОВОР", "1.1. Роль: %s." % f.get("role"), "1.2. Обязанности: %s" % f.get("duty"), "1.3. Доля: %s%%." % (f.get("share") or 0)]
    else: L += ["1. О ЧЁМ СОГЛАШЕНИЕ", "1.1. Закрытые сведения: %s" % f.get("goal"), "1.2. Срок: %s г." % (f.get("term") or 3)]
    if f.get("extra"): L += ["", "ДОПОЛНИТЕЛЬНЫЕ УСЛОВИЯ", f["extra"]]
    return "\n".join(L + ["", "ПОДПИСИ", "Подпись подтверждается паролем или кодом из письма. Chogul не сторона договора и не принимает деньги.", "", "Это пробный стенд: договор здесь ненастоящий."])
def out(d, full=True):
    r = {k: v for k, v in d.items() if full or k != "text"}
    if full: r["signs"] = "ПОДПИСИ\n" + "\n".join(x["full"] + " — подписано " + time.strftime("%d.%m.%Y, %H:%M", time.gmtime(x["at"] / 1000 + 21600)) for x in (d["a"], d["b"]) if x.get("at"))
    return r
def make(sid, title, kind, f, a, b, st="sent"):
    d = {"id": secrets.token_hex(8), "no": time.strftime("%d%m%y") + "-" + secrets.token_hex(2).upper(), "sid": sid, "title": title, "kind": kind, "f": f, "a": a, "b": b, "st": st, "ts": now(), "exp": now() + 14 * DAY}
    d["text"] = text(d); d["h"] = hashlib.sha256(d["text"].encode()).hexdigest(); CT[d["id"]] = d; return d
make("s3", "AppleCatch", "inv", {"sum": "100 000", "cur": "сом", "share": "10", "days": "14", "goal": "детали для трёх прототипов и испытания в саду"}, {"id": "u2", "name": "Фатима А.", "uname": "fatima", "full": "Асанова Фатима", "at": NOW - DAY}, {"id": "u1", "name": "Канимет", "uname": "kanobro", "own": 1})
make("s3", "AppleCatch", "team", {"role": "Программист", "duty": "пишет программу, которая узнаёт спелые яблоки", "share": "5"}, {"id": "u1", "name": "Канимет", "uname": "kanobro", "own": 1, "full": "Умарбеков Канимет", "at": NOW - 4 * DAY}, {"id": "u3", "name": "Эрлан Б.", "uname": "erlan", "full": "Бакытов Эрлан", "at": NOW - 3 * DAY}, "signed")
NM = {"u1": "Канимет", "u2": "Фатима А.", "u3": "Эрлан Б.", "u4": "Айгерим К."}
import math
def ink(seed):
    q = []; a = [0.9, 1.7, 2.6][seed % 3]
    for i in range(70):
        k = i / 69; q.append("%d %d" % (60 + 440 * k + 26 * math.sin(i * a), 100 + (62 - 40 * k) * math.sin(i * (.75 + .1 * (seed % 3))) * (1 if i < 60 else .3)))
    return "M" + "L".join(q) + "M90 165L520 148"
for _d in CT.values():
    for _x in (_d["a"], _d["b"]):
        if _x.get("at"): _x["sg"] = ink(sum(map(ord, _x["id"])))
INV = {"u1": {"s4"}}; ASK = {}; IN = {}
def joins(me, base):
    r = dict(base); r["ids"] = list(r["ids"]) + sorted(IN.get(me, ())); r["invited"] = sorted(INV.get(me, ())); return r
def people(m, s, b, me, ST, name):
    x = next((x for x in ST if x["id"] == s[1]), None)
    if not x: return (404, {"error": "not_found"})
    if s[2] == "invited":
        if s[1] not in INV.get(me, ()): return (404, {"error": "notfound"})
        INV[me].discard(s[1])
        if b.get("ok"): IN.setdefault(me, set()).add(s[1]); x["members"] = x.get("members", 0) + 1
        return {"ok": True}
    L = ASK.setdefault(s[1], {})
    if m == "GET": return {"people": list(L.values())}
    if m == "DELETE": L.pop(s[3] if len(s) > 3 else "", None); return {"ok": True}
    ids = [i for i in (b.get("ids") or b.get("people") or [])[:20] if i not in L and i != me]
    for i in ids: L[i] = {"id": i, "name": NM.get(i) or UN(i), "ts": now()}
    return {"ok": True, "n": len(ids)} if ids else (409, {"error": "none"})
UN = lambda i: "Участник"
def route(m, p, q, b, me, name, ST):
    s = p.split("/")
    if s[0] == "posts":
        if len(s) == 1 and m == "GET":
            u = (re.search(r"(?:^|&)u=([^&]*)", q) or [None, ""])[1]; return {"posts": [x for x in POSTS if x["a"] == u]}
        x = next((x for x in POSTS if len(s) > 1 and x["id"] == s[1]), None)
        if not x: return None
        if len(s) == 2 and m == "GET": return {"post": x}
        if len(s) == 3 and s[2] == "like": x["liked"] = m == "POST"; x["likes"] += 1 if m == "POST" else -1; return {"likes": x["likes"], "liked": x["liked"]}
        if len(s) >= 3 and s[2] == "comments":
            if x["id"] not in CMS: CMS[x["id"]] = [{"k": "%s:%d" % (x["id"], i), "u": c[0], "n": c[1], "ph": None, "text": c[2], "ts": min(now() - 60000, x["ts"] + 3600000 * (i + 1)), "lk": 0, "liked": False} for i, c in enumerate(COM.get(x["id"], []))]
            L = CMS[x["id"]]; c = next((c for c in L if len(s) > 3 and c["k"] == s[3]), None)
            if len(s) == 3 and m == "GET": return {"comments": L}
            if len(s) == 3 and m == "POST":
                tx = str(b.get("text") or "").strip()[:1000]
                if not tx: return (400, {"error": "empty"})
                q = next((c for c in L if c["k"] == b.get("re")), None); n = {"k": x["id"] + ":" + secrets.token_hex(4), "u": me, "n": name, "ph": None, "text": tx, "ts": now(), "lk": 0, "liked": False}
                if q: n["re"] = {"n": q["n"], "k": q["k"]}
                L.append(n); del L[:-200]; x["comments"] = len(L); return {"comment": n}
            if c and s[-1] == "like": c["liked"] = m == "POST"; c["lk"] = 1 if c["liked"] else 0; return {"ok": True, "lk": c["lk"], "liked": c["liked"]}
            if c and len(s) == 4 and m == "DELETE": L.remove(c); x["comments"] = len(L); return {"ok": True}
            return {"ok": True}
        if len(s) == 3 and s[2] == "likes": return {"users": [{"id": k, "name": v} for k, v in NM.items() if k != x["a"]]}
        if len(s) == 3 and s[2] == "seen": return {"ok": True}
        return None
    if s[0] == "contracts":
        mine = lambda d: me in (d["a"]["id"], d["b"]["id"])
        if len(s) == 1 and m == "GET": return {"contracts": [out(d, False) for d in sorted(CT.values(), key=lambda d: -d["ts"]) if mine(d)]}
        if len(s) == 1 or s[1] == "preview":
            x = next((x for x in ST if x["id"] == b.get("sid")), None); f = b.get("f") or {}; k = b.get("kind")
            if not x or k not in KN: return (404, {"error": "not_found"})
            for n in {"inv": ("sum", "share", "goal"), "team": ("role", "duty"), "nda": ("goal",)}[k]:
                if not str(f.get(n) or "").strip(): return (400, {"error": n})
            a = {"id": me, "name": name, "own": 1 if x["own"] == me else None, "full": b.get("full")}; z = {"id": b.get("to"), "name": NM.get(b.get("to"), "Участник"), "own": 1 if x["own"] == b.get("to") else None}
            if len(s) > 1: return {"text": text({"kind": k, "f": f, "a": a, "b": z, "title": x["title"], "no": "черновик"})}
            if len(CT) > 500: CT.clear()
            a["at"] = now(); a["sg"] = str(b.get("sg") or "")[:12000]; return {"ok": True, "contract": out(make(x["id"], x["title"], k, f, a, z))}
        d = CT.get(s[1])
        if not d or not mine(d): return (404, {"error": "not_found"})
        if m == "GET": return {"contract": out(d)}
        w = s[2] if len(s) > 2 else ""
        if w == "sign" and d["st"] == "sent" and d["b"]["id"] == me: d["b"].update(full=b.get("full"), at=now(), sg=str(b.get("sg") or "")[:12000]); d["st"] = "signed"
        elif w == "decline" and d["st"] == "sent": d.update(st="declined", why=str(b.get("why") or "")[:300])
        elif w == "withdraw" and d["st"] == "sent": d["st"] = "withdrawn"
        elif w == "end" and d["st"] == "signed":
            if b.get("cancel"): d.pop("end", None)
            elif not d.get("end"): d["end"] = {"by": me, "at": now()}
            elif d["end"]["by"] != me: d["st"] = "ended"
        else: return (409, {"error": "state"})
        return {"ok": True, "contract": out(d)}
    return None

TASKS = {}
def tasks(m, s, b, me, name, ppl):
    """задачи команды на пробном стенде"""
    import time, secrets
    L = TASKS.setdefault((me, s[1]), [])
    if m == "GET": return {"tasks": L, "users": ppl}
    if len(s) == 3:
        if not str(b.get("t") or "").strip(): return (400, {"error": "fields"})
        v = {"id": secrets.token_hex(5), "t": str(b["t"])[:200], "u": b.get("u"), "due": b.get("due"), "by": me, "bn": name, "ts": int(time.time() * 1000), "d": 0, "can": True}; L.append(v); del L[:-100]; return {"ok": True, "task": v}
    v = next((x for x in L if x["id"] == s[3]), None)
    if not v: return (404, {"error": "notfound"})
    if m == "DELETE": L.remove(v); return {"ok": True}
    for k in ("t", "u", "due"):
        if k in b: v[k] = b[k]
    if "d" in b: v["d"] = int(time.time() * 1000) if b["d"] else 0
    return {"ok": True, "task": v}

TOP = {}
def tail(me, sid, b):
    return "-" + b["tp"] if b.get("tp") and any(x["id"] == b["tp"] for x in TOP.get((me, sid), [])) else ""
def topics(m, s, b, me, L):
    """темы чата проекта на пробном стенде: создать, назвать, удалить, перенести сообщение"""
    import re, secrets
    T = TOP.setdefault((me, s[1]), [])
    if s[2] == "move":
        v = next((x for x in L if x.get("k") == b.get("k")), None)
        if not v: return (404, {"error": "notfound"})
        v["k"] = re.sub(r"-[0-9a-f]{6}$", "", v["k"]) + tail(me, s[1], b); return {"ok": True, "k": v["k"]}
    n = str(b.get("n") or "").strip()[:30]
    if len(s) == 3:
        if any(x["n"].lower() == n.lower() for x in T) or n.lower() in ("общий", "general", "жалпы"): return (409, {"error": "tp_same"})
        if len(T) >= 20: return (409, {"error": "tp_full"})
        v = {"id": secrets.token_hex(3), "n": n}; T.append(v); return {"ok": True, "topic": v}
    v = next((x for x in T if x["id"] == s[3]), None)
    if not v: return (404, {"error": "notfound"})
    if m == "DELETE": T.remove(v)
    else: v["n"] = n
    return {"ok": True}
