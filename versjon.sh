#!/bin/sh
# Setter VERSION i sw.js ut fra innholdet. Kjøres før hver utgivelse.
cd "$(dirname "$0")" || exit 1
v=$( (cat index.html kart.js manifest.webmanifest font*.woff2 icon-*.png; grep -v '^const VERSION' sw.js) | sha256sum | cut -c1-10)
sed -i "s/^const VERSION=.*/const VERSION='geahcadit-$v';/" sw.js
grep '^const VERSION' sw.js
