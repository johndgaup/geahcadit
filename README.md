# Marbolon

Appen het Geahcadit før. Kodelageret, nettadressen, databasene og merket `geahcadit` i filene har beholdt det navnet, så eldre data og filer virker.

Mobilapp for daglig drift i reindriften: notater, geahcadit, telling, reinmerker, tap, slakt, flytting, fôring, utgifter og oppgaver. Den installeres fra nettleseren og virker uten nett.

Alt som registreres, ligger bare på telefonen. Kodelageret inneholder ingen merker, navn eller kalver, og slike data skal ikke legges inn her.

- `index.html`: hele appen
- `sw.js`: gjør at appen åpnes uten nett
- `pc-versjon.py`: lager PC-versjonen, én fil som åpnes rett fra en mappe
- `versjon.sh`: kjøres før hver utgivelse, ellers får ikke telefonene den nye versjonen
- `kart.js`: det enkle kartet i oppholdskartet, reserve når Norgeskart mangler, laget med `kartdata/bygg-kart.py` av åpne data fra Kartverket (CC BY 4.0) og Natural Earth
- Grenen `gh-pages` er den som ligger ute. Den skal være lik `main`.
- `font*.woff2`: Schibsted Grotesk, lisens i `font-license.txt`

## Lage en ny del

Legg til en linje i `LOGS` (skjemaet) og en i `VIEWS`, `INFO` (startsiden) og `ICO` (ikonet) i `index.html`.

## Siidaer

Hvor et merke hører til, er en egen hendelse (`place`), ikke et felt på merket. `siida` er navnet på en mappe, og `link` sier at to siidaer er den samme. De tre typene ligger under `siida` i filen, så eldre versjoner leser resten uten feil. Det egen siida har bestemt om et merke, går foran det andre har bestemt.

## Personvern

Reinmerker og eiernavn skal aldri legges inn i kodelageret, i testdata eller i skjermbilder. Appen sender ingen registreringer ut av telefonen. Data forlater den bare når brukeren selv deler en fil eller kopierer en liste.

Posisjoner fra GPS-bjeller ligger i en egen database (`geahcadit-spor`) og er verken med i deling eller sikkerhetskopi. Appen sender dem aldri ut.

## Norgeskart i Oppholdskart

Detaljert kart uten dekning ligger i `kart/`, som én fil per rute på omtrent 28 × 28 km for hele Finnmark og nabostrøkene. Filene er laget med `kartdata/bygg-kartruter.py` av Kartverkets N50 Raster (nivå 13), N100 Raster (nivå 12) og det Kartverket eier alene i karttjenesten (nivå 9–11). Alt er © Kartverket, CC BY 4.0. Brukeren velger rutene i Oppholdskart, og de lagres i `geahcadit-kart`. Lag alltid rutene for hele området, aldri bare for ett sted, så kodelageret ikke viser hvor noen har rein.

Egne stedsnavn kan hentes fra en GPX-fil (`wpt`). De ligger i databasen `geahcadit-spor` på enheten, som posisjonene, og følger verken med ved deling eller i sikkerhetskopien. Legg aldri en slik fil i kodelageret.

Kartutsnittene hentes fra `cache.kartverket.no`, og bare mens Oppholdskart er åpent med «Norgeskart» valgt. Kartverket kan da se omtrent hvilket område som vises, og adressen til nettstedet appen ligger på, men ikke posisjoner eller bjellenummer. Med «Enkelt kart» hentes ingenting. Sperren øverst i `index.html` slipper bare gjennom denne ene adressen.

- [Vilkårene](https://www.kartverket.no/api-og-data/vilkar-for-bruk) er CC BY 4.0, og «© Kartverket» skal vises. Nivå 12–20 har data Kartverket ikke eier alene, og de kan ikke kopieres uten særskilt tillatelse. Derfor lagres bare nivå 11 og grovere for bruk uten dekning, i databasen `geahcadit-kart`.
- Kartverket [stenger adressen 13. april 2027](https://cache.kartverket.no/). Ny tjeneste kommer 7. januar 2027. Bytt da `FLIS` og sperren i `index.html`, og adressen i `pc-versjon.py`. Uten bytte vises det enkle kartet og det som er lagret.

«Send registreringer» tar bare med kalver, merker og tellinger. Brukeren velger hvilke siidaer merkene skal være med fra, og bare egen siida er valgt fra start. Merker fra andre siidaer som er brukt på kalver i filen, følger likevel med, og vinduet sier hvor mange. Filen sier også hvilken siida den kommer fra (navn og telefonens id). Notater, tap, slakt, flytting, helse, utgifter og oppgaver er bare med i sikkerhetskopien.

Begge filene kan låses med passord (PBKDF2 og AES-GCM i nettleseren). Eldre versjoner av merker og notater, og det som er angret, slettes fra databasen neste gang appen åpnes.
