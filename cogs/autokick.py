import asyncio

from discord.ext import commands, tasks
from discord import app_commands
import discord

class AutoKick(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="kick", description="放置チャンネルにいるメンバーをすべて退出させます。")
    @app_commands.default_permissions(manage_channels=True, manage_guild=True)
    async def kick(self,interaction:discord.Interaction):
        await interaction.response.defer()

        afk_channel = interaction.guild.afk_channel
        if not afk_channel:
            await interaction.followup.send(content="放置チャンネルがありません。")
            return

        if len(afk_channel.members) < 1:
            await interaction.followup.send(content="❌️まだ誰も放置チャンネルに参加していません。")
            return

        new_channel = await afk_channel.clone(reason="放置チャンネルからの退出のため。")
        await new_channel.edit(position=afk_channel.position + 1)

        await afk_channel.delete(reason="放置チャンネルからの退出のため。")

        await interaction.guild.edit(afk_channel=new_channel)

        await interaction.followup.send(content="✅放置チャンネルから退出させました。")

    @tasks.loop(hours=1)
    async def autokick_loop(self):
        guilds = self.bot.guilds
        for g in guilds:
            afk_channel = g.afk_channel
            if len(afk_channel.members) < 1:
                continue

            async def process():
                try:
                    new_channel = await afk_channel.clone(reason="放置チャンネルからの退出のため。")
                    await new_channel.edit(position=afk_channel.position + 1)
                    await afk_channel.delete(reason="放置チャンネルからの退出のため。")
                    await afk_channel.guild.edit(afk_channel=new_channel)

                    print(f"[AutoKick] {g.id}の放置チャンネルを自動で解散させました。")
                except:
                    return

            asyncio.create_task(process())

    @commands.Cog.listener("on_ready")
    async def on_ready(self):
        self.autokick_loop.start()

async def setup(bot):
    await bot.add_cog(AutoKick(bot))