"""Exercise the bundled Introduction and Discord controls without connecting."""
import asyncio
import hashlib
from io import BytesIO
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

import fitz

import bot
from introduction import INTRODUCTION_PATH, INTRODUCTION_PAGES, render_introduction
from source import InputError


def interaction(user=42, guild_id=bot.GUILD.id):
    return SimpleNamespace(
        user=SimpleNamespace(id=user), guild_id=guild_id,
        response=AsyncMock(), followup=AsyncMock(), edit_original_response=AsyncMock(),
    )


def button(view, label):
    return next(item for item in view.children if item.label == label)


class IntroductionSourceTests(unittest.TestCase):
    def test_complete_supplied_introduction_renders_every_page(self):
        self.assertEqual(hashlib.sha256(INTRODUCTION_PATH.read_bytes()).hexdigest(),
                         '538c1ff47f0e5e0590698b1c30c5ed07179e1c891a47963817a5e2b87fc530e6')
        with fitz.open(INTRODUCTION_PATH) as document:
            self.assertEqual(len(document), INTRODUCTION_PAGES)
            self.assertIn('INTRODUCTION', document[0].get_text())
            self.assertIn('Rashad Khalifa', document[-1].get_text())
        for page in range(INTRODUCTION_PAGES):
            image, total = render_introduction(page)
            with image:
                self.assertEqual(total, 9)
                self.assertTrue(image.read().startswith(b'\x89PNG\r\n\x1a\n'))

    def test_out_of_bounds_pages_are_rejected(self):
        for page in (-1, 9, 100, '1'):
            with self.subTest(page=page), self.assertRaises(InputError):
                render_introduction(page)


class IntroductionControlsTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.object(bot, 'render_lock', asyncio.Lock()))

    def card(self, member):
        card = member.edit_original_response.await_args.kwargs
        for attachment in card.get('attachments', []):
            self.addCleanup(attachment.close)
        if 'view' in card:
            self.addCleanup(card['view'].stop)
        return card

    async def test_command_is_registered_and_opens_first_page(self):
        self.assertIs(bot.tree.get_command('introduction', guild=bot.GUILD), bot.introduction)
        member = interaction()
        await bot.introduction.callback(member)
        member.response.defer.assert_awaited_once_with()
        card = self.card(member)
        self.assertEqual(card['embed'].title, 'Introduction')
        self.assertIn('Rashad Khalifa', card['embed'].description)
        self.assertEqual(card['embed'].footer.text, 'Page 1 of 9')
        self.assertEqual(card['embed'].image.url, 'attachment://reading.png')
        self.assertEqual(card['attachments'][0].filename, 'reading.png')
        self.assertTrue(button(card['view'], 'Previous page').disabled)
        self.assertFalse(button(card['view'], 'Next page').disabled)
        self.assertEqual([item.label for item in card['view'].children],
                         ['Previous page', 'Next page', 'Download PDF'])

    async def test_next_previous_and_last_page_boundary(self):
        member = interaction()
        await bot.introduction.callback(member, 8)
        card = self.card(member)
        await button(card['view'], 'Next page').callback(member)
        last = self.card(member)
        self.assertEqual(last['embed'].footer.text, 'Page 9 of 9')
        self.assertTrue(button(last['view'], 'Next page').disabled)
        self.assertTrue(card['view'].is_finished())
        await button(last['view'], 'Previous page').callback(member)
        previous = self.card(member)
        self.assertEqual(previous['embed'].footer.text, 'Page 8 of 9')
        self.assertFalse(button(previous['view'], 'Next page').disabled)

    async def test_other_readers_can_download_but_cannot_turn_the_page(self):
        owner = interaction()
        await bot.introduction.callback(owner)
        card = self.card(owner)
        guest = interaction(7)
        await button(card['view'], 'Next page').callback(guest)
        guest.edit_original_response.assert_not_awaited()
        guest.response.send_message.assert_awaited_once_with(
            'Start your own introduction with /introduction.', ephemeral=True)
        await button(card['view'], 'Download PDF').callback(guest)
        guest.response.defer.assert_awaited_once_with(ephemeral=True)
        download = guest.followup.send.await_args.kwargs
        self.assertTrue(download['ephemeral'])
        pdf = download['file']
        self.addCleanup(pdf.close)
        self.assertEqual(pdf.filename, 'Quran-Introduction.pdf')
        self.assertEqual(pdf.fp.read(), INTRODUCTION_PATH.read_bytes())

    async def test_other_guild_is_rejected(self):
        member = interaction(guild_id=123)
        await bot.introduction.callback(member)
        member.response.send_message.assert_awaited_once_with('Use this in Submission.', ephemeral=True)
        member.edit_original_response.assert_not_awaited()

    async def test_missing_asset_gives_readable_failure(self):
        member = interaction()
        with patch.object(bot, 'render_introduction', side_effect=FileNotFoundError), self.assertLogs(level='ERROR'):
            await bot.introduction.callback(member)
        self.assertIn('Could not display the Introduction', self.card(member)['content'])

    async def test_appendix_controls_keep_their_title_and_download(self):
        with patch.object(bot, 'render_appendix', return_value=(BytesIO(b'png'), 2)):
            embed, image, view = await bot.panel('appendix', 2, None, 42)
        self.addCleanup(image.close)
        self.addCleanup(view.stop)
        self.assertEqual(embed.title, 'Appendix 2')
        guest = interaction(7)
        await button(view, 'Next page').callback(guest)
        guest.response.send_message.assert_awaited_once_with('Start your own appendix with /appendix.', ephemeral=True)
        with patch.object(bot, 'appendix_path', return_value=INTRODUCTION_PATH):
            await button(view, 'Download PDF').callback(guest)
        download = guest.followup.send.await_args.kwargs
        pdf = download['file']
        self.addCleanup(pdf.close)
        self.assertEqual(pdf.filename, 'Appendix-2.pdf')
        self.assertTrue(download['ephemeral'])


if __name__ == '__main__':
    unittest.main()
