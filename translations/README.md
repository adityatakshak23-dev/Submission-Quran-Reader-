# Translation packs

English is installed and has been [checked against the supplied edition](ENGLISH_AUDIT.md). No additional translation text is bundled. Italian, French and Spanish were reviewed as source candidates on 25 December 2026; the earlier Persian findings are retained. The language mechanism is ready for reviewed source files; publishing this code alone will not enable those translations.

## Source selection

Use a translation based on **Rashad Khalifa's English Quran: The Final Testament**. Preserve its wording, headings and footnotes as supplied. Record the actual translator or community translation team; do not identify Khalifa as the direct Italian/Persian translator. Have a fluent reviewer check the text against the source edition, including reference alignment, and establish permission for displaying and distributing the text in the bot. A field in JSON records that decision; it does not verify translation accuracy or grant rights.

Source review updated on 25 December 2026; see [verification findings](VERIFICATION.md):

- Persian (Laleh): https://www.masjidtucson.org/farsi/ links to an edition whose front matter explicitly identifies Laleh as the Persian translator and Rashad Khalifa as the English translator: https://www.masjidtucson.org/farsi/Quran/FrontMatter.pdf . Provenance is confirmed. The stated noncommercial photocopy/print allowance does not establish a clear digital redistribution permission for this bot; the complete text has not been validated.
- Persian (Hamid Saraydarpour): https://wikisubmission.org/library/work/quran-the-final-testament-persian identifies a separate translator. Its published credits describe translation from Khalifa's English. The complete dataset could not be retrieved reliably for validation. Do not mix it with Laleh's edition or assume the site's software license licenses the translation.
- Italian: https://submission.ws/it/quran presents a Khalifa-based text, but the sampled wording did not pass review. The visible 1:3 rendering repeats the same Italian adjective for both attributes, and 1:5–6 contain grammatical problems. No replacement wording has been silently inserted.
- Masjid Tucson's Italian page currently links appendices 4–38, not a complete Italian Quran: https://www.masjidtucson.org/italian/ .
- French: https://masjidparis.org/coran/ links a 2021 PDF and a different 2024 web edition. The PDF explicitly identifies Khalifa's English as its basis, and all 6,234 numbered verse starts match the expected sequence. Full linguistic/footnote review and permission for digital redistribution here remain pending. The 2024 web edition has damaged verse labels and wording problems and must not be used to fill the PDF's text automatically.
- Spanish: https://wikisubmission.org/legal/rights credits DeepL and explicitly identifies machine versions as not yet reviewed by a translator. A separate candidate at https://submission.ws/es/quran contains grammatical problems in the samples checked and has no named Spanish translator established by this review. Neither candidate is approved.

These are research candidates, not installed or approved editions. No automatic scripture translation or external fetching happens at runtime.

## Format and deployment

Create UTF-8 `it.json`, `fa.json`, `fr.json`, `es.json`, or another supported language-code file in this directory. Alternatively, keep the files on the existing persistent volume and set `READER_TRANSLATIONS_DIR=/data/translations`. An explicitly configured directory replaces the bundled directory. Restart the reader after adding or changing files; the catalog is cached for the running process.

Each pack uses this shape. This example is intentionally incomplete and contains no scripture text; it will be rejected by the loader:

```json
{
  "schema_version": 1,
  "language": "it",
  "basis": "rashad-khalifa-english",
  "approved": false,
  "reviewed_by": "",
  "translator": "Name of the actual Italian translator or team",
  "edition": "Edition name and revision",
  "source_url": "https://example.org/source-edition",
  "reuse_permission": "Record the applicable source permission here",
  "verses": {
    "1:1": {"text": "REPLACE WITH REVIEWED SOURCE TEXT", "heading": "", "notes": []}
  }
}
```

The `verses` keys must exactly match `locations.json` in this repository. Do not shift verse references, invent missing passages, or copy English text into gaps. Each verse has `text`, `heading` (an empty string is allowed), and `notes` (an array of objects containing `text`). Supply the source edition's actual notes or leave the array empty when it has none. Do not silently attach English notes to another language.

Set `approved` to true only after completing source and language review, and name the reviewer. Validate before deployment:

```bash
python -c "from pathlib import Path; from translations import read_pack; read_pack(Path('translations/it.json'), 'it'); print('Italian pack structure validated')"
```

Structural validation checks approval metadata, duplicate JSON keys, complete reference alignment, nonempty verse text, headings/notes, and HTTPS attribution links. It does not evaluate linguistic accuracy. Invalid files are logged and excluded; English remains usable. `/quran_languages` reports what is actually installed.

After deploying a reviewed pack, verify a short passage, a long passage, Persian direction, next/previous navigation, Arabic/transliteration toggles, and a private language selection in the intended Discord server. The offline tests use clearly marked synthetic text, never an invented Quran translation.
