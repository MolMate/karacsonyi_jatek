# Adventi automatikus publikálás (2026)

A napi játékot az `advent_publish.py` készíti elő a `ADVENT_PUZZLES_2026` nevű **repository secret** tartalmából. A 22 előre legenerált rácsot tartalmazó titkos csomagot tilos a nyilvános repositoryba commitolni. A Secret létrehozása: Settings → Secrets and variables → Actions → New repository secret. Az első ellenőrzés: Actions → Szókereső publikálása → Run workflow → validate_only.

02 → december 1., 03 → december 2., …, 23 → december 22. Magyar idő szerint 01:00, tartalék futásokkal. A rendszer a tényleges budapesti időt vizsgálja; jövőbeli feladványt nem publikál. A teljes csomagot minden futás validálja. Hibánál a meglévő éles oldal marad. December 22. után az utolsó játék marad elérhető. A manuális futtatás is csak az esedékes feladványt teheti közzé. Az eredeti feladvany.json már nem az időzített publikálás bemenete. Egyes rácsok semleges üres mezőket tartalmaznak, amelyek nem számítanak betűnek és nem jelölhetők ki. A nyilvános artifact csak az esedékes HTML-t és egy technikai verziójelzőt tartalmaz. A mai megfejtés a kliensoldali kódból kiolvasható. A GitHub Actions ütemezése nem garantál percre pontos indulást.

