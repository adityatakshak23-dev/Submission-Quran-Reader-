# Submission Quran Reader

## Reading

- Type `/q`, select the Quran Reader command, enter `1:1-7` in **verse**, and optionally choose **language**. `/quran` has the same options.
- `/q verse:1:1-7 language:fa` reads that range in Persian. French uses `fr`, Spanish `es`, and English `en`.
- You can also paste `Q1:1-7 fa` into the **verse** field of `/q` or `/quran`. If a separate non-English language option conflicts with the pasted code, the bot asks you to resolve it.
- Plain `q2:225`, `Q2:225` and `q1:1-7` are supported when Discord delivers message content and the bot can view and answer in that channel. If they are silent, use the slash command or mention the bot followed by `Q1:1-7 fa`.
- `/reader_status` privately checks the bot's channel permissions, Message Content access and running version. It does not change settings.
- `/introduction` opens Rashad Khalifa’s complete nine-page Introduction, with Previous/Next controls and a private PDF download. Use `/introduction page:5` to jump to a page. The pages retain the original edition’s text and layout; see [source details](INTRODUCTION_SOURCE.md).
- `/appendix number:2` opens Appendix 2 with page navigation and PDF download.
- `/appendix` opens the index of all 38 appendices.

The reader shows the English text, headings and notes from the bundled edition. Use the Arabic and transliteration buttons to add or hide those lines. Reading controls last an hour or until the reader restarts. Run the command again for a fresh card.

## Translation languages

The reader displays translations based on Rashad Khalifa's English edition directly in Discord. **English is the default. Persian, French and Spanish are now bundled as unreviewed editions, enabled at the server operator's request so correction work can follow.** Spanish is a machine translation. Their status appears in the language menu, autocomplete, reading-card author and footer. Italian is not yet installed.

Source verification on 25 December 2026 checked all 6,234 English verse records against the supplied PDF, corrected two verse typos and restored a missing chapter-title transliteration. See the [English audit](translations/ENGLISH_AUDIT.md) for its method and limits. The three newly installed editions come from a pinned WikiSubmission source export, with all 6,234 numbered verses, opening formulas, headings and available source footnotes. Their linguistic corrections are deferred; structural validation is not translation certification. See the [installation record](translations/INSTALLATION.md) for exact sources and attribution limits, and the [earlier review](translations/VERIFICATION.md) for candidate findings.

- `/quran_languages` lists installed languages, their review status and languages not installed.
- Use `/q verse:1:1-7 language:fa` (or `/quran`) for Persian; use `fr` for French and `es` for Spanish. `en` selects English. An omitted language keeps English. Plain `Q1:1-7 fa` is also supported subject to the message permissions above.
- A language menu appears when at least two editions are installed. It opens a private copy for the person who selects it. Navigation and Arabic/transliteration toggles keep that copy's language.
- Source translation text, headings, and notes are kept separate from English. Missing or invalid packs cannot silently show English or another translator under the requested language's name.
- Selecting a language does not save or change the shared study position. Existing host-only save controls remain in effect.

See [translation pack installation](translations/README.md) for the format and review-status rules. Only installed, structurally valid editions appear in autocomplete and the language menu; unreviewed ones are labelled. The installed files work offline and are updated through GitHub rather than changing automatically with an external website.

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
- For silent plain messages, run `/reader_status` in the affected channel. Check the **bot's** View Channel, Send Messages (Send Messages in Threads for a thread) and Embed Links permissions. A private channel can allow the bot role without allowing `@everyone`. If Message Content access is disabled, the app owner must enable it under **Developer Portal → Bot → Privileged Gateway Intents**; the code already requests it. No permission settings are changed by this update. See [Discord's intent documentation](https://docs.discord.com/developers/events/gateway#message-content-intent). Mentions are an officially supported exception to message-content filtering; the parser now accepts a leading mention of this bot.
- Mount a persistent Railway volume at `/data` on this service or set `READER_DATA_DIR` to its mount path. Run one replica. Keep the existing volume attached across deployments.
- The bot needs View Channel, Send Messages, Embed Links and Attach Files in the reading chats (Attach Files is for PDF and image responses). Startup syncs the server commands including `/q`, `/reader_status`, `/study_resume` and `/introduction`. Redeploy/restart the service after updating the code and bundled PDF.
- Run `python -m unittest` for offline tests. The study tests use temporary storage. To verify a deployment without changing progress, use `/q` with verse `1:1-7`, check the language picker, then run `/study_resume`.

## Arabic and transliteration (December 2026)

The display settings stay with the current reading panel as you navigate. Changing a layer returns to page one.

The Docker build copies the complete source files from the repository root into `reading_sources` and validates their pinned SHA-256 checksums. Runtime reading works entirely from these bundled files, without scripture API calls. The complete Tanzil sources and copyright notices are retained. Arabic is the Tanzil Uthmani reading text, not the Code 19 counting edition. Transliteration is a non-commercial pronunciation aid. The bot removes source HTML emphasis for Discord display. The existing English reference index controls which verses appear (Chapter 9 ends at 127). Source opening Basmalahs remain unchanged.

See the [Tanzil license](https://tanzil.net/docs/Text_License) and [transliteration source](https://tanzil.net/trans/). To change source data, review both files and explicitly update the pinned checksums.

