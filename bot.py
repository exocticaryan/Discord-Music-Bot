import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

class MusicBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.load_extension("cogs.music")

    async def on_ready(self):
        print(f"🚀 Logged in as {self.user} (ID: {self.user.id})")
        print("🎵 Music Bot is active and ready to stream!")

if __name__ == "__main__":
    token = os.getenv("BOT_TOKEN")
    if token and token != "your_discord_bot_token_here":
        bot = MusicBot()
        bot.run(token)
    else:
        print("❌ Error: BOT_TOKEN is not configured in the .env file.")
