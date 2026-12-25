"""Synthetic text fixtures; no unpublished or invented Quran translation."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

import bot
import translations
from source import InputError, refs


def pack(code='it'):
    text = 'Testo di prova, non una traduzione' if code == 'it' else 'متن آزمایشی، ترجمه قرآن نیست'
    return {
        'schema_version': 1, 'language': code, 'approved': True,
        'basis': 'rashad-khalifa-english', 'reviewed_by': 'Test reviewer',
        'translator': 'Test translator', 'edition': 'Synthetic fixture only',
        'source_url': 'https://example.org/fixture', 'reuse_permission': 'Test fixture',
        'verses': {ref: {'text': text + ' ' + ref, 'heading': '', 'notes': []} for ref in refs},
    }


def draft_pack(code='fa', machine=False):
    data = pack(code)
    data.update(schema_version=2, enabled=True, approved=False, review_status='unreviewed',
                reviewed_by='', machine_translated=machine, publisher='Synthetic fixture')
    return data


def interaction():
    return SimpleNamespace(user=SimpleNamespace(id=42), guild_id=bot.GUILD.id,
                           response=AsyncMock(), followup=AsyncMock(),
                           edit_original_response=AsyncMock())


def button(view, label):
    return next(b for b in view.children if isinstance(b, bot.discord.ui.Button) and b.label == label)


class TranslationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(translations, 'DATA', self.directory))
        translations.catalog.cache_clear()
        self.addCleanup(translations.catalog.cache_clear)

    def install(self, code='it', data=None):
        path = self.directory / (code + '.json')
        path.write_text(json.dumps(pack(code) if data is None else data, ensure_ascii=False), encoding='utf-8')
        translations.catalog.cache_clear()
        return path

    async def test_unavailable_language_never_returns_english_as_translation(self):
        it = interaction()
        await bot.quran.callback(it, '1:1', 'Italian')
        self.assertIn('not installed', it.response.send_message.await_args.args[0])
        self.assertTrue(it.response.send_message.await_args.kwargs['ephemeral'])
        it.edit_original_response.assert_not_awaited()
        self.assertEqual(list(translations.catalog()), ['en'])

    async def test_italian_inline_navigation_and_arabic_toggle_keep_language(self):
        self.install()
        card, _, view = await bot.panel('quran', '1:7', '1:7', 42, language='Italian')
        self.assertIn('Testo di prova', card.description)
        self.assertEqual(card.author.name, 'Italiano')
        self.assertIn('Based on Rashad Khalifa', card.footer.text)
        it = interaction()
        await button(view, 'Continue at 2:1').callback(it)
        output = it.edit_original_response.await_args.kwargs
        self.assertIn('Testo di prova', output['embed'].description)
        self.assertIn('**[2:1]**', output['embed'].description)
        with patch.object(bot, 'reading_layers', return_value=[('Arabic', 'اختبار')]):
            await button(output['view'], 'Show Arabic').callback(it)
        output = it.edit_original_response.await_args.kwargs
        self.assertIn('Testo di prova', output['embed'].description)
        self.assertIn('**Arabic [2:1]**', output['embed'].description)

    async def test_language_selection_creates_private_card_without_changing_shared_study(self):
        self.install('fa')
        _, _, original = await bot.panel('quran', '1:1', '1:7', 7)
        select = next(c for c in original.children if isinstance(c, bot.discord.ui.Select))
        select._values = ['fa']  # Simulate the selection supplied by Discord.
        it = interaction()
        with patch.object(bot.study, 'record') as record:
            await select.callback(it)
            record.assert_not_called()
        it.edit_original_response.assert_not_awaited()
        response = it.followup.send.await_args.kwargs
        self.assertTrue(response['ephemeral'])
        self.assertIn('\u200fمتن آزمایشی', response['embed'].description)
        self.assertEqual(response['embed'].author.name, 'فارسی · Persian')
        self.assertFalse(original.is_finished())
        self.assertEqual([len(r['components']) for r in response['view'].to_components()], [2, 2, 2, 1])

    async def test_long_translations_are_paginated_and_saved_reference_tracks_text(self):
        data = pack()
        data['verses']['1:1']['text'] = 'Testo ' * 2000
        self.install(data=data)
        pages = bot.passage_text_pages('1:1', '1:2', language='it')
        self.assertGreater(len(pages), 1)
        self.assertTrue(all(len(text) <= 3800 for text, _ in pages))
        self.assertEqual(pages[-1][1], '1:2')
        self.assertTrue(all(reached == '1:1' for _, reached in pages[:-1]))

    async def test_prefix_suffix_works_without_changing_existing_reference_syntax(self):
        self.install('fa')
        for request, expected in [('Q1:1 fa', 'متن آزمایشی'), ('q1:1', 'In the name')]:
            message = SimpleNamespace(author=SimpleNamespace(bot=False, id=42), webhook_id=None,
                                      guild=SimpleNamespace(id=bot.GUILD.id), content=request,
                                      channel=SimpleNamespace(send=AsyncMock()))
            await bot.on_message(message)
            self.assertIn(expected, message.channel.send.await_args.kwargs['embed'].description)

    async def test_rejects_unreviewed_mismatched_incomplete_and_duplicate_packs(self):
        original = pack()
        cases = []
        for field, value in [('approved', False), ('basis', 'another-translator'),
                             ('reviewed_by', ''), ('source_url', 'javascript:example')]:
            data = copy.deepcopy(original)
            data[field] = value
            cases.append(data)
        data = copy.deepcopy(original)
        del data['verses']['2:255']
        cases.append(data)
        data = copy.deepcopy(original)
        data['verses']['9:128'] = data['verses']['9:127']
        cases.append(data)
        for data in cases:
            path = self.install(data=data)
            with self.assertRaises(ValueError):
                translations.read_pack(path, 'it')
        path.write_text('{"language":"it","language":"fa"}')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            translations.read_pack(path, 'it')
        with self.assertLogs(level='ERROR'):
            self.assertEqual(list(translations.catalog()), ['en'])

    async def test_language_autocomplete_offers_only_installed_editions(self):
        self.install('it')
        self.assertEqual([c.value for c in await bot.quran_language_choices(interaction(), '')], ['en', 'it'])
        self.assertEqual([c.value for c in await bot.quran_language_choices(interaction(), 'Italian')], ['it'])
        self.assertEqual(await bot.quran_language_choices(interaction(), 'Persian'), [])
        with self.assertRaises(InputError):
            translations.edition('../it')

    async def test_explicit_draft_persian_reads_with_status_and_keeps_english_default(self):
        self.install('fa', draft_pack())
        english, _, _ = await bot.panel('quran', '1:1', '1:1', 42)
        self.assertIn('In the name', english.description)
        card, _, view = await bot.panel('quran', '1:1', '1:1', 42, language='Persian')
        self.assertIn('\u200fمتن آزمایشی', card.description)
        self.assertIn('Unreviewed', card.author.name)
        self.assertIn('corrections pending', card.footer.text)
        select = next(c for c in view.children if isinstance(c, bot.discord.ui.Select))
        option = next(o for o in select.options if o.value == 'fa')
        self.assertIn('Unreviewed', option.label)
        choices = await bot.quran_language_choices(interaction(), 'Farsi')
        self.assertEqual([c.value for c in choices], ['fa'])
        self.assertIn('Unreviewed', choices[0].name)
        it = interaction()
        await button(view, 'Continue at 1:2').callback(it)
        changed = it.edit_original_response.await_args.kwargs['embed']
        self.assertIn('Unreviewed', changed.author.name)
        self.assertIn('**[1:2]**', changed.description)

    async def test_machine_draft_is_labelled_in_card_and_language_catalog(self):
        self.install('es', draft_pack('es', machine=True))
        card, _, _ = await bot.panel('quran', '1:1', '1:1', 42, language='Spanish')
        self.assertIn('Unreviewed machine translation', card.footer.text)
        it = interaction()
        await bot.quran_languages.callback(it)
        response = it.response.send_message.await_args.kwargs
        self.assertIn('Español · Unreviewed', response['embed'].description)
        self.assertIn('Unreviewed editions', [f.name for f in response['embed'].fields])
        self.assertTrue(response['ephemeral'])

    async def test_draft_status_does_not_bypass_integrity_or_claim_review(self):
        cases = []
        for field, value in [('enabled', False), ('approved', True), ('reviewed_by', 'claimed reviewer'),
                             ('review_status', 'unknown'), ('basis', 'another-translator')]:
            data = draft_pack()
            data[field] = value
            cases.append(data)
        data = draft_pack()
        del data['verses']['2:255']
        cases.append(data)
        for data in cases:
            with self.subTest(case=data.get('review_status'), enabled=data.get('enabled')):
                path = self.install('fa', data)
                with self.assertRaises(ValueError):
                    translations.read_pack(path, 'fa')


if __name__ == '__main__':
    unittest.main()
