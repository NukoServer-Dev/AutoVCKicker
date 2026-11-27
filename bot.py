from discord.ext import commands
import discord
import dotenv
import os

dotenv.load_dotenv()

intents = discord.Intents.none()
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

@bot.event
async def setup_hook():
    await bot.load_extension("cogs.autokick")
    await bot.tree.sync()

bot.run(os.environ.get('DISCORD_TOKEN'))