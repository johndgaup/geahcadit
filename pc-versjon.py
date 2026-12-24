#!/usr/bin/env python3
"""Lager PC-versjonen: én fil som åpnes rett fra en mappe, uten nett (bare Norgeskart i Oppholdskart hentes fra nettet). Bruk: python3 pc-versjon.py UTFIL"""
import base64, re, sys
s = open('index.html', encoding='utf-8').read()
for f in ('font.woff2', 'font-ext.woff2'):
    s = s.replace(f'url({f})', 'url(data:font/woff2;base64,' + base64.b64encode(open(f, 'rb').read()).decode() + ')')
s = re.sub(r'<link rel="(manifest|apple-touch-icon|icon)"[^>]*>', '', s)
s = s.replace("font-src 'self'; connect-src 'self' https://cache.kartverket.no/v1/wmts/; manifest-src 'self'; worker-src 'self'", "font-src data:; connect-src https://cache.kartverket.no/v1/wmts/ https://johndgaup.github.io/geahcadit/kart/")
k = open('kart.js', encoding='utf-8').read()
assert '</script' not in k and s.count("<script>\n'use strict'") == 1
s = s.replace("<script>\n'use strict'", '<script>' + k + "</script>\n<script>\n'use strict'")
assert "font-src data:; connect-src https://cache.kartverket.no/v1/wmts/ https://johndgaup.github.io/geahcadit/kart/;" in s and 'url(font' not in s
open(sys.argv[1], 'w', encoding='utf-8').write(s)
