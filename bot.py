import asyncio
import logging
import os
import re
from reading_layers import reading_layers, load_layer
import discord
from discord import app_commands
from source import (InputError, refs, indices, parse_reference, reference_label,
                    render_passage, render_appendix, appendix_path, text_corpus)
from introduction import INTRODUCTION_PATH, INTRODUCTION_PAGES, render_introduction
import study
import translations

# Reader display is kept here so older source.py files remain compatible.
# English chapter names from the bundled edition.
CHAPTER_NAMES = {1: 'The Key', 2: 'The Heifer', 3: 'The Amramites', 4: 'Women', 5: 'The Feast', 6: 'Livestock', 7: 'The Purgatory', 8: 'The Spoils of War', 9: 'Ultimatum', 10: 'Jonah', 11: 'Hûd', 12: 'Joseph', 13: 'Thunder', 14: 'Abraham', 15: 'Al-Hijr Valley', 16: 'The Bee', 17: 'The Children of Israel', 18: 'The Cave', 19: 'Mary', 20: 'T. H.', 21: 'The Prophets', 22: 'Pilgrimage', 23: 'The Believers', 24: 'Light', 25: 'The Statute Book', 26: 'The Poets', 27: 'The Ant', 28: 'History', 29: 'The Spider', 30: 'Romans', 31: 'Luqmãn', 32: 'Prostration', 33: 'The Parties', 34: 'Sheba', 35: 'Initiator', 36: 'Y. S.', 37: 'The Arrangers', 38: 'S', 39: 'The Throngs', 40: 'Forgiver', 41: 'Detailed', 42: 'Consultation', 43: 'Ornaments', 44: 'Smoke', 45: 'Kneeling', 46: 'The Dunes', 47: 'Muhammad', 48: 'Victory', 49: 'The Walls', 50: 'Q', 51: 'Drivers of the Winds', 52: 'Mt. Sinai', 53: 'The Stars', 54: 'The Moon', 55: 'Most Gracious', 56: 'The Inevitable', 57: 'Iron', 58: 'The Debate', 59: 'Exodus', 60: 'The Test', 61: 'The Column', 62: 'Friday', 63: 'The Hypocrites', 64: 'Mutual Blaming', 65: 'Divorce', 66: 'Prohibition', 67: 'Kingship', 68: 'The Pen', 69: 'Incontestable', 70: 'The Heights', 71: 'Noah', 72: 'Jinns', 73: 'Cloaked', 74: 'The Hidden Secret', 75: 'Resurrection', 76: 'The Human', 77: 'Dispatched', 78: 'The Event', 79: 'The Snatchers', 80: 'He Frowned', 81: 'The Rolling', 82: 'The Shattering', 83: 'The Cheaters', 84: 'The Rupture', 85: 'The Galaxies', 86: 'The Bright Star', 87: 'The Most High', 88: 'Overwhelming', 89: 'Dawn', 90: 'The Town', 91: 'The Sun', 92: 'The Night', 93: 'The Forenoon', 94: 'Cooling the Temper', 95: 'The Fig', 96: 'The Embryo', 97: 'Destiny', 98: 'Proof', 99: 'The Quake', 100: 'The Gallopers', 101: 'The Shocker', 102: 'Hoarding', 103: 'The Afternoon', 104: 'The Backbiter', 105: 'The Elephant', 106: 'Quraish', 107: 'Charity', 108: 'Bounty', 109: 'The Disbelievers', 110: 'Triumph', 111: 'Thorns', 112: 'Absoluteness', 113: 'Daybreak', 114: 'People'}

def chapter_title(first, last):
    chapters = list(dict.fromkeys(r.split(':')[0] for r in refs[indices[first]:indices[last]+1]))
    return ' • '.join(f'Sura {ch}, {CHAPTER_NAMES[int(ch)]}' for ch in chapters)

def passage_text_pages(first, last, arabic=False, transliteration=False, language='en'):
    """Return each page with the last verse reached by the end of that page."""
    edition = translations.edition(language)
    corpus = edition.verses
    sections = []
    notes = []
    seen = set()
    for ref in refs[indices[first]:indices[last] + 1]:
        entry = corpus[ref]
        heading = entry['heading']
        if ref.endswith(':1') and edition.code == 'en':
            # Chapter names appear in the card title, not again in its subtitle.
            marker = re.search(r'In the [Nn]ame|No Basmalah|\[Last Sura Revealed\]', heading)
            heading = heading[marker.start():] if marker else ''
            if heading:
                sections.append((heading, 'plain', None))
        elif heading:
            sections.append((heading, 'subtitle', None))
        verse_text = entry['text']
        if edition.code != 'en':
            verse_text = discord.utils.escape_markdown(verse_text.replace('±', '*'))
        if edition.rtl:
            sections.append((f'**[{ref}]**\n\u200f' + verse_text, 'plain', ref))
        else:
            sections.append((f'**[{ref}]** ' + verse_text, 'plain', ref))
        for label, value in reading_layers(ref, arabic, transliteration):
            sections.append((f'**{label} [{ref}]**\n' + value, 'plain', None))
        for note in entry['notes']:
            if note['text'] not in seen:
                seen.add(note['text']); notes.append(note['text'])
    sections.extend((n, 'note', None) for n in notes)
    pages = []; current = ''
    reached = None
    for text, style, verse in sections:
        if style == 'note':
            text = text.replace('±', '*').replace('*', r'\*').replace('_', r'\_')
        elif style == 'subtitle':
            text = text.replace('±', '*').replace('`', "'")
        chunks = []
        while len(text) > 3796:
            cut = text.rfind(' ', 0, 3796)
            if cut <= 0: cut = 3796
            chunks.append(text[:cut]); text = text[cut:].lstrip()
        chunks.append(text)
        for chunk in chunks:
            if style == 'note': chunk = '*' + chunk + '*'
            elif style == 'subtitle': chunk = '`' + chunk + '`'
            if current and len(current) + len(chunk) + 2 > 3800:
                pages.append((current, reached)); current = ''
            current += ('\n\n' if current else '') + chunk
            # Headings and notes can mention other references. Only advance on verse text.
            if verse is not None:
                reached = verse
    if current: pages.append((current, reached))
    return pages

GUILD = discord.Object(id=int(os.getenv('GUILD_ID', '911268076933230662')))
NO_MENTIONS = discord.AllowedMentions.none()
render_lock = asyncio.Lock()

class Reader(discord.Client):
    async def setup_hook(self):
        await asyncio.to_thread(load_layer, 'arabic')
        await asyncio.to_thread(load_layer, 'translit')
        await asyncio.to_thread(translations.catalog)
        await tree.sync(guild=GUILD)
        print('Quran Reader: /q, /quran, /reader_status and /study_resume ready. Server:', GUILD.id, flush=True)

client = Reader(intents=discord.Intents(guilds=True,guild_messages=True,message_content=True),allowed_mentions=NO_MENTIONS)
tree = app_commands.CommandTree(client)

async def render(kind, first, last, page):
    # PyMuPDF operations are serialised; never run concurrent rendering threads.
    async with render_lock:
        if kind == 'quran':
            return await asyncio.to_thread(render_passage, first, last, page)
        if kind == 'introduction':
            return await asyncio.to_thread(render_introduction, page)
        return await asyncio.to_thread(render_appendix, first, page)

async def panel(kind,first,last,owner,page=0,arabic=False,transliteration=False,language='en'):
    if kind == 'quran':
        edition = translations.edition(language)
        language = edition.code
        async with render_lock:
            pages = await asyncio.to_thread(passage_text_pages, first, last, arabic, transliteration, language)
        total = len(pages)
        image = None
    else:
        image,total=await render(kind,first,last,page)
    if page == -1: page = total - 1
    if kind == 'quran':
        title = chapter_title(first, last)
    elif kind == 'introduction':
        title = 'Introduction'
    else:
        title = f'Appendix {first}' if first is not None else 'Appendix index'
    embed=discord.Embed(title=title,description='Quran: The Final Testament · English')
    if kind == 'introduction':
        embed.description = 'Quran: The Final Testament · Rashad Khalifa · English'
    if kind == 'quran':
        embed.description, reached = pages[page]
    else:
        embed.set_image(url='attachment://reading.png')
    if kind == 'quran':
        footer = 'English: Rashad Khalifa • Arabic/transliteration: Tanzil.net • Transliteration is a reading aid'
        if language != 'en':
            embed.set_author(name=edition.menu_label)
            embed.url = edition.source_url
            footer = (f'{edition.label}: {edition.translator} • Based on Rashad Khalifa’s English edition'
                      ' • Arabic/transliteration: Tanzil.net')
            if edition.unreviewed:
                footer = edition.status_note + ' • ' + footer
        if total > 1: footer += f' • Page {page+1} of {total}'
        embed.set_footer(text=footer)
    else:
        embed.set_footer(text=f'Page {page+1} of {total}')
    file=discord.File(image,filename='reading.png') if image is not None else None
    view=discord.ui.View(timeout=3600)
    # Move within a long passage first, then continue with an equally sized range.
    for delta in (-1, 1):
        next_first, next_last, next_page = first, last, page + delta
        valid = 0 <= next_page < total
        label = 'Previous page' if delta < 0 else 'Next page'
        if kind == 'quran' and not valid:
            width = indices[last] - indices[first] + 1
            start = indices[first] - width if delta < 0 else indices[last] + 1
            end = indices[first] - 1 if delta < 0 else start + width - 1
            valid = end >= 0 and start < len(refs)
            if valid:
                next_first, next_last = refs[max(0, start)], refs[min(len(refs)-1, end)]
            next_page = -1 if delta < 0 else 0
            label = 'Previous verses' if delta < 0 else 'Next verses'
            if width == 1:
                label = 'Previous verse' if delta < 0 else 'Next verse'
                if valid and delta > 0:
                    label = f'Continue at {next_first}'
        button = discord.ui.Button(label=label, disabled=not valid, row=0)
        if kind == 'quran' and delta > 0 and valid:
            button.style = discord.ButtonStyle.primary
        async def move(it, nf=next_first, nl=next_last, np=next_page):
            if kind in ('appendix', 'introduction') and it.user.id != owner:
                return await it.response.send_message(f'Start your own {kind} with /{kind}.', ephemeral=True)
            await it.response.defer()
            try:
                e,f,w = await panel(kind,nf,nl,owner,np,arabic,transliteration,language)
                await it.edit_original_response(embed=e,attachments=[f] if f is not None else [],view=w)
                view.stop()
            except Exception:
                logging.exception('Reader navigation failed')
                await it.followup.send('Could not load that page. Please run the command again.',ephemeral=True)
        button.callback=move; view.add_item(button)
    if kind == 'quran':
        for layer, enabled in [('Arabic', arabic), ('Transliteration', transliteration)]:
            toggle = discord.ui.Button(label=('Hide ' if enabled else 'Show ') + layer, row=1)
            async def change_layer(it, selected=layer):
                await it.response.defer()
                try:
                    e, f, w = await panel(kind, first, last, owner, 0,
                        not arabic if selected == 'Arabic' else arabic,
                        not transliteration if selected == 'Transliteration' else transliteration,
                        language)
                    await it.edit_original_response(embed=e, attachments=[], view=w)
                    view.stop()
                except Exception:
                    logging.exception('Reading layer toggle failed')
                    await it.followup.send('Could not change the reading display. Please try again.', ephemeral=True)
            toggle.callback = change_layer
            view.add_item(toggle)
        save = discord.ui.Button(label='Save Quran Study', style=discord.ButtonStyle.success,
                                 row=2, disabled=reached is None)

        async def save_passage(it):
            if first == last:
                return await save_study(it, first, last)
            # Opening the form needs an immediate reply. Recheck access on submit.
            if not await study_access(it, refresh=False):
                return await it.response.send_message(STUDY_DENIED, ephemeral=True)
            await it.response.send_modal(StudyStop(first, last, reached))

        save.callback = save_passage
        view.add_item(save)
        view.add_item(discord.ui.Button(label='Reading sources', row=2, url='https://unitedsubmittersinternational.org/chapter-1'))
        if len(translations.catalog()) > 1:
            languages = discord.ui.Select(
                placeholder='Read in your language (only you can see it)', row=3,
                options=[discord.SelectOption(label=item.menu_label, value=item.code,
                                              description=item.status_note,
                                              default=item.code == language)
                         for item in translations.catalog().values()],
            )

            async def change_language(it):
                # Each member gets a private copy; the shared study card stays put.
                await it.response.defer(ephemeral=True, thinking=True)
                try:
                    e, f, w = await panel('quran', first, last, it.user.id, 0,
                                          arabic, transliteration, languages.values[0])
                    await it.followup.send(embed=e, view=w, ephemeral=True)
                except Exception:
                    logging.exception('Translation selection failed')
                    await it.followup.send('Could not open that translation. Please try /quran again.',
                                           ephemeral=True)

            languages.callback = change_language
            view.add_item(languages)
    if kind in ('appendix', 'introduction'):
        download=discord.ui.Button(label='Download PDF')
        async def send_pdf(it):
            await it.response.defer(ephemeral=True)
            path = INTRODUCTION_PATH if kind == 'introduction' else appendix_path(first)
            filename = 'Quran-Introduction.pdf' if kind == 'introduction' else f'Appendix-{first or "index"}.pdf'
            await it.followup.send(file=discord.File(path,filename=filename),ephemeral=True)
        download.callback=send_pdf; view.add_item(download)
    return embed,file,view

def reading_request(value, language='en'):
    """Accept a language option or a pasted request such as Q1:1-7 fa."""
    request = value.strip()
    language = translations.edition(language).code
    suffix = re.fullmatch(r'(.+?)\s+([A-Za-z]{2})', request)
    if suffix:
        request, suffix_language = suffix.groups()
        suffix_language = translations.edition(suffix_language).code
        if language != 'en' and language != suffix_language:
            raise InputError('The verse field and language option select different languages. '
                             'Remove the language code from the verse field and choose a language.')
        language = suffix_language
    first, last = parse_reference(request)
    return first, last, language


@client.event
async def on_message(m):
    if m.author.bot or m.webhook_id or not m.guild or m.guild.id!=GUILD.id:
        return
    request = m.content.strip()
    if client.user:
        request = re.sub(rf'^<@!?{client.user.id}>\s*', '', request)
    if not re.match(r'^[qQ]\s*[0-9]', request):
        return
    try:
        first, last, language = reading_request(request)
        e,f,w=await panel('quran',first,last,m.author.id,language=language)
        await m.channel.send(embed=e,view=w,**({"file": f} if f is not None else {}))
    except InputError as exc:
        await m.channel.send(str(exc))
    except discord.Forbidden:
        logging.warning('Reader lacks permission to answer a Q message in channel %s', m.channel.id)
    except Exception:
        logging.exception('Reader request failed')
        try: await m.channel.send('Could not display the passage. Try /q or use /reader_status to check this channel.')
        except discord.HTTPException: pass

@tree.command(name='quran',description='Read verses with Arabic and transliteration; draft languages are labelled.',guild=GUILD)
@app_commands.describe(verse='Chapter:verse or chapter:first-last, for example 1:1-7',
                       language='Translation language; English by default')
async def quran(it:discord.Interaction,verse:str,language:str='en'):
    if it.guild_id!=GUILD.id:
        return await it.response.send_message('Use this in Submission.',ephemeral=True)
    try:
        first, last, language = reading_request(verse, language)
    except InputError as exc:return await it.response.send_message(str(exc),ephemeral=True)
    await it.response.defer()
    e,f,w=await panel('quran',first,last,it.user.id,language=language)
    await it.edit_original_response(embed=e,attachments=[f] if f is not None else [],view=w)


@tree.command(name='q', description='Quick Quran reader: choose a verse and language.', guild=GUILD)
@app_commands.describe(verse='For example 1:1-7; you can also paste Q1:1-7 fa',
                       language='Translation language; English by default')
async def q(it: discord.Interaction, verse: str, language: str = 'en'):
    await quran.callback(it, verse, language)


@q.autocomplete('language')
@quran.autocomplete('language')
async def quran_language_choices(it: discord.Interaction, current: str):
    if it.guild_id != GUILD.id:
        return []
    query = current.strip().casefold()
    return [app_commands.Choice(name=item.menu_label, value=item.code)
            for item in translations.catalog().values()
            if query in (item.code + ' ' + item.label).casefold()
            or translations.ALIASES.get(query) == item.code][:25]


@tree.command(name='reader_status', description='Check why plain Q messages may not work in this channel.', guild=GUILD)
async def reader_status(it: discord.Interaction):
    if it.guild_id != GUILD.id:
        return await it.response.send_message('Use this in Submission.', ephemeral=True)
    await it.response.defer(ephemeral=True)
    embed = discord.Embed(title='Quran Reader status', description=(
        'Use `/q` or `/quran` to read with slash commands. '
        'Plain `Q` messages also need access to messages in this channel.'))
    member = it.guild.me if it.guild else None
    permissions = it.channel.permissions_for(member) if member and it.channel else None
    if permissions is None:
        checks = 'Could not determine the bot’s channel permissions.'
    else:
        send_permission = ('send_messages_in_threads' if isinstance(it.channel, discord.Thread)
                           else 'send_messages')
        checks = '\n'.join(f'{label}: {"Allowed" if getattr(permissions, flag) else "Blocked"}'
                           for label, flag in [('View Channel', 'view_channel'),
                                               ('Send Messages', send_permission),
                                               ('Embed Links', 'embed_links')])
    embed.add_field(name='Bot permissions in this channel', value=checks, inline=False)
    access = 'Could not check the app’s Message Content access.'
    try:
        app = await asyncio.wait_for(client.application_info(), timeout=5)
        enabled = app.flags.gateway_message_content or app.flags.gateway_message_content_limited
        access = ('Message Content access: Enabled' if enabled else
                  'Message Content access: Not enabled. The app owner needs to check '
                  'Bot → Privileged Gateway Intents in the Discord Developer Portal.')
    except (discord.HTTPException, asyncio.TimeoutError):
        pass
    embed.add_field(name='Message access', value=access + '\nRequested by the running bot: '
                    + ('Yes' if client.intents.message_content else 'No'), inline=False)
    embed.add_field(name='If plain Q is silent', value=(
        'Try `/q` with verse `1:1-7` and choose a language. '
        'You can also mention this bot, then type `Q1:1-7 fa`. '
        'An admin can review any blocked bot permissions above without making the channel public.'),
        inline=False)
    revision = os.getenv('RAILWAY_GIT_COMMIT_SHA', '').strip()[:12] or 'q-shortcut-1'
    embed.set_footer(text=f'Reader version: {revision} · No server settings changed')
    await it.followup.send(embed=embed, ephemeral=True)


@tree.command(name='quran_languages', description='See which Quran translations are ready to read.', guild=GUILD)
async def quran_languages(it: discord.Interaction):
    if it.guild_id != GUILD.id:
        return await it.response.send_message('Use this in Submission.', ephemeral=True)
    available = translations.catalog()
    ready = '\n'.join(f'• **{item.menu_label}** (`{item.code}`) — {item.translator}'
                      for item in available.values())
    pending = ', '.join(label for code, (label, _) in translations.LANGUAGES.items()
                        if code not in available)
    embed = discord.Embed(title='Quran languages', description=ready)
    embed.add_field(name='Read in Discord', value='Use `/q` or `/quran`, enter a verse and choose a language. '
                    'If plain `Q1:1-7 en` is silent, use `/reader_status`.',
                    inline=False)
    if pending:
        embed.add_field(name='Not installed', value=pending, inline=False)
    if any(item.unreviewed for item in available.values()):
        embed.add_field(name='Unreviewed editions', value='These source translations are available now, '
                        'with corrections pending. Machine translations are identified in the reading card. '
                        'English remains the default.', inline=False)
    embed.set_footer(text='Non-English editions are based on Rashad Khalifa’s English translation.')
    await it.response.send_message(embed=embed, ephemeral=True)

INITIAL_GROUPS = (
    ('الم', 'Alef Lam Meem', (2, 3, 29, 30, 31, 32)),
    ('المص', 'Alef Lam Meem Saad', (7,)),
    ('الر', 'Alef Lam Ra', (10, 11, 12, 14, 15)),
    ('المر', 'Alef Lam Meem Ra', (13,)),
    ('كهيعص', 'Kaf Ha Ya Ayn Saad', (19,)),
    ('طه', 'Ta Ha', (20,)),
    ('طسم', 'Ta Seen Meem', (26, 28)),
    ('طس', 'Ta Seen', (27,)),
    ('يس', 'Ya Seen', (36,)),
    ('ص', 'Saad', (38,)),
    ('حم', 'Hha Meem', (40, 41, 43, 44, 45, 46)),
    ('حم / عسق', 'Hha Meem / Ayn Seen Qaf', (42,)),
    ('ق', 'Qaf', (50,)),
    ('ن', 'Noon', (68,)),
)
INITIAL_COUNTS = (
    ('Alef Lam Meem', '2–3, 29–32', 19_874),
    ('Alef Lam Meem Saad', '7', 5_320),
    ('Alef Lam Ra', '10–12, 14–15', 9_462),
    ('Alef Lam Meem Ra', '13', 1_482),
    ('Kaf Ha Ya Ayn Saad', '19', 798),
    ('Ya Seen', '36', 285),
    ('Saad', '7, 19, 38', 152),
    ('Hha Meem', '40–46', 2_147),
    ('Ayn Seen Qaf', '42', 209),
    ('Qaf', '42 and 50', 114),
    ('Noon', '68', 133),
    ('Overlapping Ha, Ta Ha, Ta Seen and Ta Seen Meem', '19–20, 26–28', 1_767),
)
INITIALS_APPENDIX_URL = 'https://submission.org/App1.html'


@tree.command(name='initials-about', description='Learn what the Quranic initials are.', guild=GUILD)
async def initials_about(it: discord.Interaction):
    embed = discord.Embed(
        title='About the Quranic initials',
        url=INITIALS_APPENDIX_URL,
        description=(
            'Twenty-nine suras open with combinations drawn from fourteen Arabic letters. '
            'Chapter 42 has two sets, in verses 1 and 2.\n\n'
            'In Appendix 1 of Quran: The Final Testament, Rashad Khalifa presents the '
            'frequency of these letters as part of the mathematical structure he calls Code 19.'
        ),
    )
    embed.add_field(
        name='Read the passages',
        value=(
            'Type `Q10:1`, `Q12:1`, `Q13:1` or `Q15:1` to read openings that refer to proofs of the scripture. '
            'For God’s challenge to produce a sura like it, see `Q2:23`, `Q10:38` and `Q11:13`.'
        ),
        inline=False,
    )
    embed.add_field(
        name='Explore further',
        value='Use `/initials-list` for the chapter index or `/initials-counts` for the published totals.',
        inline=False,
    )
    await it.response.send_message(embed=embed)


@tree.command(name='initials-list', description='List the 29 chapters with Quranic initials.', guild=GUILD)
async def initials_list(it: discord.Interaction):
    chapter_rows = sorted(
        (chapter, letters, name)
        for letters, name, chapters in INITIAL_GROUPS
        for chapter in chapters
    )
    lines = [
        f'**{chapter}. {CHAPTER_NAMES[chapter]}** · {letters} · {name}'
        for chapter, letters, name in chapter_rows
    ]
    embed = discord.Embed(
        title='Chapters with Quranic initials',
        url=INITIALS_APPENDIX_URL,
        description='\n'.join(lines),
    )
    embed.set_footer(text='Type Q42:1-2 to read both sets of initials in chapter 42.')
    await it.response.send_message(embed=embed)


@tree.command(name='initials-counts', description='Show the initial counts published in Appendix 1.', guild=GUILD)
async def initials_counts(it: discord.Interaction):
    lines = [
        f'**{name}** (suras {chapters}) · **{total:,} = 19 × {total // 19:,}**'
        for name, chapters, total in INITIAL_COUNTS
    ]
    embed = discord.Embed(
        title='Quranic initial counts',
        url=INITIALS_APPENDIX_URL,
        description=(
            'Totals published by Rashad Khalifa in Appendix 1. Some groups overlap. '
            'The bot displays these reference figures as published.\n\n' + '\n'.join(lines)
        ),
    )
    embed.add_field(
        name='Sources',
        value=(
            f'[Appendix 1]({INITIALS_APPENDIX_URL}) · '
            '[Later recount notes](https://submission.org/miracle.html) · '
            '[Quran Inspector](https://submission.org/Q-Inspector.html)'
        ),
        inline=False,
    )
    await it.response.send_message(embed=embed)


@tree.command(name='introduction', description='Read Rashad Khalifa’s Introduction to Quran: The Final Testament.', guild=GUILD)
@app_commands.describe(page='Choose 1–9, or leave blank to start at the beginning')
async def introduction(it: discord.Interaction, page: app_commands.Range[int, 1, INTRODUCTION_PAGES] = 1):
    if it.guild_id != GUILD.id:
        return await it.response.send_message('Use this in Submission.', ephemeral=True)
    await it.response.defer()
    try:
        e, f, w = await panel('introduction', None, None, it.user.id, page - 1)
        await it.edit_original_response(embed=e, attachments=[f], view=w)
    except Exception:
        logging.exception('Introduction request failed')
        await it.edit_original_response(content='Could not display the Introduction. Please try /introduction again.')


@tree.command(name='appendix',description='Read an appendix or see the index of all 38.',guild=GUILD)
@app_commands.describe(number='Choose 1–38, or leave blank for the index')
async def appendix(it:discord.Interaction,number:app_commands.Range[int,1,38]=None):
    if it.guild_id!=GUILD.id:
        return await it.response.send_message('Use this in Submission.',ephemeral=True)
    await it.response.defer()
    e,f,w=await panel('appendix',number,None,it.user.id)
    await it.edit_original_response(embed=e,attachments=[f] if f is not None else [],view=w)

@tree.command(name='quran_search', description='Find Quran verses by words, phrases, or meaning.', guild=GUILD)
@app_commands.describe(query='For example: comfort during hardship, or doubts and hypocrisy')
async def quran_search(it: discord.Interaction, query: str):
    if it.guild_id != GUILD.id:
        return await it.response.send_message('Use this in Submission.', ephemeral=True)
    if not 2 <= len(query.strip()) <= 300:
        return await it.response.send_message('Enter between 2 and 300 characters.', ephemeral=True)
    await it.response.defer()
    try:
        from search import search_verses
        matches = await asyncio.to_thread(search_verses, query)
    except Exception:
        logging.exception('Semantic search failed')
        return await it.edit_original_response(content='Search is unavailable. Check the Railway search-index build logs; verse reading still works.')
    embed = discord.Embed(title='Quran search', description='Possible matches. Select a verse to read its full text and notes.')
    view = discord.ui.View(timeout=3600)
    for ref, entry in matches:
        preview = entry['text']
        if len(preview) > 650: preview = preview[:647] + '…'
        embed.add_field(name=f'[{ref}]', value=preview, inline=False)
        button = discord.ui.Button(label=ref)
        async def open_verse(interaction, selected=ref):
            await interaction.response.defer()
            e,f,w = await panel('quran', selected, selected, interaction.user.id)
            await interaction.followup.send(embed=e, view=w)
        button.callback = open_verse
        view.add_item(button)
    embed.set_footer(text='Matches by meaning and wording • Quran: The Final Testament')
    await it.edit_original_response(embed=embed, view=view)

study_lock = asyncio.Lock()
STUDY_HOST_IDS = {int(v.strip()) for v in os.getenv('STUDY_HOST_IDS', '').split(',') if v.strip().isdigit()}

STUDY_ROLE_IDS = {int(v.strip()) for v in os.getenv('STUDY_ROLE_IDS', '').split(',') if v.strip().isdigit()}
STUDY_DENIED = ('Only study hosts and administrators can save the group’s place. '
                'Use `/study_resume` to read or `/study_access` to check your access.')

async def study_access(it, *, refresh=True):
    if it.guild_id != GUILD.id:
        return False
    if it.user.id in STUDY_HOST_IDS or it.permissions.administrator:
        return True
    if it.guild and it.guild.owner_id == it.user.id:
        return True
    member = it.user
    if refresh and it.guild:
        try:
            member = await it.guild.fetch_member(it.user.id)
        except discord.HTTPException:
            pass
    return (getattr(member, 'guild_permissions', discord.Permissions.none()).administrator
            or any(r.id in STUDY_ROLE_IDS for r in getattr(member, 'roles', [])))

@tree.command(name='study_access', description='Check your Grand Quran Study update access.', guild=GUILD)
async def study_access_command(it: discord.Interaction):
    await it.response.defer(ephemeral=True)
    allowed = await study_access(it)
    roles = ', '.join(f'{r.name} ({r.id})' for r in getattr(it.user, 'roles', []) if not r.is_default()) or 'None'
    await it.followup.send(
        f'Study update allowed: {allowed}\n'
        f'Your user ID: {it.user.id}\n'
        f'Discord Administrator permission: {it.permissions.administrator}\n'
        f'Roles: {roles}'[:1900], ephemeral=True)

class StudyStop(discord.ui.Modal, title='Save Quran Study'):
    def __init__(self, first, last, reached):
        super().__init__(timeout=300)
        self.first, self.last = first, last
        self.stop = discord.ui.TextInput(
            label=f'Last verse read in {reference_label(first, last)}',
            default=reached, placeholder='Chapter:verse', max_length=16,
        )
        self.add_item(self.stop)

    async def on_submit(self, it: discord.Interaction):
        try:
            start, stop = parse_reference(self.stop.value)
            if start != stop or not indices[self.first] <= indices[stop] <= indices[self.last]:
                raise InputError('Outside the selected passage')
        except InputError:
            return await it.response.send_message(
                f'Enter one verse from **{reference_label(self.first, self.last)}**. Nothing was saved.',
                ephemeral=True)
        await save_study(it, self.first, stop)


async def save_study(it: discord.Interaction, first: str, last: str, *, manual=False):
    # A component defer must create a private reply, never edit the shared card.
    await it.response.defer(ephemeral=True, thinking=True)
    if not await study_access(it):
        return await it.followup.send(STUDY_DENIED, ephemeral=True)
    try:
        async with study_lock:
            entry = await asyncio.to_thread(study.record_passage, first, last, it.user.id,
                                            skip_repeat=not manual)
    except (OSError, ValueError, KeyError, TypeError):
        logging.exception('Study save failed')
        return await it.followup.send('Could not save your place. Ask an admin to check the reader’s study storage.', ephemeral=True)
    await it.followup.send(
        f"Saved **{entry['passage']}** for Grand Quran Study. "
        f"Use `/study_resume` to reopen **{entry['last_verse']}**.", ephemeral=True)


@tree.command(name='study_update', description='Host: save the verse or range actually read in Quran study.', guild=GUILD)
@app_commands.describe(verse='Last passage read, for example 1:1-7 or 2:225')
async def study_update(it: discord.Interaction, verse: str):
    try:
        first, last = parse_reference(verse)
    except InputError as exc:
        return await it.response.send_message(str(exc), ephemeral=True)
    await save_study(it, first, last, manual=True)


async def latest_study(it):
    if it.guild_id != GUILD.id:
        await it.response.send_message('Use this in Submission.', ephemeral=True)
        return None
    try:
        async with study_lock:
            history = (await asyncio.to_thread(study.load))['history']
        if history:
            entry = history[-1]
            if entry['last_verse'] not in indices:
                raise ValueError('Unknown study verse')
            return entry
    except (OSError, ValueError, KeyError, TypeError):
        logging.exception('Could not load study progress')
        await it.response.send_message('Could not read the saved study. Ask an admin to check the reader’s study storage.', ephemeral=True)
        return None
    await it.response.send_message(
        'No study saved yet. A host can tap **Save Quran Study** under a verse or use `/study_update`.',
        ephemeral=True)
    return None


@tree.command(name='study_resume', description='Retrieve the last verse read in Grand Quran Study and continue reading.', guild=GUILD)
async def study_resume(it: discord.Interaction):
    entry = await latest_study(it)
    if entry is None:
        return
    await it.response.defer()
    verse = entry['last_verse']
    embed, _, view = await panel('quran', verse, verse, it.user.id)
    embed.set_author(name=f'Grand Quran Study · Last verse read {verse}')
    await it.edit_original_response(embed=embed, view=view)

@tree.command(name='study_latest', description='Show the latest saved Quran study passage.', guild=GUILD)
async def study_latest(it: discord.Interaction):
    entry = await latest_study(it)
    if entry is None:
        return
    embed = discord.Embed(title='Latest Grand Quran Study', description=f"Passage read: **{entry['passage']}**\nLast verse read: **{entry['last_verse']}**\nOpen the verse with `/study_resume`.")
    embed.set_footer(text='Saved ' + entry['recorded_at'])
    await it.response.send_message(embed=embed)

@tree.error
async def command_error(it,error):
    logging.error('Reader command failed',exc_info=(type(error),error,error.__traceback__))
    text='Could not load the reading. Check Attach Files permission and that all files from the update were uploaded.'
    if it.response.is_done():await it.followup.send(text,ephemeral=True)
    else:await it.response.send_message(text,ephemeral=True)

if __name__=='__main__':
    token=os.getenv('DISCORD_TOKEN','').strip()
    if not token:raise SystemExit('Add DISCORD_TOKEN to this Quran Reader service in Railway, then deploy.')
    client.run(token)



