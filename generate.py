#!/usr/bin/env python3
"""Build a static word search. Only the generated site is deployed."""
import argparse
import hashlib
import json
import random
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALL_DIRS = [(r,c) for r in (-1,0,1) for c in (-1,0,1) if r or c]
DIRS = {'easy': [(0,1),(1,0)], 'medium': [(0,1),(1,0),(1,1),(1,-1)], 'hard': ALL_DIRS}

def normalize(s):
    s = unicodedata.normalize('NFC', s).upper()
    return ''.join(ch for ch in s if ch.isalpha())

def candidates(word, rows, cols, dirs):
    for r in range(rows):
        for c in range(cols):
            for dr,dc in dirs:
                if 0 <= r+(len(word)-1)*dr < rows and 0 <= c+(len(word)-1)*dc < cols:
                    yield tuple((r+i*dr)*cols+c+i*dc for i in range(len(word)))

def unique_occurrences(board, words, paths, rows, cols):
    for w in words:
        hits = {min(p,p[::-1]) for p in candidates(w,rows,cols,ALL_DIRS)
                if all(board[i]==ch for i,ch in zip(p,w))}
        p = paths[w]
        if hits != {min(p,p[::-1])}:
            return False
    return True

def generate(words, answer, difficulty, seed):
    total = sum(map(len,words)); maxlen=max(map(len,words)); free=len(answer)
    # Near-square compact boards first, with enough length for the longest word.
    dims = [(r,c) for r in range(3,19) for c in range(r,19)
            if c>=maxlen or (difficulty!='easy' and max(r,c)>=maxlen)]
    dims = [(r,c) for r,c in dims if maxlen <= r*c-free <= total]
    dims.sort(key=lambda d: (abs(d[0]-d[1])*2 + (total+free-d[0]*d[1])*.35, -d[0]*d[1]))
    rng=random.Random(seed)
    deadline=time.monotonic()+60
    ordered=sorted(words,key=len,reverse=True)
    for rows,cols in dims:
        n=rows*cols; target=n-free
        if total-target<0: continue
        opts={w:list(candidates(w,rows,cols,DIRS[difficulty])) for w in words}
        if any(not p for p in opts.values()): continue
        for attempt in range(12):
            board=['']*n; paths={}; budget=[1800]
            def search(k, used):
                budget[0]-=1
                if time.monotonic()>deadline: raise ValueError("A generálás időkorlátja lejárt. Módosítsd a magot vagy a szólistát.")
                if budget[0]<0: return None
                if k==len(ordered):
                    if used!=target: return None
                    fill=iter(answer); full=[ch or next(fill) for ch in board]
                    if not unique_occurrences(full,words,paths,rows,cols): return None
                    if difficulty=='medium' and len(words)>=3 and not any(abs(p[1]-p[0]) in (cols-1,cols+1) and p[0]//cols!=p[1]//cols for p in paths.values()): return None
                    if difficulty=='medium' and len(words)>=5 and rows>=min(map(len,words)) and not any(p[1]-p[0]==cols for p in paths.values()): return None
                    return full,dict(paths)
                w=ordered[k]; remaining=sum(map(len,ordered[k+1:])); choices=[]
                for p in opts[w]:
                    if any(board[i] and board[i]!=ch for i,ch in zip(p,w)): continue
                    new=sum(not board[i] for i in p)
                    if used+new>target or used+new+remaining<target: continue
                    # Spread the overlap budget across the remaining words.
                    desired=(target-used)/(len(ordered)-k)
                    score=rng.random()*2.5+abs(new-min(len(w),desired))*.28
                    choices.append((score,p,new))
                choices.sort(key=lambda t:t[0])
                for _,p,new in choices:
                    if budget[0]<0: break
                    changed=[i for i in p if not board[i]]
                    for i,ch in zip(p,w): board[i]=ch
                    paths[w]=p
                    result=search(k+1,used+new)
                    if result: return result
                    for i in changed: board[i]=''
                    del paths[w]
                return None
            result=search(0,0)
            if result:
                full,paths=result
                return rows,cols,full,paths
    raise ValueError('Nem találtam érvényes rácsot. Próbálj másik magot, rövidebb szavakat vagy módosított szólistát. A játék nem kerül felülírásra.')

def build(config):
    words=[normalize(w) for w in config['szavak']]; answer=normalize(config['megfejtes'])
    if not 1<=len(words)<=20 or any(not 2<=len(w)<=18 for w in words) or len(set(words))!=len(words):
        raise ValueError('1–20 különböző, 2–18 betűs szót adj meg.')
    if any(w in v or w[::-1] in v for w in words for v in words if w!=v):
        raise ValueError('Ne adj meg olyan szót, amely egy másik szó része (visszafelé sem).')
    if not 1<=len(answer)<=100: raise ValueError('A megfejtés 1–100 betűből állhat.')
    difficulty=config.get('nehezseg','medium')
    if difficulty not in DIRS: raise ValueError('A nehézség easy, medium vagy hard lehet.')
    rows,cols,board,paths=generate(words,answer,difficulty,config.get('mag',42))
    used={i for p in paths.values() for i in p}
    assert ''.join(ch for i,ch in enumerate(board) if i not in used)==answer
    assert unique_occurrences(board,words,paths,rows,cols)
    data={'title':config.get('cim','Karácsonyi szókereső'),'label':str(config.get('feladvany_azonosito','')),'rows':rows,'cols':cols,'board':board,'words':words,'paths':paths,'answer':config['megfejtes'],'answerNormalized':answer,'timer':bool(config.get('ido_mero',True)),'message':config.get('gratulacio','Gratulálok!')}
    data['id']=hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:20]
    return data

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--out',default=str(ROOT/'dist'/'index.html')); args=parser.parse_args()
    config=json.loads((ROOT/'feladvany.json').read_text(encoding='utf-8-sig'))
    data=build(config)
    template=(ROOT/'src'/'index.html').read_text(encoding='utf-8')
    encoded=json.dumps(data,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    page=template.replace('/*__PUZZLE__*/',encoded)
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(page,encoding='utf-8')
    print(f'Ellenőrzött rács: {data["rows"]} × {data["cols"]}; {len(data["words"])} szó; {len(data["answerNormalized"])} megmaradó betű. {out}')
if __name__=='__main__': main()
