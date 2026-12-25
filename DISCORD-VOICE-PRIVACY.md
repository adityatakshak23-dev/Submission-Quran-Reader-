# Hide voice channels from preview visitors and unverified members

The supplied screenshot shows VC1 and its participants while Discord is in server preview mode. A locked voice channel can still be visible: the important permission is **View Channel**. Denying only **Connect** does not hide the channel.

These settings have not been applied to the live server. Discord sign-in is still required.

1. Open the **VOICE CHANNELS** category, choose **Edit Category → Permissions**, and inspect existing role overrides.
2. Set **@everyone → View Channel** to the red **X**. Keep **Connect** denied for newcomers.
3. Give the existing role awarded after verification **View Channel** and **Connect**. Preserve the access of existing staff and service bots. Use the actual verified-role name in the server.
4. Inspect **VC1** and every voice channel in that category. If a channel has individual permissions, apply the visibility change there too. Use **Sync Now** only if all category permissions are suitable: syncing replaces the channel's existing overrides.
5. Check every role assigned before verification. An explicit channel **Allow View Channel** on another role or member can restore visibility even if another role denies it. Remove such visibility grants from unverified access paths; retain intended verified/staff exceptions.
6. Verify through a non-member preview and a joined account without the verification role. Both the voice channel and its participant list should be absent. Verify that an existing verified member can still see and join it.

| Access | View Channel | Connect |
| --- | --- | --- |
| @everyone / preview visitors | Deny | Deny |
| Unverified roles | No allow that overrides the deny | No allow that overrides the deny |
| Existing verified role | Allow | Allow |
| Staff and service bots | Preserve required access | Preserve required access |

This changes voice-channel visibility; public welcome, rules and verification channels can remain available. Treat any dedicated voice-verification room separately so newcomers can still complete verification.

Sources:

- https://support.discord.com/hc/en-us/articles/10543994968087-Channel-Permissions-Settings-101
- https://support.discord.com/hc/en-us/articles/206029707-Setting-Up-Permissions-FAQ
- https://support.discord.com/hc/en-us/articles/115001580171-Channel-Categories-101
