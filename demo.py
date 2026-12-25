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
    return "\n".join(L + ["", "ПОДПИСИ", "Chogul не сторона договора и не принимает деньги.", "", "Это пробный стенд: договор здесь ненастоящий."])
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

# СВОИ ФАЙЛЫ, ПУБЛИКАЦИИ, ЛАЙКИ И БИЛЕТ каждого гостя (25.12): раньше фото и посты гостей молча пропадали, а лайки и «Пойду» были общими на всех.
# Посты и фото гостя видит только он сам: стенд открыт всем, чужое там показывать незачем.
import base64
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guest_media"); FILES = {}; LIKED = set(); CLIKED = set(); GOING = {}
FT = {"image/jpeg", "image/png", "image/webp", "image/gif", "video/mp4", "video/webm", "video/quicktime"}; FCAP, PSZ = 200 << 20, 3 << 20
def _raw(b):
    try: return base64.b64decode(str(b.get("data") or ""))
    except Exception: return b""
def _put(b, me):
    """новый файл или следующая часть: (ошибка, запись, загружен ли целиком)"""
    raw = _raw(b)
    if b.get("id"):
        f = FILES.get(str(b["id"])); i = int(b.get("part") or 0)
        if not f or f["own"] != me or not 1 <= i < f["n"] or i in f["got"]: return (400, {"error": "part"}), None, False
    else:
        n = int(b.get("parts") or 1); size = int(b.get("size") or len(raw)) if n > 1 else len(raw); i = 0
        if b.get("type") not in FT: return (400, {"error": "type"}), None, False
        if not raw or size > 50 << 20 or n != max(1, -(-size // PSZ)) and n > 1: return (413, {"error": "size"}), None, False
        f = {"id": secrets.token_hex(8), "own": me, "type": b["type"], "n": n, "size": size, "got": set(), "name": str(b.get("name") or "")[:80]}
        while FILES and sum(x["size"] for x in FILES.values()) + size > FCAP: drop(next(iter(FILES)))
        FILES[f["id"]] = f
    os.makedirs(FD, exist_ok=True); open(os.path.join(FD, "%s.%d" % (f["id"], i)), "wb").write(raw); f["got"].add(i)
    return None, f, len(f["got"]) == f["n"]
def drop(i):
    f = FILES.pop(i, None)
    for k in range(f["n"] if f else 0):
        try: os.remove(os.path.join(FD, "%s.%d" % (i, k)))
        except OSError: pass
def blob(path, q, me):
    """файл гостя: (данные, вид, частей) — только его владельцу"""
    m = re.search(r"/media/([0-9a-f]{16})$", path); f = m and FILES.get(m[1])
    if not f or f["own"] != me: return None
    i = min(f["n"] - 1, int((re.search(r"part=(\d+)", q or "") or [0, 0])[1]))
    try: return open(os.path.join(FD, "%s.%d" % (f["id"], i)), "rb").read(), f["type"], f["n"]
    except OSError: return None
def _it(f, k): return dict({k: f["id"], "type": f["type"]}, **({"name": f["name"]} if k == "id" else {}), **({"parts": f["n"], "size": f["size"]} if f["n"] > 1 else {}))
def see(x, me): return dict(x, liked=(x["id"], me) in LIKED) if x["a"] != me or x.get("g") else dict(x, liked=(x["id"], me) in LIKED)
def first(m, p, q, b, me, name, ST):
    """вызывается раньше остальных разделов; None — не наше"""
    s = p.split("/")
    if s[0] == "startups" and len(s) >= 3 and s[2] == "media" and m != "GET":
        x = next((y for y in ST if y["id"] == s[1]), None)
        if not x: return (404, {"error": "notfound"})
        if x["own"] != me: return (403, {"error": "forbidden"})
        L = x.setdefault("media", [])
        if m == "PUT" or m == "DELETE":
            j = next((i for i, z in enumerate(L) if len(s) > 3 and z["id"] == s[3]), -1)
            if j < 0: return (404, {"error": "notfound"})
            if m == "DELETE": drop(L.pop(j)["id"])
            elif "at" in b: z = L.pop(j); L.insert(max(0, min(len(L), int(b["at"] or 0))), z)
            else: return None
            return {"ok": True, "media": L}
        if not b.get("id") and not b.get("rep") and len(L) >= 8: return (409, {"error": "limit"})
        e, f, done = _put(b, me)
        if e: return e
        if b.get("rep"): f["rep"] = b["rep"]
        if done:
            j = next((i for i, z in enumerate(L) if z["id"] == f.get("rep")), -1)
            if j >= 0: drop(L[j]["id"]); L[j] = _it(f, "id")
            else: L.append(_it(f, "id"))
        return {"ok": True, "id": f["id"], "done": done, "media": L}
    if p == "events/ev1/go" and me != "u1": GOING.pop(me) if me in GOING else GOING.__setitem__(me, secrets.token_hex(8)); return {"ok": True, "going": me in GOING, "pass": 13}
    if s[0] != "posts": return None
    if p == "posts/media" and m == "POST":
        e, f, done = _put(b, me)
        return e or dict(_it(f, "mid"), done=done)
    if p == "posts/mine":
        if m == "DELETE":
            for L in CMS.values(): L[:] = [c for c in L if not (c["k"] == b.get("c") and c["u"] == me)]
            for x in POSTS:
                if x["id"] in CMS: x["comments"] = len(CMS[x["id"]])
            return {"ok": True}
        if "k=comments" in q: return {"items": [{"k": c["k"], "text": c["text"], "ts": c["ts"], "post": {"id": x["id"], "u": {"name": NM.get(x["a"], name)}, "item": (x["items"] or [None])[0]}} for x in POSTS for c in CMS.get(x["id"], []) if c["u"] == me][::-1]}
        return {"items": [{"post": see(x, me)} for x in POSTS if (x["id"], me) in LIKED]}
    if p == "posts" and m == "POST":
        it = [_it(FILES[i], "mid") for i in (b.get("mids") or [])[:10] if i in FILES and FILES[i]["own"] == me]; tx = str(b.get("text") or "").strip()[:2000]
        if not it and not tx: return (400, {"error": "empty"})
        T = {y["id"]: y["title"] for y in ST}
        x = {"id": secrets.token_hex(6), "kind": "post", "a": me, "g": 1, "sid": None, "ts": now(), "items": it, "text": tx, "tags": [], "sp": [{"id": i, "t": T[i]} for i in (b.get("sp") or []) if i in T], "likes": 0, "liked": False, "comments": 0, "views": 0}
        x.update({k: b[k] for k in ("geo", "hl", "nc", "vis") if b.get(k)}); POSTS.insert(0, x)
        if len(POSTS) > 600: POSTS[:] = POSTS[:500]
        return {"ok": True, "post": x}
    x = next((y for y in POSTS if len(s) > 1 and y["id"] == s[1]), None)
    if p == "posts" and m == "GET":
        u = (re.search(r"(?:^|&)u=([^&]*)", q) or [None, ""])[1]; return {"posts": [see(y, me) for y in POSTS if y["a"] == u and (not y.get("g") or me == u)]}
    if not x or x.get("g") and x["a"] != me: return (404, {"error": "notfound"})
    if len(s) == 2:
        if m == "GET": return {"post": see(x, me)}
        if x["a"] != me: return (403, {"error": "forbidden"})
        if m == "DELETE":
            for i in x["items"]: drop(i["mid"])
            POSTS.remove(x); return {"ok": True}
        for k in ("hl", "nc", "vis"):
            if k in (b.get("set") or {}): x[k] = b["set"][k]
        if "text" in b: x["text"] = str(b["text"])[:2000]; x["ed"] = now()
        if "items" in b: x["items"] = [i for k in b["items"] for i in x["items"] if i["mid"] == k]
        return {"ok": True, "post": see(x, me)}
    if len(s) == 3 and s[2] == "like":
        k = (x["id"], me); on = m == "POST"
        if on != (k in LIKED): (LIKED.add if on else LIKED.discard)(k); x["likes"] += 1 if on else -1
        return {"likes": x["likes"], "liked": on}
    if len(s) == 3 and s[2] == "likes" and x.get("g"): return {"users": [{"id": me, "name": name}] if (x["id"], me) in LIKED else []}
    if len(s) == 3 and s[2] == "seen" and m == "POST":
        if x["a"] != me: x["views"] += 1
        return {"ok": True, "views": x["views"]}
    if len(s) == 5 and s[2] == "comments" and s[4] == "like":
        k = (s[3], me); on = m == "POST"; (CLIKED.add if on else CLIKED.discard)(k); return {"ok": True, "lk": sum(1 for z in CLIKED if z[0] == s[3]), "liked": on}
    if len(s) == 4 and s[2] == "comments" and m == "DELETE":
        c = next((c for c in CMS.get(x["id"], []) if c["k"] == s[3]), None)
        if c and c["u"] != me and x["a"] != me: return (403, {"error": "forbidden"})
    if len(s) == 3 and s[2] == "comments" and m == "GET":
        r = route(m, p, q, b, me, name, ST); return {"comments": [dict(c, liked=(c["k"], me) in CLIKED, lk=sum(1 for z in CLIKED if z[0] == c["k"])) for c in r["comments"]]}
    return None
