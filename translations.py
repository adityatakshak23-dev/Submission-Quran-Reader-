"""Local Khalifa-based editions, with explicit reviewed/unreviewed status.

Complete draft packs may be enabled without claiming a linguistic review.
No automatic translation, runtime scripture API, or fallback to another edition.
"""
from dataclasses import dataclass
from functools import lru_cache
import json
import logging
import os
from pathlib import Path
from urllib.parse import urlsplit

from source import InputError, refs, text_corpus

LANGUAGES = {
    'en': ('English', False),
    'it': ('Italiano', False),
    'fa': ('فارسی · Persian', True),
    'ur': ('اردو · Urdu', True),
    'fr': ('Français', False),
    'es': ('Español', False),
    'tr': ('Türkçe', False),
    'id': ('Bahasa Indonesia', False),
    'hi': ('हिन्दी · Hindi', False),
    'bn': ('বাংলা · Bengali', False),
    'de': ('Deutsch', False),
    'pt': ('Português', False),
}
ALIASES = {'english': 'en', 'italian': 'it', 'italiano': 'it',
           'persian': 'fa', 'farsi': 'fa', 'فارسی': 'fa',
           'french': 'fr', 'français': 'fr', 'francais': 'fr',
           'spanish': 'es', 'español': 'es', 'espanol': 'es'}
DATA = Path(os.getenv('READER_TRANSLATIONS_DIR', Path(__file__).parent / 'translations'))


@dataclass(frozen=True)
class Edition:
    code: str
    translator: str
    source_url: str
    verses: dict
    review_status: str = 'reviewed'
    machine_translated: bool = False
    publisher: str = ''

    @property
    def label(self):
        return LANGUAGES[self.code][0]

    @property
    def rtl(self):
        return LANGUAGES[self.code][1]

    @property
    def unreviewed(self):
        return self.review_status == 'unreviewed'

    @property
    def menu_label(self):
        return self.label + (' · Unreviewed' if self.unreviewed else '')

    @property
    def status_note(self):
        if self.unreviewed:
            return ('Unreviewed machine translation — corrections pending' if self.machine_translated
                    else 'Unreviewed translation — corrections pending')
        return 'Reviewed edition'


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


def _text(value, label, maximum=100000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError('Invalid ' + label)
    return value


def read_pack(path, code):
    if code not in LANGUAGES or code == 'en':
        raise ValueError('Unsupported language pack')
    data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique_object)
    if not isinstance(data, dict):
        raise ValueError('Language pack must be an object')
    version = data.get('schema_version')
    if type(version) is not int or version not in (1, 2) or data.get('language') != code:
        raise ValueError('Wrong schema version or language')
    if data.get('basis') != 'rashad-khalifa-english':
        raise ValueError('Only Rashad Khalifa-based editions may be loaded')
    status = 'reviewed' if version == 1 else data.get('review_status')
    if status not in ('reviewed', 'unreviewed'):
        raise ValueError('Missing or invalid review status')
    if version == 2 and data.get('enabled') is not True:
        raise ValueError('Language pack is not enabled')
    if status == 'reviewed':
        if data.get('approved') is not True:
            raise ValueError('Reviewed editions must be approved')
        _text(data.get('reviewed_by'), 'reviewer', 200)
    elif data.get('approved') is not False or data.get('reviewed_by') not in ('', None):
        raise ValueError('Unreviewed editions must not claim approval or a reviewer')
    machine = data.get('machine_translated', False)
    if type(machine) is not bool:
        raise ValueError('Machine translation status must be a boolean')
    publisher = data.get('publisher', '')
    if not isinstance(publisher, str) or len(publisher) > 150:
        raise ValueError('Invalid publisher')
    translator = _text(data.get('translator'), 'translator', 150)
    _text(data.get('edition'), 'edition', 200)
    _text(data.get('reuse_permission'), 'reuse permission', 2000)
    url = _text(data.get('source_url'), 'source URL', 1000)
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Source URL must be a public HTTPS URL')
    verses = data.get('verses')
    if not isinstance(verses, dict) or set(verses) != set(refs):
        raise ValueError('Verse references must exactly match the bundled English edition')
    for ref, entry in verses.items():
        if not isinstance(entry, dict):
            raise ValueError('Invalid verse entry: ' + ref)
        _text(entry.get('text'), 'verse text at ' + ref)
        if not isinstance(entry.get('heading'), str):
            raise ValueError('Missing heading at ' + ref)
        if not isinstance(entry.get('notes'), list):
            raise ValueError('Missing notes array at ' + ref)
        for note in entry['notes']:
            if not isinstance(note, dict):
                raise ValueError('Invalid note at ' + ref)
            _text(note.get('text'), 'note at ' + ref)
    return Edition(code, translator, url, verses, status, machine, publisher)


@lru_cache(maxsize=1)
def catalog():
    editions = {'en': Edition('en', 'Rashad Khalifa', '', text_corpus())}
    for code in LANGUAGES:
        if code == 'en':
            continue
        path = DATA / (code + '.json')
        if path.exists():
            try:
                editions[code] = read_pack(path, code)
            except (OSError, ValueError, TypeError) as exc:
                logging.error('Language pack %s unavailable: %s', code, exc)
    return editions


def edition(language='en'):
    code = ALIASES.get(language.strip().casefold(), language.strip().casefold())
    result = catalog().get(code)
    if result is None:
        available = ', '.join(item.label for item in catalog().values())
        raise InputError('That translation is not installed yet. '
                         'Available: ' + available + '. Use /quran_languages for details.')
    return result
