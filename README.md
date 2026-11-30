> **2026-os adventi üzemmód:** a napi publikálás új leírása: [ADVENT_README.md](ADVENT_README.md). A korábbi kézi konfigurációs útmutató az eredeti üzemmódhoz tartozik.

# Karácsonyi szókereső

Ingyenes, statikus, mobilbarát szókereső GitHub Pages-re. A játékosok nem regisztrálnak; egymástól függetlenül játszanak. A játékban nincs feladványszerkesztő, adminfelület, adatbázis vagy szerveroldali API.

## Első publikálás (Windows, Git)

1. Jelentkezz be a GitHubon, és hozz létre egy **Public** repositoryt `karacsonyi_jatek` néven. Ne kérj előre README-t, .gitignore-t vagy licencet (üres repo).
2. Csomagold ki a ZIP-et. A kicsomagolt mappában, ahol a `feladvany.json` található, nyiss PowerShellt vagy Git Basht. A `.github` mappának is itt kell lennie.
3. A következő parancsokat futtasd, a `FELHASZNALONEV` helyére a saját GitHub-nevedet írva:

```bash
git init
git add .
git commit -m "Karacsonyi szokereso elso verzio"
git branch -M main
git remote add origin https://github.com/FELHASZNALONEV/karacsonyi_jatek.git
git push -u origin main
```

   Ha még nincs Git-identitásod, a commit előtt add meg a `git config --global user.name "SAJAT NEV"` és `git config --global user.email "SAJAT EMAIL"` értékeket. A push során jelentkezz be a GitHub-fiókodba. A GitHub Desktop is használható: add hozzá a kicsomagolt mappát helyi repositoryként, commitold, majd publikáld nyilvános repositoryként. Ha már létrehoztad az üres repót, a fenti Git-parancsok a legegyértelműbbek.
4. A repositoryban: **Settings → Pages → Build and deployment → Source → GitHub Actions**. Ha a workflow még nem futott sikeresen, lépj az **Actions** fülre, válaszd a **Szókereső publikálása** workflow-t, majd **Run workflow → main → Run workflow**.
5. A sikeres futás után a Settings → Pages oldalon megjelenik az éles link: `https://FELHASZNALONEV.github.io/karacsonyi_jatek/`. Ezt oszd meg a játékosokkal. A link nem változik a napi frissítésekkor.

Hivatalos leírás: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

## Napi új feladvány – a GitHub weboldalán

1. Nyisd meg a saját repositorydat, és a `main` ágon kattints a `feladvany.json` fájlra.
2. Kattints a ceruza ikonra (Edit this file).
3. Módosítsd a `szavak`, `megfejtes`, `feladvany_azonosito` mezőket. A többi értéket meghagyhatod. A `feladvany_azonosito` lehet dátum, például `2026-12-02`.
4. **Commit changes** – mentsd közvetlenül a main ágra. A GitHub Actions automatikusan előállítja és ellenőrzi a rácsot, majd publikálja a játékot. A játékosoknak ugyanazt a linket küldheted.
5. Az Actions fülön ellenőrizd a sikeres (zöld) futást. Ha a generátor nem talál megfelelő rácsot, a build hibával megáll; ilyenkor a korábbi éles feladvány változatlan marad. Próbálkozz másik `mag` értékkel, vagy módosíts a szavakon. A hibát az Actions naplója jelzi.

### Példa konfiguráció

```json
{
  "cim": "Karácsonyi szókereső",
  "feladvany_azonosito": "2026-12-01",
  "szavak": ["karácsony", "doboz", "fenyő", "ablak", "dísz", "család", "ajándék"],
  "megfejtes": "Mátyás király",
  "nehezseg": "medium",
  "mag": 42,
  "ido_mero": true,
  "gratulacio": "Gratulálok! Ügyesen megtaláltad az összes szót és megfejtetted a karácsonyi rejtvényt!"
}
```

- A szavak és a megfejtés magyar ékezetes betűket is tartalmazhatnak. A generátor nagybetűre alakít, szóközt és írásjeleket elhagy. A betűrácsban a magyar többjegyű betűk (pl. NY) külön karakterek.
- `easy`: jobbra vagy lefelé; `medium`: jobbra, lefelé és két lefelé irányuló átlóban; `hard`: mind a nyolc irányban. A játékban mindkét végpont felől kijelölhető egy szó.
- `mag`: a generátor reprodukálható véletlen magja; változtatásával más elrendezést keres.
- `ido_mero`: `true` vagy `false`; csak tájékoztató jellegű, nincs pontszám vagy időkorlát.
- A generátor 1–20 különböző, 2–18 betűs szót, 1–100 betűs megfejtést és 3–18 mezős oldalhosszakat kezel. Ezek felső korlátok, nem garantáltan összeállítható kombinációk. A szavak ne legyenek egymás részszavai. Nem töltünk be véletlen zavaró betűket: minden megmaradó betű a megfejtés része. A keresés korlátozott, ezért érvényes rács létezése esetén is előfordulhat sikertelen generálás.

## Helyi kipróbálás

A letöltéshez mellékelt önálló HTML már tartalmazza az első játékot. Vagy a repository gyökérmappájában (Python 3 szükséges, külső csomag nem):

```bash
python generate.py
```

Nyisd meg a `dist/index.html` fájlt egy normál böngészőben. Alternatívaként:

```bash
python -m http.server 8000 --directory dist
```

Majd nyisd meg a `http://localhost:8000` címet. Ellenőrzés: `python -m unittest -v`.

## Jogosultság és adatvédelem

A nyilvános repo olvasható, de csak a tulajdonos és az általa írási joggal felruházott fiókok tudják az eredetit módosítani. Ne adj másoknak írási jogot. A játékosok nem módosíthatják a közzétett feladványt a játékból. Forkot készíthetnek vagy saját böngészőjükben átírhatják a kódot, de az nem befolyásolja mások játékát vagy az eredeti oldalt. A helyi előrehaladás és időmérés a böngésző localStorage tárhelyén marad; nem gyűjtünk játékosadatokat.

**Fontos:** a GitHub Free nyilvános repositoryjában a megfejtés és a szólista elolvasható. A kiszolgált HTML-ből is kiolvashatók. Ez nem csalásbiztos játék. Az új konfiguráció azonosítója és tartalma alapján külön mentési kulcs készül; egy új feladvány nem tölti be a régi haladást. Ugyanazon eszköz azonos böngészőprofiljában a mentés közös. Ha külön játékosok ugyanazon profilt használják, kezdjék újra a játékot vagy használjanak külön profilt.

## Fájlok

- `feladvany.json`: napi szerkesztéshez.
- `generate.py`: rácskészítés, egyediség- és megfejtésellenőrzés, HTML-generálás.
- `src/index.html`: sablon, CSS és JavaScript.
- `.github/workflows/pages.yml`: automatikus build és publikálás.
- `test_generate.py`: a generátor automatikus tesztjei.
- `dist/index.html`: helyben generált önálló HTML; nem szükséges commitolni.

## 2. verzió

A megfejtés ellenőrzése az Ellenőrzés gombbal és Enterrel is működik, HTML-űrlap beküldése nélkül. Üres és hibás válasz esetén külön visszajelzés jelenik meg. A fejléc szövege a karácsonyi ablak utcanevére utal.
