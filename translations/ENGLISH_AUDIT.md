# English source audit — 25 December 2026

The installed English text was checked against the user-supplied March 1992 **Quran: The Final Testament** PDF. These checks assess source wording, not the translation from Arabic. They did not establish that every subtitle was present and attached to the correct verse; see the 26 December follow-up below.

## Source and coverage

- Supplied source filename: `quran-final-testament.pdf`, 560 pages.
- Source SHA-256: `40792b2d9b2464747d4e3cf83f72165197b277a0b6691e6e058277e7eda78055`.
- Quran source pages: PDF pages 24–395, printed pages 1–372.
- All 6,234 verse keys in `quran_text.json` match `locations.json`; no missing, extra or empty verse records.
- All 415 distinct footnote texts were checked. There are 664 attached note instances because a note can apply to several verses.
- All 1,091 nonempty heading fields were checked for source wording.

## Corrections

| Location | Before | Source-backed correction | Source PDF page |
| --- | --- | --- | --- |
| 3:36, verse text | `protecttion` | `protection` | 56 |
| 5:48, verse text | `desiny` | `destiny` | 91 |
| 7:1, chapter heading | Omitted the transliterated chapter name | Restored `(Al-A‘arãf)` after the English title | 112 |

No other verse text, footnote or heading was changed in the 25 December audit.

## Method and exceptions

Verse text was extracted from the source PDF using this repository's `locations.json` and `source.verse_text`, with page offsets adjusted for the full book. Comparison used Unicode NFKC normalization, case folding and alphanumeric characters. This ignores differences in punctuation, spacing, line-break hyphenation, footnote markers and the requested `GOD` → `God` display capitalization.

Before correction, 6,222 verses matched automatically. Two differences were the typos listed above. The remaining ten cases were inspected in the rendered source pages and found to be extraction artifacts, not differences in the stored verse wording:

- 5:82, 10:2, 12:41 and 44:17: extraction picked up footnote material after the verse.
- 44:12: extraction picked up the following section heading.
- 21:46 and 50:1–4: PDF character mapping corrupted quotation marks, letters or verse-number detection.

After correction, 6,224 verses match automatically; the ten inspected exceptions account for the remainder. All 6,234 verse records are covered.

For notes, 414 of the 415 distinct texts match normalized source-page text directly. The remaining 1:1–7 note was checked visually: its table has been rendered as linear text in the bot, preserving the values, totals and explanatory paragraphs. No empty or marker-only footnotes were found. The two notes attached to 9:1 both contain source text and were retained.

For headings, 1,090 of 1,091 matched normalized text on the corresponding or adjacent source page before correction. The remaining 7:1 heading omitted the transliterated chapter name; restoring it resolves the difference.

This process does not assert byte-for-byte punctuation identity, certify the full PDF extraction algorithm for future editions, or cover a new translation into another language. The Introduction remains the separate nine-page extract documented in [INTRODUCTION_SOURCE.md](../INTRODUCTION_SOURCE.md).

## Software validation

All 25 existing offline tests passed after these corrections (`python -m unittest -v`). The suite checks the Introduction reader, translation pack validation and selection, navigation, reading layers and study progress. Translation fixtures are synthetic test data; passing those tests is not a linguistic review. This English audit preceded the later [installation of unreviewed Persian, French and Spanish packs](INSTALLATION.md).

## Subtitle correction — 26 December 2026

The supplied source PDF, page 318 (printed page 295), places **How God Communicates With Us** immediately above 42:51. The stored text mistakenly appended this subtitle to 42:50 and left the heading for 42:51 empty. The subtitle has now been moved to the correct heading field. The wording of 42:51 is unchanged.

Only those two fields in `quran_text.json` changed; all 6,234 verse records and their notes remain present. All 38 existing offline tests passed. Additional offline checks confirmed the subtitle appears once above 42:51 when opened directly, in a 42:50–51 passage, and through the **Continue at 42:51** button; it no longer appears in 42:50 alone.

The earlier audit reused the verse extraction logic and checked only nonempty heading fields for source wording. It therefore missed this verse/subtitle boundary error. Its automatic matches do not establish that all subtitles were extracted or positioned correctly. This follow-up corrects the reported placement; it is not a complete audit of subtitle placement throughout the book.
