#!/usr/bin/env python3
"""Validate a private precomputed advent bundle and publish only a released day."""
import hashlib
import json
import os
import random
import sys
import time as clock
import urllib.request
from datetime import datetime, date, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from generate import normalize, unique_occurrences, candidates, ALL_DIRS, DIRS

ROOT = Path(__file__).resolve().parent
FIRST = date(2026, 12, 1)
LAST = date(2026, 12, 22)
TZ = ZoneInfo("Europe/Budapest")
RELEASE_TIME = time(19,57)
EXPECTED = {f"{i:02d}" for i in range(2, 24)}
LIVE_MARKER = "https://molmate.github.io/karacsonyi_jatek/advent-release.json"

def require(condition):
    if not condition:
        raise ValueError("Érvénytelen feladványadat.")

def validate(data):
    require(isinstance(data, dict) and set(data) == EXPECTED)
    for key in sorted(EXPECTED):
        p = data[key]
        require(p["label"] == (FIRST + timedelta(days=int(key)-2)).isoformat())
        rows, cols = p["rows"], p["cols"]
        require(type(rows) is int and type(cols) is int and 3 <= rows <= 18 and 3 <= cols <= 18)
        board, words, paths = p["board"], p["words"], p["paths"]
        require(isinstance(board,list) and len(board) == rows*cols)
        require(all(isinstance(ch,str) and (ch == "" or (len(ch)==1 and normalize(ch)==ch and ch.isalpha())) for ch in board))
        require(isinstance(words,list) and 1 <= len(words) <= 20)
        require(all(isinstance(w,str) and 2 <= len(w) <= 18 and normalize(w)==w for w in words))
        require(len(set(words)) == len(words) and set(paths) == set(words))
        require(all(isinstance(p[x],str) for x in ("title","label","answer","answerNormalized","message","id")))
        require(type(p["timer"]) is bool and 1 <= len(p["answerNormalized"]) <= 100)
        require(normalize(p["answer"]) == p["answerNormalized"])
        used = set()
        for w in words:
            q = paths[w]
            require(isinstance(q,list) and len(q)==len(w) and all(type(i) is int and 0<=i<len(board) for i in q))
            require("".join(board[i] for i in q) == w)
            coords = [divmod(i,cols) for i in q]
            dy, dx = coords[1][0]-coords[0][0], coords[1][1]-coords[0][1]
            require((dy,dx) in DIRS["medium"])
            require(all((y,x)==(coords[0][0]+j*dy,coords[0][1]+j*dx) for j,(y,x) in enumerate(coords)))
            used.update(q)
        require(unique_occurrences(board,words,{w:tuple(q) for w,q in paths.items()},rows,cols))
        require("".join(ch for i,ch in enumerate(board) if i not in used)==p["answerNormalized"])
        body = {k:v for k,v in p.items() if k != "id"}
        require(hashlib.sha256(json.dumps(body,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:20] == p["id"])
    print("Validáció: mind a 22 feladvány érvényes.",flush=True)
    for key in sorted(EXPECTED):
        p=data[key]
        print(f'{key}: {p["label"]} | {p["rows"]} × {p["cols"]} | {len(p["words"])} szó | {p["board"].count("")} üres mező',flush=True)

def fill_decoys(p):
    """Fill unused cells without introducing another occurrence of any target word."""
    original = p["board"]
    filler = [i for i, ch in enumerate(original) if ch == ""]
    filler_set = set(filler)
    rows, cols = p["rows"], p["cols"]
    words, paths = p["words"], {w:tuple(q) for w,q in p["paths"].items()}
    used = {i for q in paths.values() for i in q}
    require(not (used & filler_set))
    # Every potential accidental word involving a filler position is a constraint.
    by_cell = {i:[] for i in filler}
    for w in words:
        for q in candidates(w,rows,cols,ALL_DIRS):
            if not any(i in filler_set for i in q):
                continue
            if any(original[i] and original[i]!=ch for i,ch in zip(q,w)):
                continue
            for i,ch in zip(q,w):
                if i in filler_set:
                    by_cell[i].append((q,w,ch))
    rng = random.Random("advent-decoys:"+p["id"])
    alphabet = "AÁBCDEÉFGHIÍJKLMNOÓÖŐPQRSTUÚÜŰVWXYZ"
    for attempt in range(128):
        board = list(original)
        order = list(filler)
        rng.shuffle(order)
        for i in order:
            forbidden = {ch for q,w,ch in by_cell[i]
                         if all(j==i or board[j]==c for j,c in zip(q,w))}
            choices = [ch for ch in alphabet if ch not in forbidden]
            if not choices:
                break
            board[i] = rng.choice(choices)
        else:
            require(all(board))
            require(unique_occurrences(board,words,paths,rows,cols))
            require("".join(ch for i,ch in enumerate(board)
                            if i not in used and i not in filler_set)==p["answerNormalized"])
            # Preserve the ID so existing local game progress remains compatible.
            return {**p,"board":board,"fillerIndices":filler}
    raise ValueError("A kitöltőbetűk ütközésmentes elhelyezése sikertelen.")

def released_key(now):
    if now.year != 2026:
        return None
    d=now.date() - timedelta(days=int(now.time()<RELEASE_TIME))
    if d < FIRST:
        return None
    if d > LAST:
        d=LAST
    return f"{(d-FIRST).days+2:02d}"

def seconds_until_release(now):
    """Wait only during the daily pre-release window, never publish early."""
    if not FIRST <= now.date() <= LAST:
        return 0
    release = datetime.combine(now.date(), RELEASE_TIME, tzinfo=TZ)
    seconds = (release - now).total_seconds()
    return seconds if 0 < seconds <= 27 * 60 else 0

def output(value):
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as file:
        file.write(f"deploy={'true' if value else 'false'}\n")

def already_live(marker):
    try:
        req=urllib.request.Request(LIVE_MARKER+"?run="+os.environ.get("GITHUB_RUN_ID","0"),headers={"Cache-Control":"no-cache"})
        with urllib.request.urlopen(req,timeout=10) as res:
            return json.loads(res.read(4096))==marker
    except Exception:
        return False

def main():
    raw=os.environ.get("ADVENT_PUZZLES_2026","")
    if not raw:
        if os.environ.get("GITHUB_EVENT_NAME") == "push":
            print("A titkos csomag még nincs beállítva. A jelenlegi oldal változatlan.")
            output(False)
            return
        raise ValueError("Hiányzik az ADVENT_PUZZLES_2026 repository secret.")
    try:
        data=json.loads(raw)
        validate(data)
        data={key:fill_decoys(p) for key,p in data.items()}
        print(f'Kitöltőbetűk: {sum(bool(p["fillerIndices"]) for p in data.values())} feladvány, {sum(len(p["fillerIndices"]) for p in data.values())} mező. Minden rácsban egyértelmű szavak és helyes aranyszínű megfejtés.',flush=True)
    except Exception:
        # Never print secret values or exception text containing the secret.
        raise ValueError("A titkos csomag validációja sikertelen. Ellenőrizd a teljes csomagot.") from None
    if os.environ.get("VALIDATE_ONLY","false").lower()=="true":
        print("Csak ellenőrzés: nincs publikálás.")
        output(False)
        return
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        wait=seconds_until_release(datetime.now(TZ))
        if wait:
            print(f"Korai indítás: várakozás a 19:57-es publikálásig ({wait:.0f} mp).",flush=True)
            while wait > 0:
                clock.sleep(min(wait,30))
                wait=seconds_until_release(datetime.now(TZ))
    key=released_key(datetime.now(TZ))
    if key is None:
        print("Még nincs esedékes feladvány, vagy az év eltér 2026-tól.")
        output(False)
        return
    template=(ROOT/"src"/"index.html").read_text(encoding="utf-8")
    require(template.count("/*__PUZZLE__*/")==1)
    payload=json.dumps(data[key],ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    page=template.replace("/*__PUZZLE__*/",payload)
    marker={"date":data[key]["label"],"sha256":hashlib.sha256(page.encode()).hexdigest()}
    if os.environ.get("GITHUB_EVENT_NAME")=="schedule" and already_live(marker):
        print("A mai változat már éles; nincs ismételt publikálás.")
        output(False)
        return
    dest=ROOT/"dist"
    dest.mkdir(exist_ok=True)
    (dest/"index.html").write_text(page,encoding="utf-8")
    (dest/"advent-release.json").write_text(json.dumps(marker),encoding="utf-8")
    print(f"Publikálható: {key}. feladvány, {marker['date']}.")
    output(True)

if __name__=="__main__":
    try:
        main()
    except Exception:
        print("::error::A feladvány előkészítése sikertelen. Ellenőrizd a titkos csomagot és a konfigurációt.",file=sys.stderr)
        sys.exit(1)
