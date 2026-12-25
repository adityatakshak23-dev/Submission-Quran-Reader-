# Translation verification — 25 December 2026

The requested scope is translations based on Rashad Khalifa's English **Quran: The Final Testament**, displayed directly inside Discord. This document records the source review before installation. **Following the operator's subsequent instruction to install first and correct later, Persian, French and Spanish are now installed as explicitly unreviewed WikiSubmission source snapshots.** See [INSTALLATION.md](INSTALLATION.md) for the current installed files, sources and limitations. The candidate results below are historical review findings, not the current installation list. The Introduction is taken from the supplied English PDF; it is separate from the language review.

## Findings

| Candidate | What was verified | Result for this release |
| --- | --- | --- |
| English — supplied March 1992 edition | All 6,234 verse records compared with the supplied PDF; all exceptions inspected. Footnotes and headings also checked. | Installed. Two verse typos corrected and one omitted chapter-title transliteration restored. See [English audit](ENGLISH_AUDIT.md) for counts, source fingerprint and limits. |
| Italian — Submission.ws | Its reader describes the edition as Khalifa-based and includes his footnotes. Samples include 1:1–7, 4:6 and 65:4. | Not approved. Chapter 1 contains clear wording and grammar problems. No named Italian translator or reviewed publication was established from the checked source pages. |
| French — Masjid Paris 2021 PDF | Its front matter explicitly identifies Khalifa's authorized English as the basis. All 6,234 numbered verse starts match the expected sequence across 114 chapters. Key readings were sampled. | Source and numbering confirmed; not installed. Full linguistic/footnote review and permission for redistribution in this bot remain pending. |
| French — Masjid Paris 2024 web edition | Separately checked the live text and reference labels. It differs from the 2021 PDF. | Not approved. Some verse labels are damaged or absent, and 74:46 contains a clear grammar error. Do not mix the editions. |
| Spanish — WikiSubmission | Its current rights page credits DeepL and says machine versions have not yet been reviewed by a translator. | Not approved as a verified translation; not installed. |
| Spanish — Submission.ws | Sampled chapters 1, 4, 33 and 65; 4:6 and 65:4 retain distinctive readings from Khalifa's English. | Not approved. No named Spanish translator was established, and the samples include grammatical problems. Do not assume it is the same text as WikiSubmission's DeepL edition. |
| Persian — Laleh / Masjid Tucson | The original front matter explicitly identifies translation from Khalifa's authorized English version and names Laleh. | Provenance confirmed; not installed. Complete verse/footnote alignment and digital redistribution permission remain unverified. |
| Persian — Hamid Saraydarpour / WikiSubmission | The work page and rights page credit a separate Persian translation from Khalifa's English. The live reader renders Persian chapter 1. | Provenance corroborated by the publisher's pages; not installed. The complete data download did not finish, so completeness, every reference and a reliable import were not validated. |

## Italian evidence

In [chapter 1](https://submission.ws/it/quran/1), verse 1:3 reads “Più Misericordioso, Più Misericordioso.” It collapses the two distinct attributes in the supplied English edition into the same adjective. Verse 1:5 duplicates the pronoun, and 1:6 switches to a plural addressee. These are sufficient to reject the candidate as a verified production edition without rewriting it ourselves.

[4:6](https://submission.ws/it/quran/4) retains the puberty reading and [65:4](https://submission.ws/it/quran/65) retains the pregnancy clause associated with Khalifa's English. Those samples support the claimed basis; they do not establish the accuracy of all verses. [Masjid Tucson's Italian section](https://www.masjidtucson.org/italian/) lists appendices 4–38 rather than a complete Italian Quran.

The chapter 1 problems were rechecked during this review; they are still present. No full Italian edition was approved, and no new wording was invented to repair isolated verses while leaving the rest unchecked.

## French evidence

The [publisher's Quran page](https://masjidparis.org/coran/) links both a [2021 French/Arabic PDF](https://masjidparis.org/wp-content/uploads/2021/06/Coran-Testament-Final-2021.pdf) and a [2024 online translation](https://masjidparis.org/traduction-francaise-autorisee-du-coran/). These are different texts and must remain distinct sources.

The 2021 PDF has 785 pages and SHA-256 `d2d53936aa808cf059e4422e38ba0b099b0055ae0b8b7a822365f88340845a35`. PDF pages 2–3 identify translation from Khalifa's authorized English and the Masjid Paris publication. Page 2 reserves reproduction rights; the separate Creative Commons notice on that page applies to the Arabic text, not the French translation. This review did not establish permission to redistribute the French text as a bot database.

Numbering check: all 6,234 numbered verse starts extracted from PDF pages 27–587 follow exactly the sequence in this repository's `locations.json`, covering 114 chapters. The running page header can name the next chapter before its first verse, so it must not be used by itself to assign references. The 112 unnumbered opening formulas are not extra numbered verses.

Sample checks include 4:6 (puberty; PDF page 97), 33:40 (last prophet; page 411), 65:4 (pregnancy clause; page 541), and 74:35 and 74:46 (page 559). These support the stated English basis and distinguish the PDF from the web edition. This is a source/numbering check and a sample review, not certification of every French sentence, heading or note.

The 2024 web edition has reference defects: for example, the text between 2:84 and 2:86 lacks the 2:85 label, and the passage between 10:23 and 10:25 lacks the 10:24 label. This does not mean the verse wording is absent. Some other labels use a period instead of a colon. Verse 74:46 contains the ungrammatical wording “Nous avons incrédules au Jour du Jugement.” The corresponding 2021 PDF wording is different and grammatically complete. No automated renumbering or mixing of the two sources has been shipped.

## Spanish evidence

[WikiSubmission's rights and credits](https://wikisubmission.org/legal/rights), updated 23 December 2026, explicitly identifies its Spanish translator as DeepL and explains that machine translations have not yet been reviewed by a translator. This establishes a Khalifa-English basis, but not a reviewed Spanish edition.

The separate [Submission.ws Spanish reader](https://submission.ws/es/quran) was sampled in chapters 1, 4, 33 and 65. In [65:2](https://submission.ws/es/quran/65), the masculine pronoun in “reconciliarte con ellos” refers back to the women discussed in the preceding verse; the surrounding passage also changes forms of address. Its 4:6 and 65:4 preserve the puberty and pregnancy readings, but isolated matches do not establish the accuracy of the complete text. The checked pages did not identify a named Spanish translator. This review makes no claim that Submission.ws uses WikiSubmission's DeepL text.

## Persian sources and limits

- [Masjid Tucson front matter](https://www.masjidtucson.org/farsi/Quran/FrontMatter.pdf), PDF page 2: translator, English basis and rights notice. The Persian notice permits noncommercial photocopying/printing and prohibits using altered wording to present another translation. The [online reader's information page](https://www.masjidtucson.org/farsi/QuranTest2/info.html) retains an all-rights-reserved notice. This review does not treat the print allowance as a confirmed permission to redistribute a digital database.
- [WikiSubmission's Persian work page](https://wikisubmission.org/library/work/quran-the-final-testament-persian) and [rights/credits](https://wikisubmission.org/legal/rights): credit Hamid Saraydarpour; distinguish the text's rights from the site's software license; describe whole, unchanged, credited, free sharing. The [live reader](https://wikisubmission.org/quran/1?t=persian) was checked, but a full local dataset was not obtained. The search tool's extracted PDF text was visibly disordered and was not used to generate a scripture pack.

No complete Italian, French, Spanish or Persian edition received an exhaustive linguistic review during this source review. The later installation includes Spanish explicitly labelled as an unreviewed machine translation. No reconstructed missing text, English fallback mislabeled as another language, or synthetic test text is shipped as scripture.

## Activation requirements

Supply a complete, usable edition with attribution and applicable redistribution permission; check reference alignment; then validate the pack using [README.md](README.md). The operator has authorized unreviewed editions, so a full linguistic review is no longer an activation prerequisite. Preserve source wording, titles and notes, label pending corrections and attribution honestly, and keep `approved` false until a review is actually completed. A `reviewed_by` field must not imply certification that did not occur.

The 25 offline tests cover the combined bot's Introduction, PDF controls, translation loader and selection, Persian direction marker, navigation, reading layers and study progress. Synthetic translation fixtures test software behavior only; passing tests does not certify a translation.
