"""Exercise the actual Discord controls against a temporary study history."""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

import bot
import study


def interaction(user=42, *, admin=False, roles=(), guild_id=bot.GUILD.id):
    member = SimpleNamespace(id=user, roles=[SimpleNamespace(id=r) for r in roles])
    return SimpleNamespace(
        user=member, guild_id=guild_id, permissions=SimpleNamespace(administrator=admin),
        guild=SimpleNamespace(owner_id=100, fetch_member=AsyncMock(return_value=member)),
        response=AsyncMock(), followup=AsyncMock(), edit_original_response=AsyncMock(),
    )


def button(view, label):
    return next(b for b in view.children if b.label == label)


async def save_button(first, last=None, page=0):
    _, _, view = await bot.panel('quran', first, last or first, 5, page)
    return button(view, 'Save Quran Study')


class StudyTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(study, 'PATH', Path(directory) / 'study.json'))
        self.enterContext(patch.multiple(bot, STUDY_HOST_IDS={42}, STUDY_ROLE_IDS={84},
                                         study_lock=asyncio.Lock()))

    async def test_host_saves_and_anyone_can_resume_without_advancing(self):
        host = interaction()
        save = await save_button('2:255')
        await save.callback(host)
        host.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
        self.assertTrue(host.followup.send.await_args.kwargs['ephemeral'])
        self.assertEqual(study.load()['history'][0]['host_id'], 42)
        reader = interaction(7)
        await bot.study_resume.callback(reader)
        card = reader.edit_original_response.await_args.kwargs
        self.assertIn('**[2:255]**', card['embed'].description)
        rows = card['view'].to_components()
        # Installed languages may add a selector after the unchanged study controls.
        self.assertEqual([len(row['components']) for row in rows[:3]], [2, 2, 2])
        if len(rows) > 3:
            self.assertEqual(len(rows), 4)
            self.assertEqual(len(rows[3]['components']), 1)
            self.assertEqual(rows[3]['components'][0]['type'], 3)
        await button(card['view'], 'Continue at 2:256').callback(reader)
        new_card = reader.edit_original_response.await_args.kwargs
        self.assertIn('**[2:256]**', new_card['embed'].description)
        self.assertEqual(study.load()['history'][-1]['last_verse'], '2:255')
        await button(new_card['view'], 'Save Quran Study').callback(host)
        self.assertEqual(study.load()['history'][-1]['last_verse'], '2:256')

    async def test_range_defaults_to_current_page_and_accepts_an_earlier_stop(self):
        host = interaction(8, roles=[84])
        await (await save_button('2:1', '2:45')).callback(host)
        modal = host.response.send_modal.await_args.args[0]
        self.assertEqual(modal.stop.default, '2:25')
        self.assertFalse(study.PATH.exists())
        modal.stop._value = '2:19'  # Simulate the text Discord sends on submit.
        await modal.on_submit(host)
        entry = study.load()['history'][-1]
        self.assertEqual((entry['passage'], entry['last_verse']), ('2:1-19', '2:19'))
        await (await save_button('2:1', '2:45', -1)).callback(host)
        self.assertEqual(host.response.send_modal.await_args.args[0].stop.default, '2:45')

    async def test_permissions_are_checked_on_click_and_submit(self):
        for member in [interaction(7), interaction(42, guild_id=123)]:
            await (await save_button('1:7')).callback(member)
            self.assertTrue(member.followup.send.await_args.kwargs['ephemeral'])
            await (await save_button('1:1', '1:7')).callback(member)
            member.response.send_modal.assert_not_awaited()
        host = interaction()
        await (await save_button('1:1', '1:7')).callback(host)
        modal = host.response.send_modal.await_args.args[0]
        modal.stop._value = '1:7'
        with patch.object(bot, 'STUDY_HOST_IDS', set()):
            await modal.on_submit(host)
        self.assertFalse(study.PATH.exists())

    async def test_out_of_range_or_invalid_stop_cannot_change_history(self):
        for value in ('2:100', '2:1-4', '2:99', '1:7', 'bad'):
            modal = bot.StudyStop('2:2', '2:10', '2:10')
            modal.stop._value = value
            author = interaction()
            await modal.on_submit(author)
            self.assertTrue(author.response.send_message.await_args.kwargs['ephemeral'])
        self.assertFalse(study.PATH.exists())

    async def test_manual_save_and_repeat_preserve_existing_range(self):
        admin = interaction(25, admin=True)
        await bot.study_update.callback(admin, 'Q1:1-7')
        before = study.PATH.read_bytes()
        await (await save_button('1:7')).callback(admin)
        self.assertEqual(before, study.PATH.read_bytes())
        await bot.study_latest.callback(admin)
        self.assertIn('1:1-7', admin.response.send_message.await_args.kwargs['embed'].description)
        await bot.study_resume.callback(admin)
        view = admin.edit_original_response.await_args.kwargs['view']
        self.assertFalse(button(view, 'Continue at 2:1').disabled)

    async def test_cross_chapter_card_and_last_verse(self):
        host = interaction(100)
        await (await save_button('9:126', '10:2')).callback(host)
        modal = host.response.send_modal.await_args.args[0]
        modal.stop._value = '10:1'
        await modal.on_submit(host)
        self.assertEqual(study.load()['history'][-1]['passage'], '9:126-10:1')
        study.record('114:6', 42)
        await bot.study_resume.callback(host)
        view = host.edit_original_response.await_args.kwargs['view']
        self.assertTrue(button(view, 'Next verse').disabled)

    async def test_empty_study_and_corrupt_file_give_private_feedback(self):
        reader = interaction(7)
        await bot.study_resume.callback(reader)
        self.assertTrue(reader.response.send_message.await_args.kwargs['ephemeral'])
        reader.edit_original_response.assert_not_awaited()
        study.PATH.write_text('{')
        with self.assertLogs(level='ERROR'):
            await bot.study_resume.callback(reader)
            await (await save_button('1:1')).callback(interaction())
        self.assertEqual(study.PATH.read_text(), '{')

    async def test_simultaneous_clicks_do_not_duplicate_history(self):
        save = await save_button('9:127')
        await asyncio.gather(save.callback(interaction()), save.callback(interaction()))
        self.assertEqual(len(study.load()['history']), 1)
        reader = interaction(7)
        await bot.study_resume.callback(reader)
        view = reader.edit_original_response.await_args.kwargs['view']
        self.assertFalse(button(view, 'Continue at 10:1').disabled)

