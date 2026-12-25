# Unreviewed language installation — 25 December 2026

The server operator requested installation now, with translation corrections to follow. Persian, French and Spanish are therefore bundled and enabled as **unreviewed** editions. English remains the default. No completed linguistic review or translator certification is claimed.

| File | Source column | Credit shown | Status |
| --- | --- | --- | --- |
| `fa.json` | `persian` | WikiSubmission source; individual translator attribution for this legacy snapshot remains pending | Unreviewed; right-to-left |
| `fr.json` | `french` | Masjid Paris, as credited by WikiSubmission | Unreviewed |
| `es.json` | `spanish` | DeepL, as credited by WikiSubmission | Unreviewed machine translation |

Each pack has all **6,234 numbered verse references**, exactly matching `locations.json`; no verse is filled from English. All **112 source opening formulas** are preserved in the first numbered verse's heading. The source provides **398 nonempty footnote records** per language, attached at their home verses and explicitly referenced ranges (643 attachments). Source subtitles and translated chapter titles are retained. The source snapshot differs from the later web editions and the separately reviewed French PDF.

## Pinned sources

- Verse data: [WikiSubmission table export preserved in QC19](https://github.com/HadithCritic/QC19/blob/d3f99c5199d2e22807af6ca4a7632a6d5dbe9a37/next/data/sources/submission/ws_quran_text_rows.csv). Git blob: `e3dbc9d5e2f47d1675b4eed45eaf030509508216`. The accompanying source record gives SHA-256 `64ff35a7081fc9723c3e41e0310bf46d97aa221816c018a3b7ef0d0a053387ec`.
- Chapter titles, subtitles and footnotes: [WikiSubmission's original source tables](https://github.com/WikiSubmission/ws-backend/tree/06d906cf705a33602ea07c6b76ac3574e3cf74cf/assets/source_data). The SQL was parsed as data, never executed.
- [WikiSubmission rights and credits](https://wikisubmission.org/legal/rights) identifies its non-English Quran texts as translations from Rashad Khalifa's English and permits free, unchanged, credited sharing. Original authors retain their rights. This installation does not claim that a software AGPL license licenses the translations, or that it permits selling or silently rewriting them.

The `persian_new` column is a separate text and is not mixed with `persian`. The site's current credit names Hamid Saraydarpour, but this import has not independently tied that credit to the older column's exact text; the bot explicitly leaves the individual translator credit pending. It does not relabel this snapshot as Laleh's edition.

The initial import preserved source wording; subsequent operator-supplied replacements are recorded below. Import changes are structural: references become JSON keys, chapter titles and opening formulas become headings, and shared notes are attached by their printed reference markers. The extraction interface split a line-separator character within Persian 72:15; the pieces are retained as a line break without replacing words. The source's `±` note marker remains in the stored text and is displayed as an asterisk. Known linguistic defects were not silently corrected during the initial import.

## Persian corrections — 25 December 2026

The server operator supplied replacement Persian wording for **1:2–1:7**. Those six verse texts now match the supplied wording exactly, including punctuation and Unicode spacing. They are local operator-supplied replacements, not a revision published by WikiSubmission. The original source attribution is retained, and `fa.json` records this scope in `provenance.local_corrections`.

Verse 1:1, all other verse texts, headings and footnotes are unchanged. The full Persian edition remains **unreviewed**; applying these six supplied replacements does not certify the rest of the translation. No reader code or other language pack is changed by this correction.

## Behavior and validation

`/quran_languages`, autocomplete and the menu show the available editions. Unreviewed labels remain on every translated reading card and through navigation. Spanish's footer identifies machine translation. Selecting a language opens a private card; the shared study position is unaffected. Persian text uses a right-to-left marker. English, the Introduction, Arabic and transliteration retain their existing sources.

Structural checks cover exact verse alignment, nonempty texts, headings, note structure and explicit draft metadata. Offline tests cover draft rendering, labels, navigation, machine-translation disclosure, English default behavior and rejection of incomplete or contradictory packs. Structural checks and software tests do not certify translation accuracy.

Validation for this installation: all **28 offline tests passed**. An additional 18 actual-source passage checks (six per language, including the long 2:282 verse, 9:127 and the final verse) confirmed pagination, right-to-left Persian text, visible draft labels and Discord component/embed limits. No live Discord message was sent during these checks.

Italian is not included in this installation: the separately identified source could not be downloaded reliably in this environment. No substitute translator or invented Italian text is installed.

The Dockerfile already copies this directory. Redeploy the existing Railway service to load the new packs. If `READER_TRANSLATIONS_DIR` is set, that external directory replaces these bundled files; copy the packs there or remove the override to use the bundle. `/quran_languages` reports what the running process actually loaded.
