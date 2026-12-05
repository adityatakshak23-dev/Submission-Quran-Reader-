"""Optional Quran reading layers. Source files are pinned and bundled at build time.
Arabic: Tanzil Project, CC BY 3.0 with verbatim terms (notice retained in file).
Transliteration: Tanzil English Transliteration, non-commercial use.
https://tanzil.net/docs/Text_License | https://tanzil.net/trans/
These reading spellings are not a verified Code 19 counting edition.
"""
from pathlib import Path
from functools import lru_cache
from html.parser import HTMLParser
import hashlib
import urllib.request

DATA = Path(__file__).parent / 'reading_sources'
CHECKSUMS = {'arabic': 'bf4f57b968d03f4131c070b1e285da9be0e0a108a21c910e872801ca273312c8', 'translit': '8c20d95e484534e921cd2e0d2546aab7f5300090c0bd76697095b3ca1db1e01d'}
BASE = 'https://unitedsubmittersinternational.org/books/reading-sources/'

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def plain_text(value):
    parser = PlainText()
    parser.feed(value)
    return ''.join(parser.parts)

@lru_cache(maxsize=2)
def load_layer(kind):
    raw = (DATA / (kind + '.txt')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != CHECKSUMS[kind]:
        raise ValueError('Reading source checksum mismatch: ' + kind)
    rows = {}
    for line in raw.decode('utf-8').splitlines():
        bits = line.split('|', 2)
        if len(bits) == 3 and bits[0].isdigit() and bits[1].isdigit():
            ref = bits[0] + ':' + bits[1]
            if ref in rows: raise ValueError('Duplicate reading reference')
            rows[ref] = bits[2] if kind == 'arabic' else plain_text(bits[2])
    if len(rows) != 6236: raise ValueError('Incomplete reading source')
    return rows

def reading_layers(ref, arabic=True, transliteration=True):
    result = []
    if arabic: result.append(('Arabic', load_layer('arabic')[ref]))
    if transliteration: result.append(('Transliteration', load_layer('translit')[ref]))
    return result

def download_sources():
    DATA.mkdir(exist_ok=True)
    for kind, expected in CHECKSUMS.items():
        raw = urllib.request.urlopen(BASE + kind + '.txt', timeout=60).read()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Download checksum mismatch: ' + kind)
        (DATA / (kind + '.txt')).write_bytes(raw)
        load_layer(kind)

if __name__ == '__main__':
    for kind in CHECKSUMS: load_layer(kind)
    print('Validated Arabic and transliteration: 6236 references each.')
