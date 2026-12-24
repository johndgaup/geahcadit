# Geahcadit

Mobilapp for daglig drift i reindriften: notater, geahcadit, telling, reinmerker, tap, slakt, flytting, fôring, utgifter og oppgaver. Den installeres fra nettleseren og virker uten nett.

Alt som registreres, ligger bare på telefonen. Kodelageret inneholder ingen merker, navn eller kalver, og slike data skal ikke legges inn her.

- `index.html`: hele appen
- `sw.js`: gjør at appen åpnes uten nett
- `pc-versjon.py`: lager PC-versjonen, én fil som åpnes rett fra en mappe
- `versjon.sh`: kjøres før hver utgivelse, ellers får ikke telefonene den nye versjonen
- `kart.js`: kartet i oppholdskartet, laget med `kartdata/bygg-kart.py` av åpne data fra Kartverket (CC BY 4.0) og Natural Earth
- Grenen `gh-pages` er den som ligger ute. Den skal være lik `main`.
- `font*.woff2`: Schibsted Grotesk, lisens i `font-license.txt`

## Lage en ny del

Legg til en linje i `LOGS` (skjemaet) og en i `VIEWS` og `INFO` (startsiden) i `index.html`.

## Personvern

Reinmerker og eiernavn skal aldri legges inn i kodelageret, i testdata eller i skjermbilder. Appen sender ingenting ut av telefonen. Data forlater den bare når brukeren selv deler en fil eller kopierer en liste.

Posisjoner fra GPS-bjeller ligger i en egen database (`geahcadit-spor`) og er verken med i deling eller sikkerhetskopi. Kartet hentes ikke fra noen karttjeneste, så ingen får vite hvor flokken er.

«Send registreringer» tar bare med kalver, merker og tellinger. Notater, tap, slakt, flytting, helse, utgifter og oppgaver er bare med i sikkerhetskopien.

Begge filene kan låses med passord (PBKDF2 og AES-GCM i nettleseren). Eldre versjoner av merker og notater, og det som er angret, slettes fra databasen neste gang appen åpnes.
