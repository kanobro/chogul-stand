"""Гости тест-стенда: пробная регистрация и вход. Всё только в памяти, исчезает при перезапуске. Пароли не хранятся и не проверяются."""
import time, secrets, random, re
now = lambda: int(time.time() * 1000)
USERS, TOK, MAIL, TICK = {}, {}, {}, {}      # id->user, token->id, почта->id, ticket->почта
OWN, JOIN, MSG, FOL, SEEN = [], {}, {}, {}, {}  # проекты гостей, заявки, сообщения, подписки
PEOPLE = {"u1": ("Канимет", "kanobro", "Стартапер", "Делаю платформу для стартапов в Кыргызстане."), "u2": ("Фатима А.", "fatima", "Инвестор", "Инвестирую в ритейл."),
          "u3": ("Эрлан Б.", "erlan", "Бизнесмен", "Ищу партнёров для производства."), "u4": ("Айгерим К.", "aigerim", "Студент", "Учусь на инженера.")}
GBW = {"grad": 11, "helm": 10, "bulb": 10, "chef": 10, "santa": 10, "elf": 9, "pirate": 8, "astro": 8, "kalpak": 5, "tebetei": 5, "team": 4, "tophat": 4, "laurel": 3, "halo": 2, "crown": 1}
HINT = """<script>/* только тест-стенд: настоящего Google нет — кнопка сразу ведёт на «Создайте аккаунт» (имя, роль, соглашение), дальше работает обычный код приложения; повторно на том же устройстве — вход в тот же аккаунт */
document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest('[data-a="google"]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();if(b.dataset.w)return;b.dataset.w=1;
var k=localStorage.getItem("stand_google");if(!k){k=Array.from(crypto.getRandomValues(new Uint8Array(8)),function(x){return x.toString(16).padStart(2,"0")}).join("");localStorage.setItem("stand_google",k)}
api("POST","auth/google",{credential:k,device:DEV}).then(function(r){b.dataset.w="";if(r.ok&&r.d.token)return finishLogin(r.d,false).then(render);if(r.ok&&r.d.ticket){S.auth=Object.assign({},S.auth,{ticket:r.d.ticket,g:true,contact:"",kind:"google",err:""});toReg(S.auth);S.regMore=true;render()}else toast("Нет интернета — проверьте связь и попробуйте ещё раз")})},true);
/* подсказки, что почта и код ненастоящие */setInterval(function(){
var l=localStorage.getItem("chogul_lang")||"ru",T={ru:["Пробная версия: почту и пароль можно придумать, настоящие не вводите.","Письмо не придёт. Введите любые 6 цифр","например"],ky:["Сынамык версия: почтаны жана сырсөздү ойлоп тапсаңыз болот, чыныгысын жазбаңыз.","Кат келбейт. Каалаган 6 санды жазыңыз","мисалы"],en:["Trial version: make up an email and password, do not enter real ones.","No email will come. Enter any 6 digits","for example"]}[l]||[];
function box(id,html,big){var p=document.getElementById(id);if(!p){p=document.createElement("p");p.id=id;p.setAttribute("data-nt","1");p.style.cssText="margin:8px 0 12px;padding:"+(big?"14px 16px":"9px 12px")+";border-radius:14px;background:#FFF1CC;color:#5B4300;font-size:"+(big?17:14)+"px;line-height:1.35;"+(big?"font-weight:600;border:2px solid #FFC53D":"")}if(p.dataset.l!==l){p.dataset.l=l;p.innerHTML=html}return p}
var c=document.getElementById("cd");if(c){if(!document.getElementById("stn_cd")||document.getElementById("stn_cd").dataset.l!==l){var b=box("stn_cd",T[1]+"<br><span style='font-weight:400;font-size:15px'>"+T[2]+" 123456</span>",1);if(!b.isConnected)c.insertAdjacentElement("beforebegin",b)}c.placeholder="123456";var s=c.closest("#app");if(s){var m=s.querySelector("h1+p.mut");if(m)m.style.display="none";var q=s.querySelector("[data-a=resend]");if(q)q.style.display="none"}}
var e=document.getElementById("ct");if(e&&(!document.getElementById("stn_ct")||document.getElementById("stn_ct").dataset.l!==l)){var x=box("stn_ct",T[0]);if(!x.isConnected)e.insertAdjacentElement("afterend",x)}
},250)</script>"""

def new_user(b, mail):
    uid = "t" + secrets.token_hex(5); t = "g" + secrets.token_urlsafe(18)
    un = re.sub(r"[^a-z0-9_]", "", str(b.get("uname") or "").lower())[:20]
    USERS[uid] = {"id": uid, "name": str(b.get("name") or "Гость")[:40], "uname": un or uid, "role": str(b.get("role") or "Участник")[:30], "about": "", "links": [], "contact": mail, "hasPw": not mail.startswith("google-"), "pro": None,
                  "hats": [], "hat": None, "gbox": 1, "pins": [], "agr": now(), "agrv": "2099-01-01", "gender": b.get("gender"), "byear": b.get("byear"), "ts": now()}
    TOK[t] = uid; MAIL[mail] = uid; return {"token": t, "user": USERS[uid]}

def auth(m, p, b):
    """Разделы без входа. None — не наше."""
    c = str(b.get("contact") or b.get("email") or "").strip().lower()[:120]
    if p == "auth/check": return {"exists": c in MAIL, "pw": True}
    if p == "auth/code": return {"ok": True}
    if p == "auth/google":  # пробный Google: метка устройства вместо настоящего аккаунта
        k = re.sub(r"[^a-f0-9]", "", str(b.get("credential") or ""))[:16]
        if len(k) < 16: return (401, {"error": "google"})
        mail = "google-%s@example.com" % k
        if mail in MAIL: t = "g" + secrets.token_urlsafe(18); TOK[t] = MAIL[mail]; return {"token": t, "user": USERS[MAIL[mail]]}
        t = secrets.token_hex(8); TICK[t] = mail; return {"ticket": t, "name": ""}
    if p == "auth/uname":
        u = re.sub(r"[^a-z0-9_]", "", b.get("_q", "").partition("u=")[2].split("&")[0].lower())
        busy = {x["uname"] for x in USERS.values()} | {x[1] for x in PEOPLE.values()}
        if u in busy: return {"ok": False, "why": "taken", "sug": [x for x in (u + "_" + str(n) for n in range(1, 30)) if x not in busy and len(x) <= 20][:3]}
        return {"ok": True}
    if p == "auth/verify":
        t = secrets.token_hex(8); TICK[t] = c; return {"ticket": t}
    if p in ("login", "login/code", "login/verify"):
        if c not in MAIL: return (401, {"error": "creds"})
        t = "g" + secrets.token_urlsafe(18); TOK[t] = MAIL[c]; return {"token": t, "user": USERS[MAIL[c]]}
    if p == "register":
        if len(USERS) > 500: return (429, {"error": "rate"})
        un = str(b.get("uname") or "").lower()
        if any(u["uname"] == un for u in USERS.values()) or un in [x[1] for x in PEOPLE.values()]: return (409, {"error": "uname_taken", "why": "taken"})
        mail = TICK.pop(b.get("ticket"), None) or c or "guest%d@example.com" % len(USERS)
        return new_user(b, mail)
    return None

def person(i):
    if i in USERS: return {k: USERS[i].get(k) for k in ("id", "name", "uname", "role", "about", "links", "thumb", "photo", "hat", "cover", "sk")}
    if i in PEOPLE: n, u, r, a = PEOPLE[i]; return {"id": i, "name": n, "uname": u, "role": r, "about": a, "links": []}
    return None

def route(m, p, q, b, me, ST):
    """Всё, что видит вошедший гость. None — отвечает обычный стенд."""
    U = USERS[me]; s = p.split("/"); mine = [x for x in OWN if x["own"] == me]; allp = mine + ST
    J = JOIN.setdefault(me, set()); F = FOL.setdefault(me, set())
    if p == "me/password" or p == "me/pwcode": return {"ok": True, "token": None}
    if p == "me/logoutall":
        for t in [t for t, i in TOK.items() if i == me]: TOK.pop(t)
        t = "g" + secrets.token_urlsafe(18); TOK[t] = me; return {"token": t}
    if p == "me/delreq": [TOK.pop(t) for t in [t for t, i in TOK.items() if i == me]]; return {"ok": True, "until": now() + 21 * 86400000}
    if p == "me/viewers": return {"n": 0, "pro": True, "users": []}
    if p == "me/pins": U["pins"] = (b.get("pins") or [])[:3]; return {"pins": U["pins"]}
    if p == "me/refs": return {"refs": []}
    if p == "me/storage": return {"today": 0, "limit": 300 * 1024 * 1024}
    if p.startswith("me/"): return {"ok": True}
    if p == "me":
        if m == "PUT":
            for k in ("name", "uname", "role", "about", "links", "lnames", "photo", "thumb", "cover", "sk", "ints", "gender", "byear", "privp", "hideLs", "lsv", "noMail", "agrv"):
                if k in b: U[k] = b[k]
            if b.get("qz"): U["qz"] = now()
        return {"user": U, "admin": False, "followers": 0, "following": len(F), "refs": 0}
    if p == "startups" and m == "GET": return {"startups": allp}
    if p == "startups" and m == "POST":
        if len(mine) >= 5: return (429, {"error": "st_cap"})
        x = {k: b.get(k) for k in ("title", "short", "full", "look", "need", "cat", "city", "links", "pay", "priv", "hidM", "hidP", "ronly")}
        x.update(id="g" + secrets.token_hex(5), own=me, by=U["name"], ts=now(), members=0, ph=U.get("thumb"), oh=U.get("hat")); OWN.insert(0, x); import demo; q = b.get("people") and demo.people("POST", ["startups", x["id"], "people"], {"ids": b["people"]}, me, [x], ""); return {"startup": x, "invited": q.get("n", 0) if isinstance(q, dict) else 0}
    if s[0] == "startups" and len(s) >= 2:
        x = next((y for y in mine if y["id"] == s[1]), None)
        if len(s) == 2:
            if m == "DELETE" and x: OWN.remove(x); return {"ok": True}
            if m == "PUT" and x: x.update({k: v for k, v in b.items() if k not in ("id", "own")}); return {"ok": True, "startup": x}
            return (403, {"error": "forbidden"}) if m != "GET" else {"startup": x or next((y for y in ST if y["id"] == s[1]), None)}
        if s[2] == "join":
            (J.discard if m == "DELETE" else J.add)(s[1]); return {"status": "pending"}
        return {"ok": True}
    if p == "joins": import demo; return demo.joins(me, {"ids": [], "pending": list(J), "rejected": []})
    if p == "requests": return {"requests": []}
    if p == "notifs": return {"items": [{"k": "gbox", "ts": U["ts"]}], "seen": SEEN.get(me, 0)}
    if p == "notifs/seen": SEEN[me] = now(); return {"ok": True}
    if p == "hats/gbox":
        if not U.get("gbox"): return (409, {"error": "used"})
        h = random.choices(list(GBW), weights=list(GBW.values()))[0]; U["gbox"] = 0; U["hats"].append({"i": len(U["hats"]), "id": h, "n": 1, "at": now(), "from": None, "how": "gbox"}); return {"ok": True, "hat": h}
    if p == "hats/wear":
        h = b.get("id") or None; U["hat"] = h if h in [x["id"] for x in U["hats"]] else None; return {"ok": True, "hat": U["hat"]}
    if p == "chats":
        C = []
        for k, L in MSG.items():
            if k[0] != me or k[1] != "c" or not L: continue
            o = next((i for i in k[2].replace("dm_", "").replace("sup_", "").replace("fav_", "").split("_") if i != me), None); w = person(o) if o else None
            C.append({"cid": k[2], "title": w["name"] if w else "", "with": w["name"] if w else "", "wid": o, "last": L[-1]["text"], "ts": L[-1]["ts"], "unread": 0})
        return {"chats": C, "groups": [{"sid": x["id"], "title": x["title"], "unread": 0, "last": (MSG.get((me, "g", x["id"])) or [{"text": ""}])[-1]["text"], "ts": x["ts"]} for x in mine]}
    if s[0] in ("chats", "gchat") and len(s) >= 2:
        k = (me, s[0][0], s[1]); L = MSG.setdefault(k, [])
        if s[0] == "gchat" and not any(x["id"] == s[1] for x in mine): return (403, {"error": "forbidden"})
        if len(s) == 3 and s[2] == "messages" and m == "POST":
            t = now(); a = {"k": "%s:%d:%s" % (("g:" + s[1]) if s[0] == "gchat" else s[1], t, secrets.token_hex(3)) + (demo.tail(me, s[1], b) if s[0] == "gchat" else ""), "from": me, "name": U["name"], "text": str(b.get("text") or "")[:2000], "ts": t}
            if b.get("re"): a["re"] = b["re"]
            L.append(a); del L[:-200]; return {"ok": True, "message": a}
        if s[0] == "chats" and m == "DELETE": MSG.pop(k, None); return {"ok": True}
        if m == "GET" and s[0] == "chats": return {"messages": L, "pins": []}
        if m == "GET": return {"title": next(x["title"] for x in mine if x["id"] == s[1]), "members": [{"id": me, "name": U["name"], "uname": U["uname"], "owner": True}], "messages": L, "pins": [], "owner": True, "admin": True, "mute": False, "meta": {"photo": None, "desc": "", "perm": {"info": False, "media": True}, "topics": demo.TOP.get((me, s[1]), [])}}
        return {"ok": True}
    if p == "users": 
        w = (re.search(r"q=([^&]*)", q) or [None, ""])[1]; from urllib.parse import unquote
        w = unquote(w).lower().lstrip("@"); return {"users": [person(i) for i, x in PEOPLE.items() if w in x[0].lower() or w in x[1]]}
    if s[0] == "users" and len(s) >= 2:
        if len(s) == 3 and s[2] == "follow": (F.discard if m == "DELETE" else F.add)(s[1]); return {"ok": True}
        if len(s) == 3 and s[2] == "rates": return {"items": [], "n": 0, "avg": 0}
        if len(s) == 3 and m == "GET": return {"users": []}
        w = person(s[1])
        if len(s) == 2: return {"user": w, "projects": [x for x in allp if x["own"] == s[1]], "followers": 3, "following": 2, "isFollowing": s[1] in F} if w else (404, {"error": "not_found"})
        return {"ok": True}
    if p == "match": return {"users": []}
    if p.startswith("admin") or p in ("reports", "announce"): return (403, {"error": "forbidden"})
    if p == "calls": return {"calls": []} if m == "GET" else {"ok": True}
    if p == "blocks": return {"users": []}
    return None

# Аккаунты гостей переживают перезапуск стенда: файл рядом со скриптом (не в public, наружу не отдаётся). Паролей в нём нет.
import json, os
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guest_data.json")
def save():
    try:
        tmp = FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"USERS": USERS, "TOK": TOK, "MAIL": MAIL, "OWN": OWN, "SEEN": SEEN, "JOIN": {k: list(v) for k, v in JOIN.items()}, "FOL": {k: list(v) for k, v in FOL.items()}, "MSG": [[list(k), v] for k, v in MSG.items()]}, f, ensure_ascii=False)
        os.replace(tmp, FILE)
    except Exception as ex: print("save", ex)
def load():
    try:
        with open(FILE, encoding="utf-8") as f: D = json.load(f)
        USERS.update(D["USERS"]); TOK.update(D["TOK"]); MAIL.update(D["MAIL"]); OWN.extend(D["OWN"]); SEEN.update(D["SEEN"])
        JOIN.update({k: set(v) for k, v in D["JOIN"].items()}); FOL.update({k: set(v) for k, v in D["FOL"].items()}); MSG.update({tuple(k): v for k, v in D["MSG"]})
    except FileNotFoundError: pass
    except Exception as ex: print("load", ex)
load()