# Translation packs

English is installed and [checked against the supplied edition](ENGLISH_AUDIT.md). Persian (`fa.json`), French (`fr.json`) and Spanish (`es.json`) are installed as **unreviewed** editions, following the server operator's instruction to install first and correct later. Spanish is labelled as machine translated. Italian remains unavailable because a complete usable source was not obtained for this installation.

All three new packs contain 6,234 numbered verses and preserve the source headings, opening formulas and available notes. They use a pinned WikiSubmission source export; see [INSTALLATION.md](INSTALLATION.md) for provenance, credit limits and validation. The historical [source review](VERIFICATION.md) remains available. No live translation generation or scripture API call occurs at runtime.

## Review status and activation

The loader supports existing schema 1 packs that are approved and have a named reviewer. Schema 2 separates activation from review:

- `enabled: true` makes a structurally valid pack available.
- `review_status: "unreviewed"`, `approved: false` and an empty `reviewed_by` make its pending review explicit. This is how the three installed packs are configured.
- `review_status: "reviewed"` requires `approved: true` and a nonempty `reviewed_by` recording the review actually performed.
- `machine_translated` records the source's machine-translation status independently of review.

Never mark a draft as reviewed merely to make it load. A JSON field records a decision; it does not certify accuracy or grant rights.

## Format and deployment

Keep UTF-8 `<language-code>.json` files in this directory. Alternatively, `READER_TRANSLATIONS_DIR=/data/translations` selects an external directory instead of this one. An explicitly configured external directory replaces the bundled directory; it does not merge automatically. Restart the reader after changing packs because the catalog is cached.

This incomplete example contains no scripture and will fail the completeness check:

```json
{
  "schema_version": 2,
  "language": "it",
  "basis": "rashad-khalifa-english",
  "enabled": true,
  "approved": false,
  "review_status": "unreviewed",
  "reviewed_by": "",
  "translator": "Actual translator, or explicitly state that attribution is pending",
  "publisher": "Source publisher",
  "machine_translated": false,
  "edition": "Named source edition and snapshot",
  "source_url": "https://example.org/source-edition",
  "reuse_permission": "Record the applicable published permission",
  "verses": {
    "1:1": {"text": "REPLACE WITH SOURCE TEXT", "heading": "", "notes": []}
  }
}
```

The verse keys must exactly match `locations.json`. Every entry needs nonempty `text`, a string `heading`, and a `notes` array whose entries contain nonempty `text`. Duplicate JSON keys, wrong references, missing text, unsupported bases and contradictory review states are rejected. The loader never fills gaps with English or another translator. Credit the actual translator where established; identify an unresolved credit honestly.

Validate a pack before publishing:

```bash
python -c "from pathlib import Path; from translations import read_pack; e = read_pack(Path('translations/fa.json'), 'fa'); print(e.menu_label, len(e.verses))"
python -m unittest -v
```

In Discord, use `/quran_languages`, `/quran verse:1:1-7 language:fa` or `Q1:1-7 fa`. French uses `fr`, Spanish `es`, and English `en`. The language menu opens a private copy without changing the shared study position. Review labels stay visible during navigation and Arabic/transliteration toggles. Persian verses carry a right-to-left marker.

## Later corrections

Keep the source snapshot and its provenance identifiable. Record any correction with its reference, before/after wording, reviewer and rationale, and check applicable permission before publishing an altered edition under a source translator's name. Do not mix the separate `persian` and `persian_new` source columns, the French 2021 PDF, or the French 2024 web text into one silently changing edition.
