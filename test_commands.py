"""Exercise slash and message entry paths without connecting to Discord."""
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import discord
import bot


def interaction(guild_id=bot.GUILD.id):
    return SimpleNamespace(user=SimpleNamespace(id=42), guild_id=guild_id,
                           response=AsyncMock(), followup=AsyncMock(),
                           edit_original_response=AsyncMock())


def message(content, *, guild_id=bot.GUILD.id, automated=False):
    return SimpleNamespace(author=SimpleNamespace(id=42, bot=automated), webhook_id=None,
                           guild=SimpleNamespace(id=guild_id), content=content,
                           channel=SimpleNamespace(id=99, send=AsyncMock()))


class CommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_short_command_is_registered_with_language_autocomplete(self):
        self.assertIs(bot.tree.get_command('q', guild=bot.GUILD), bot.q)
        self.assertIs(bot.tree.get_command('quran', guild=bot.GUILD), bot.quran)
        for command in (bot.q, bot.quran):
            data = command.to_dict(bot.tree)
            options = {o['name']: o for o in data['options']}
            self.assertTrue(options['verse']['required'])
            self.assertTrue(options['language']['autocomplete'])
        choices = await bot.quran_language_choices(interaction(), '')
        self.assertEqual({item.value for item in choices}, {'en', 'fa', 'fr', 'es'})

    async def test_short_slash_command_reads_all_installed_languages(self):
        for language in ('en', 'fa', 'fr', 'es'):
            with self.subTest(language=language):
                it = interaction()
                await bot.q.callback(it, '1:1-7', language)
                it.response.defer.assert_awaited_once()
                result = it.edit_original_response.await_args.kwargs
                self.assertIn('**[1:1]**', result['embed'].description)
                self.assertIn('**[1:7]**', result['embed'].description)
                select = next(c for c in result['view'].children if isinstance(c, discord.ui.Select))
                self.assertEqual(next(o.value for o in select.options if o.default), language)
                if language != 'en':
                    self.assertIn('Unreviewed', result['embed'].author.name)
                if language == 'fa':
                    self.assertIn('\u200f', result['embed'].description)
                if language == 'es':
                    self.assertIn('machine translation', result['embed'].footer.text)

    async def test_pasted_plain_request_works_in_both_slash_commands(self):
        for command in (bot.q, bot.quran):
            it = interaction()
            await command.callback(it, 'Q1:1-7 fa')
            output = it.edit_original_response.await_args.kwargs['embed']
            self.assertIn('\u200f', output.description)
            self.assertIn('Unreviewed', output.author.name)

    async def test_bad_requests_reply_privately_without_fallback(self):
        for verse, language, expected in [('1:1 fa', 'fr', 'different languages'),
                                          ('1:1 it', 'en', 'not installed'),
                                          ('999:1', 'en', 'not in the supplied edition')]:
            it = interaction()
            await bot.q.callback(it, verse, language)
            args = it.response.send_message.await_args
            self.assertIn(expected, args.args[0])
            self.assertTrue(args.kwargs['ephemeral'])
            it.edit_original_response.assert_not_awaited()

    async def test_plain_and_mentioned_messages_use_the_same_reader(self):
        with patch.object(bot, 'client', SimpleNamespace(user=SimpleNamespace(id=900))):
            for value in ('Q1:1 fa', 'q 1:1 FA', '<@900> Q1:1 fa', '<@!900> q1:1 fa'):
                m = message(value)
                await bot.on_message(m)
                self.assertIn('\u200f', m.channel.send.await_args.kwargs['embed'].description)

    async def test_unrelated_or_automated_messages_are_ignored(self):
        with patch.object(bot, 'client', SimpleNamespace(user=SimpleNamespace(id=900))):
            cases = [message(''), message('hello Q1:1'), message('<@901> Q1:1'),
                     message('Q1:1', guild_id=1), message('Q1:1', automated=True)]
            for m in cases:
                await bot.on_message(m)
                m.channel.send.assert_not_awaited()

    async def test_status_checks_bot_permissions_without_mutating_them(self):
        it = interaction()
        member = SimpleNamespace(id=900)
        it.guild = SimpleNamespace(me=member)
        permissions = discord.Permissions(view_channel=False, send_messages=True, embed_links=True)
        channel = MagicMock()
        channel.permissions_for.return_value = permissions
        it.channel = channel
        info = SimpleNamespace(flags=SimpleNamespace(gateway_message_content=False,
                                                     gateway_message_content_limited=True))
        with patch.object(bot.client, 'application_info', AsyncMock(return_value=info)):
            await bot.reader_status.callback(it)
        channel.permissions_for.assert_called_once_with(member)
        channel.set_permissions.assert_not_called()
        result = it.followup.send.await_args.kwargs
        self.assertTrue(result['ephemeral'])
        fields = {f.name: f.value for f in result['embed'].fields}
        self.assertIn('View Channel: Blocked', fields['Bot permissions in this channel'])
        self.assertIn('Message Content access: Enabled', fields['Message access'])
        self.assertFalse(permissions.view_channel)

    async def test_status_identifies_thread_send_and_missing_content_access(self):
        it = interaction()
        it.guild = SimpleNamespace(me=SimpleNamespace(id=900))
        it.channel = MagicMock(spec=discord.Thread)
        it.channel.permissions_for.return_value = discord.Permissions(
            view_channel=True, send_messages=True, send_messages_in_threads=False, embed_links=True)
        info = SimpleNamespace(flags=SimpleNamespace(gateway_message_content=False,
                                                     gateway_message_content_limited=False))
        with patch.object(bot.client, 'application_info', AsyncMock(return_value=info)):
            await bot.reader_status.callback(it)
        fields = {f.name: f.value for f in it.followup.send.await_args.kwargs['embed'].fields}
        self.assertIn('Send Messages: Blocked', fields['Bot permissions in this channel'])
        self.assertIn('Message Content access: Not enabled', fields['Message access'])

    async def test_status_does_not_claim_success_when_lookup_times_out(self):
        it = interaction()
        it.guild = None
        it.channel = None
        with patch.object(bot.client, 'application_info', AsyncMock(side_effect=TimeoutError)):
            await bot.reader_status.callback(it)
        fields = {f.name: f.value for f in it.followup.send.await_args.kwargs['embed'].fields}
        self.assertIn('Could not determine', fields['Bot permissions in this channel'])
        self.assertIn('Could not check', fields['Message access'])

    async def test_new_slash_commands_keep_server_restriction(self):
        for command, args in [(bot.q, ('1:1',)), (bot.reader_status, ())]:
            it = interaction(guild_id=1)
            await command.callback(it, *args)
            it.response.send_message.assert_awaited_once_with('Use this in Submission.', ephemeral=True)
            it.response.defer.assert_not_awaited()


if __name__ == '__main__':
    unittest.main()
