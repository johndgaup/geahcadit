# Geahcadit

Mobilapp for reinmerker og geahcadit. Den installeres fra nettleseren og virker uten nett.

Alt som registreres, ligger bare på telefonen. Kodelageret inneholder ingen merker, navn eller kalver, og slike data skal ikke legges inn her.

- `index.html`: hele appen
- `sw.js`: gjør at appen åpnes uten nett
- `pc-versjon.py`: lager PC-versjonen, én fil som åpnes rett fra en mappe
- `versjon.sh`: kjøres før hver utgivelse, ellers får ikke telefonene den nye versjonen
- Grenen `gh-pages` er den som ligger ute. Den skal være lik `main`.
- `font*.woff2`: Schibsted Grotesk, lisens i `font-license.txt`

## Personvern

Reinmerker og eiernavn skal aldri legges inn i kodelageret, i testdata eller i skjermbilder. Appen sender ingenting ut av telefonen. Data forlater den bare når brukeren selv deler en fil eller kopierer en liste.
