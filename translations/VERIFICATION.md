# Translation verification — 25 December 2026

The requested scope is translations based on Rashad Khalifa's English **Quran: The Final Testament**, displayed directly inside Discord. The bundled English edition remains the only installed translation. The Introduction is taken from the supplied English PDF; it is separate from the language review.

## Findings

| Candidate | What was verified | Result for this release |
| --- | --- | --- |
| Italian — Submission.ws | Its reader describes the edition as Khalifa-based and includes his footnotes. Samples include 1:1–7, 4:6 and 65:4. | Not approved. Chapter 1 contains clear wording and grammar problems. No named Italian translator or reviewed publication was established from the checked source pages. |
| Persian — Laleh / Masjid Tucson | The original front matter explicitly identifies translation from Khalifa's authorized English version and names Laleh. | Provenance confirmed; not installed. Complete verse/footnote alignment and digital redistribution permission remain unverified. |
| Persian — Hamid Saraydarpour / WikiSubmission | The work page and rights page credit a separate Persian translation from Khalifa's English. The live reader renders Persian chapter 1. | Provenance corroborated by the publisher's pages; not installed. The complete data download did not finish, so completeness, every reference and a reliable import were not validated. |

## Italian evidence

In [chapter 1](https://submission.ws/it/quran/1), verse 1:3 reads “Più Misericordioso, Più Misericordioso.” It collapses the two distinct attributes in the supplied English edition into the same adjective. Verse 1:5 duplicates the pronoun, and 1:6 switches to a plural addressee. These are sufficient to reject the candidate as a verified production edition without rewriting it ourselves.

[4:6](https://submission.ws/it/quran/4) retains the puberty reading and [65:4](https://submission.ws/it/quran/65) retains the pregnancy clause associated with Khalifa's English. Those samples support the claimed basis; they do not establish the accuracy of all verses. [Masjid Tucson's Italian section](https://www.masjidtucson.org/italian/) lists appendices 4–38 rather than a complete Italian Quran.

## Persian sources and limits

- [Masjid Tucson front matter](https://www.masjidtucson.org/farsi/Quran/FrontMatter.pdf), PDF page 2: translator, English basis and rights notice. The Persian notice permits noncommercial photocopying/printing and prohibits using altered wording to present another translation. The [online reader's information page](https://www.masjidtucson.org/farsi/QuranTest2/info.html) retains an all-rights-reserved notice. This review does not treat the print allowance as a confirmed permission to redistribute a digital database.
- [WikiSubmission's Persian work page](https://wikisubmission.org/library/work/quran-the-final-testament-persian) and [rights/credits](https://wikisubmission.org/legal/rights): credit Hamid Saraydarpour; distinguish the text's rights from the site's software license; describe whole, unchanged, credited, free sharing. The [live reader](https://wikisubmission.org/quran/1?t=persian) was checked, but a full local dataset was not obtained. The search tool's extracted PDF text was visibly disordered and was not used to generate a scripture pack.

No complete Italian or Persian edition received an exhaustive linguistic review. No machine translation, reconstructed missing text, English fallback mislabeled as another language, or synthetic test text has been shipped as scripture.

## Activation requirements

Supply a complete, usable edition with attribution and applicable redistribution permission; check its text and reference alignment against the source; then validate the pack using the procedure in [README.md](README.md). Preserve source wording, titles and notes and identify the actual translator. A `reviewed_by` field must state the review performed rather than imply certification that did not occur.

The 25 offline tests cover the combined bot's Introduction, PDF controls, translation loader and selection, Persian direction marker, navigation, reading layers and study progress. Synthetic translation fixtures test software behavior only; passing tests does not certify a translation.
