#!/usr/bin/env python3
"""Local-only preview of a private Advent puzzle; does not publish to GitHub."""
import argparse
import functools
import json
import tempfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from advent_publish import ROOT, validate, fill_decoys, require

def main():
    parser=argparse.ArgumentParser(description="Helyi adventi tesztoldal, publikálás nélkül.")
    parser.add_argument("--bundle",required=True,type=Path,help="A titkos TXT csomag helyi fájlja, a repositoryn kívül.")
    parser.add_argument("--day",required=True,type=int,choices=range(2,24),metavar="02-23")
    parser.add_argument("--port",type=int,default=8000)
    args=parser.parse_args()
    bundle=args.bundle.resolve()
    if bundle.is_relative_to(ROOT.resolve()):
        parser.error("A titkos csomagot a repositoryn kívül tárold.")
    data=json.loads(bundle.read_text(encoding="utf-8-sig"))
    validate(data)
    p=fill_decoys(data[f"{args.day:02d}"])
    p={**p,"id":"local-preview-"+p["id"]}
    template=(ROOT/"src"/"index.html").read_text(encoding="utf-8")
    require(template.count("/*__PUZZLE__*/")==1)
    payload=json.dumps(p,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    with tempfile.TemporaryDirectory(prefix="advent-preview-") as folder:
        (Path(folder)/"index.html").write_text(template.replace("/*__PUZZLE__*/",payload),encoding="utf-8")
        handler=functools.partial(SimpleHTTPRequestHandler,directory=folder)
        with ThreadingHTTPServer(("127.0.0.1",args.port),handler) as server:
            print(f"Helyi teszt: http://127.0.0.1:{args.port}/ — leállítás: Ctrl+C",flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass

if __name__=="__main__":
    main()
