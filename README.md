# Submission Quran Reader

## Reading

- `q2:225` or `Q2:225` opens one verse.
- `q1:1-7` opens a range within one chapter.
- `/quran verse:1:1-7` reads the same range.
- `/introduction` opens Rashad Khalifa’s complete nine-page Introduction, with Previous/Next controls and a private PDF download. Use `/introduction page:5` to jump to a page. The pages retain the original edition’s text and layout; see [source details](INTRODUCTION_SOURCE.md).
- `/appendix number:2` opens Appendix 2 with page navigation and PDF download.
- `/appendix` opens the index of all 38 appendices.

The reader shows the English text, headings and notes from the bundled edition. Use the Arabic and transliteration buttons to add or hide those lines. Reading controls last an hour or until the reader restarts. Run the command again for a fresh card.

## Translation languages

The reader can display complete, reviewed translations based on Rashad Khalifa's English edition directly in Discord. English remains bundled. **This update does not include Italian, Persian, or other new translation texts: those languages are not available until their reviewed packs are installed.**

Source verification on 25 December 2026 checked all 6,234 English verse records against the supplied PDF, corrected two verse typos and restored a missing chapter-title transliteration. The English footnotes and headings were also checked; see the [English audit](translations/ENGLISH_AUDIT.md) for the comparison method and limits. Italian samples still contain wording problems. Masjid Paris's French 2021 PDF has a confirmed Khalifa basis and a complete verse-number sequence, but has not received a full linguistic review or been cleared for redistribution here. Its 2024 web text is a different edition with damaged labels and wording errors. WikiSubmission labels its Spanish text as unreviewed machine translation. See the [verification findings](translations/VERIFICATION.md) for all sources, including the earlier Persian review. **Italian, French, Spanish and Persian are not installed.**

- `/quran_languages` lists installed languages and languages awaiting reviewed text.
- Once an Italian or Persian pack is installed, use `/quran verse:1:1-7 language:it`, `/quran verse:1:1-7 language:fa`, `Q1:1-7 it`, or `Q1:1-7 fa`.
- A language menu appears when at least two editions are installed. It opens a private copy for the person who selects it. Navigation and Arabic/transliteration toggles keep that copy's language.
- Source translation text, headings, and notes are kept separate from English. Missing or invalid packs cannot silently show English or another translator under the requested language's name.
- Selecting a language does not save or change the shared study position. Existing host-only save controls remain in effect.

See [translation pack installation](translations/README.md) for the source review requirements and format. The priority order is English, Italian, Persian, Urdu, French, Spanish, Turkish, Indonesian, Hindi, Bengali, German, and Portuguese. Only installed and validated editions appear in autocomplete and the language menu.

For visitor voice-channel privacy, see [Discord voice permissions](DISCORD-VOICE-PRIVACY.md). These are server settings and are not changed by deploying the reader.

## Grand Quran Study

There is one shared place for the server. Opening a verse, changing languages and moving through the reader leave that place unchanged.

1. A host taps **Save Quran Study** under a verse. A single verse saves immediately. For a range, the form suggests the last verse reached on the current page. Adjust it if the group stopped earlier, then submit. The host gets a private confirmation.
2. Anyone can run `/study_resume` to display the group’s last saved verse in the current channel. For example, after saving `1:1-7`, the reader opens `1:7`. Tap **Continue at 2:1** to start the next chapter.
3. Save again when the next session ends. Repeated taps on the same verse keep the original saved range and timestamp.

Use `/study_latest` for the passage, last verse and time. Hosts can use `/study_update verse:1:1-7` to manually set or correct the saved place. Use `/study_access` to check your own access.

Server owners, administrators and configured hosts can save. Set `STUDY_HOST_IDS` for individual users and `STUDY_ROLE_IDS` for roles, using comma-separated Discord IDs. Existing reader history stays in `study.json`. The verification bot has separate records.

## Deployment

- Use the existing Quran Reader service and keep its `DISCORD_TOKEN` and `GUILD_ID`. Enable Message Content Intent for q/Q messages.
- Mount a persistent Railway volume at `/data` on this service or set `READER_DATA_DIR` to its mount path. Run one replica. Keep the existing volume attached across deployments.
- The bot needs View Channel, Send Messages, Embed Links and Attach Files in the reading chats. Startup syncs the server commands including `/study_resume` and `/introduction`. Redeploy/restart the service after updating the code and bundled PDF.
- Run `python -m unittest` for offline tests. The study tests use temporary storage. To verify a deployment without changing progress, open `Q1:1-7` and check for the button, then run `/study_resume`.

## Arabic and transliteration (December 2026)

The display settings stay with the current reading panel as you navigate. Changing a layer returns to page one.

The Docker build copies the complete source files from the repository root into `reading_sources` and validates their pinned SHA-256 checksums. Runtime reading works entirely from these bundled files, without scripture API calls. The complete Tanzil sources and copyright notices are retained. Arabic is the Tanzil Uthmani reading text, not the Code 19 counting edition. Transliteration is a non-commercial pronunciation aid. The bot removes source HTML emphasis for Discord display. The existing English reference index controls which verses appear (Chapter 9 ends at 127). Source opening Basmalahs remain unchanged.

See the [Tanzil license](https://tanzil.net/docs/Text_License) and [transliteration source](https://tanzil.net/trans/). To change source data, review both files and explicitly update the pinned checksums.

