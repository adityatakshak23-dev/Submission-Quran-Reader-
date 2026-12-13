# Submission Quran Reader

## Reading

- `q2:225` or `Q2:225` opens one verse.
- `q1:1-7` opens a range within one chapter.
- `/quran verse:1:1-7` reads the same range.
- `/appendix number:2` opens Appendix 2 with page navigation and PDF download.
- `/appendix` opens the index of all 38 appendices.

The reader shows the English text, headings and notes from the bundled edition. Use the Arabic and transliteration buttons to add or hide those lines. Reading controls last an hour or until the reader restarts. Run the command again for a fresh card.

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
- The bot needs View Channel, Send Messages, Embed Links and Attach Files in the reading chats. Startup syncs the server commands including `/study_resume`.
- Run `python -m unittest` for offline tests. The study tests use temporary storage. To verify a deployment without changing progress, open `Q1:1-7` and check for the button, then run `/study_resume`.

## Arabic and transliteration (December 2026)

The display settings stay with the current reading panel as you navigate. Changing a layer returns to page one.

The Docker build copies the complete source files from the repository root into `reading_sources` and validates their pinned SHA-256 checksums. Runtime reading works entirely from these bundled files, without scripture API calls. The complete Tanzil sources and copyright notices are retained. Arabic is the Tanzil Uthmani reading text, not the Code 19 counting edition. Transliteration is a non-commercial pronunciation aid. The bot removes source HTML emphasis for Discord display. The existing English reference index controls which verses appear (Chapter 9 ends at 127). Source opening Basmalahs remain unchanged.

See the [Tanzil license](https://tanzil.net/docs/Text_License) and [transliteration source](https://tanzil.net/trans/). To change source data, review both files and explicitly update the pinned checksums.
