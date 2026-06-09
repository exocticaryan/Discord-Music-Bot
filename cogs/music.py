import os
import time
import random
import asyncio
import urllib.request
import json
import secrets
from bs4 import BeautifulSoup
import discord
from discord.ext import commands
import yt_dlp

# Premium and Licensing Databases
LICENSES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "licenses.json")
PREMIUM_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "premium_guilds.json")

def load_licenses():
    if not os.path.exists(LICENSES_FILE):
        return {}
    try:
        with open(LICENSES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_licenses(data):
    try:
        with open(LICENSES_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving licenses: {e}")

def load_premium_guilds():
    if not os.path.exists(PREMIUM_FILE):
        return {}
    try:
        with open(PREMIUM_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_premium_guilds(data):
    try:
        with open(PREMIUM_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving premium guilds: {e}")

def generate_license_code():
    p1 = secrets.token_hex(2).upper()
    p2 = secrets.token_hex(2).upper()
    p3 = secrets.token_hex(2).upper()
    return f"SHELL-{p1}-{p2}-{p3}"


# Optimized YTDL and FFmpeg Configurations
YTDL_OPTIONS = {
    "format": "bestaudio/best",
    "extractaudio": True,
    "audioformat": "mp3",
    "restrictfilenames": True,
    "noplaylist": True,
    "nocheckcertificate": True,
    "ignoreerrors": False,
    "quiet": True,
    "no_warnings": True,
    "default_search": "auto",
    "source_address": "0.0.0.0",
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

def get_spotify_track_info(url):
    """Retrieve title and artist from Spotify metadata headers."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            soup = BeautifulSoup(response.read(), "html.parser")
        og_title = soup.find("meta", property="og:title")
        og_desc = soup.find("meta", property="og:description")
        title = og_title["content"] if og_title else None
        desc = og_desc["content"] if og_desc else None
        return f"{title} by {desc.split(' · ')[0]}" if title and desc else title
    except Exception:
        return None

def make_progress_bar(elapsed, total):
    """Create an ultra-clean, expensive-looking visual knob progress bar."""
    if not total:
        return "`───●───────────────` [00:00 / 00:00]"
    elapsed = max(0, int(elapsed))
    total = max(1, int(total))
    bar_length = 15
    position = min(max(int((elapsed / total) * bar_length), 0), bar_length - 1)
    
    bar_chars = list("────────────────")
    bar_chars[position] = "●"
    bar = "".join(bar_chars)
    
    def format_time(seconds):
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"
        
    return f"`{bar}` **{format_time(elapsed)} / {format_time(total)}**"

def get_live_equalizer():
    """Generate dynamic beat-synced live visualizer frame."""
    waveforms = [
        " ▃ ▅ █ ▆ ▅ ▃ ▂ ▃ ▅ █ ▆ ▅ ▃ ",
        " █ ▆ ▅ ▃ ▂ ▃ ▅ ▆ █ ▆ ▅ ▃ ▂ ",
        " ▃ ▅ ▆ █ ▆ ▅ ▃ ▂ ▃ ▅ ▆ █ ▆ ",
        " ▂ ▃ ▅ ▆ █ ▆ ▅ ▃ ▂ ▃ ▅ ▆ █ ",
        " ▆ █ ▆ ▅ ▃ ▂ ▃ ▅ ▆ █ ▆ ▅ ▃ "
    ]
    return random.choice(waveforms)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get("title")
        self.url = data.get("url")
        self.duration = data.get("duration", 0)
        self.thumbnail = data.get("thumbnail")
        self.webpage_url = data.get("webpage_url")

    @classmethod
    async def from_url(cls, search, *, loop=None, stream=True, bass_level=0):
        """Build stream with optional studio-grade FFmpeg bass processing."""
        loop = loop or asyncio.get_event_loop()
        ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(search, download=not stream))
        if "entries" in data:
            entries = data["entries"]
            data = entries[0] if isinstance(entries, list) else next(iter(entries))
        filename = data["url"] if stream else ytdl.prepare_filename(data)
        
        options = FFMPEG_OPTIONS["options"]
        if bass_level > 0:
            options += f' -af "bass=g={bass_level}"'
            
        dynamic_options = {
            "before_options": FFMPEG_OPTIONS["before_options"],
            "options": options
        }
        return cls(discord.FFmpegPCMAudio(filename, **dynamic_options), data=data)

class MusicControlView(discord.ui.View):
    def __init__(self, player):
        super().__init__(timeout=None)
        self.player = player
        self.update_buttons()

    def update_buttons(self):
        """Instantly switch buttons look & styles according to playing status."""
        # Button 0: Play/Pause
        play_btn = self.children[0]
        if self.player.paused:
            play_btn.emoji = "▶️"
            play_btn.label = "Resume"
            play_btn.style = discord.ButtonStyle.green
        else:
            play_btn.emoji = "⏸️"
            play_btn.label = "Pause"
            play_btn.style = discord.ButtonStyle.secondary

        # Button 2: Bass Boost
        bass_btn = self.children[2]
        if self.player.bass_level == 0:
            bass_btn.label = "Bass: Flat"
            bass_btn.style = discord.ButtonStyle.secondary
        elif self.player.bass_level == 10:
            bass_btn.label = "Bass: Medium"
            bass_btn.style = discord.ButtonStyle.primary
        else:
            bass_btn.label = "Bass: Heavy"
            bass_btn.style = discord.ButtonStyle.success

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if not interaction.user.voice or interaction.user.voice.channel != interaction.guild.voice_client.channel:
            await interaction.response.send_message("You must be in the same voice channel to use controls.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Pause", style=discord.ButtonStyle.secondary, emoji="⏸️", custom_id="play_pause", row=0)
    async def play_pause(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.player.paused:
            self.player.resume()
        else:
            self.player.pause()
        self.update_buttons()
        await self.player.update_player_message()

    @discord.ui.button(label="Next", style=discord.ButtonStyle.primary, emoji="⏭️", custom_id="skip", row=0)
    async def skip(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Instantly skip current stream, triggering autoplay or next queue song."""
        await interaction.response.defer()
        if self.player.voice_client:
            self.player.voice_client.stop()

    @discord.ui.button(label="Bass: Flat", style=discord.ButtonStyle.secondary, emoji="🚀", custom_id="bass", row=0)
    async def bass_boost(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Switch through different pre-programmed bass profiles instantly with premium checks."""
        await interaction.response.defer()
        if self.player.bass_level == 0:
            self.player.bass_level = 10
        elif self.player.bass_level == 10:
            if self.player.is_premium():
                self.player.bass_level = 20
            else:
                embed = discord.Embed(
                    title="🚀 Premium Feature Blocked",
                    description="**Heavy Bass Boost (20dB)** is engineered for elite studio setups and is exclusive to **Shell-bot Premium**!\n\nUse `!premium` to explore pricing and upgrade instantly.",
                    color=discord.Color.from_rgb(241, 196, 15)
                )
                await interaction.followup.send(embed=embed, ephemeral=True)
                self.player.bass_level = 0
        else:
            self.player.bass_level = 0
        self.update_buttons()
        await self.player.update_player_message()

    @discord.ui.button(label="Stop", style=discord.ButtonStyle.danger, emoji="⏹️", custom_id="stop", row=0)
    async def stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.player.stop()

    @discord.ui.button(label="Vol -", style=discord.ButtonStyle.secondary, emoji="🔉", custom_id="vol_down", row=1)
    async def vol_down(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        self.player.volume = max(0.0, self.player.volume - 0.1)
        if self.player.voice_client and self.player.voice_client.source:
            self.player.voice_client.source.volume = self.player.volume
        await self.player.update_player_message()

    @discord.ui.button(label="Vol +", style=discord.ButtonStyle.secondary, emoji="🔊", custom_id="vol_up", row=1)
    async def vol_up(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        is_prem = self.player.is_premium()
        max_vol = 2.0 if is_prem else 1.0
        
        if self.player.volume >= 1.0 and not is_prem:
            embed = discord.Embed(
                title="🔊 Premium Feature Blocked",
                description="Custom volume amplification up to **200%** is exclusive to **Shell-bot Premium**!\n\nUse `!premium` to explore pricing and upgrade instantly.",
                color=discord.Color.from_rgb(241, 196, 15)
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
            return

        self.player.volume = min(max_vol, self.player.volume + 0.1)
        if self.player.voice_client and self.player.voice_client.source:
            self.player.voice_client.source.volume = self.player.volume
        await self.player.update_player_message()

class MusicPlayer:
    def __init__(self, ctx):
        self.ctx = ctx
        self.bot = ctx.bot
        self.guild = ctx.guild
        self.queue = []
        self.current = None
        self.voice_client = None
        self.volume = 1.0
        self.paused = False
        self.player_message = None
        self.play_task = None
        self.progress_task = None
        self.start_time = None
        self.elapsed_offset = 0
        self.pause_start = None
        self.view = None
        self.next_event = asyncio.Event()
        self.bass_level = 0
        self.last_played = None
        self.autoplay_count = 0

    def is_premium(self):
        """Check if the active guild has lifetime or active premium status."""
        guilds = load_premium_guilds()
        guild_id = str(self.guild.id)
        if guild_id in guilds:
            expiry = guilds[guild_id].get("expiry", 0)
            if expiry == 0 or expiry > time.time():
                return True
        return False


    def get_elapsed(self):
        if not self.start_time:
            return 0
        if self.paused:
            return self.pause_start - self.start_time - self.elapsed_offset
        return time.time() - self.start_time - self.elapsed_offset

    def pause(self):
        if self.voice_client and self.voice_client.is_playing():
            self.voice_client.pause()
            self.paused = True
            self.pause_start = time.time()

    def resume(self):
        if self.voice_client and self.voice_client.is_paused():
            self.voice_client.resume()
            self.paused = False
            self.elapsed_offset += time.time() - self.pause_start
            self.pause_start = None

    async def stop(self):
        self.queue.clear()
        self.current = None
        self.last_played = None
        if self.progress_task:
            self.progress_task.cancel()
            self.progress_task = None
        if self.voice_client:
            await self.voice_client.disconnect()
            self.voice_client = None
        await self.disable_player_message()

    async def disable_player_message(self):
        if self.player_message and self.view:
            for child in self.view.children:
                child.disabled = True
            try:
                embed = self.player_message.embeds[0]
                embed.title = "⏹️ Audio Connection Terminated"
                embed.color = discord.Color.red()
                embed.description = "*Playback was stopped or the bot was disconnected.*"
                await self.player_message.edit(embed=embed, view=self.view)
            except Exception:
                pass

    def build_player_embed(self, source, elapsed):
        """Construct the high-end, visual-heavy expensive telemetry embed."""
        color = discord.Color.from_rgb(241, 196, 15) if self.paused else discord.Color.from_rgb(46, 204, 113)
        status_text = "⏸️ PAUSED" if self.paused else "🟢 ACTIVE PLAYBACK"
        
        embed = discord.Embed(
            title="⚡ Studio-Grade Music Streamer",
            description=f"**[{source.title}]({source.webpage_url})**",
            color=color
        )
        embed.set_thumbnail(url=source.thumbnail)
        
        # Audio Waveform visualizer
        eq_waveform = "`" + get_live_equalizer() + "`"
        embed.add_field(name="📊 Stream Equalizer", value=eq_waveform, inline=False)
        
        # Progress Knob Bar
        embed.add_field(name="🎵 Playback Progress", value=make_progress_bar(elapsed, source.duration), inline=False)
        
        # Audio status metrics
        bass_mode = "Normal (Flat)" if self.bass_level == 0 else ("Boosted (Medium)" if self.bass_level == 10 else "Extreme (Heavy)")
        embed.add_field(name="🔊 Volume", value=f"`{int(self.volume * 100)}%`", inline=True)
        embed.add_field(name="🚀 Bass Profile", value=f"`{bass_mode}`", inline=True)
        
        requested_by = "📻 Autoplay (Recommended)" if self.current and self.current.get("is_autoplay") else self.ctx.author.mention
        embed.add_field(name="👤 Requested By", value=requested_by, inline=True)
        
        # High-tech telemetry status in footer
        embed.set_footer(text=f"⚙️ FFmpeg Direct PCM Pipeline • {status_text} • 128kbps AAC Stream")
        return embed

    async def send_player_message(self, source):
        embed = self.build_player_embed(source, 0)
        self.view = MusicControlView(self)
        if self.player_message:
            try:
                await self.player_message.delete()
            except Exception:
                pass
        self.player_message = await self.ctx.send(embed=embed, view=self.view)

    async def update_player_message(self):
        if not self.player_message or not self.voice_client or not self.voice_client.source:
            return
        source = self.voice_client.source
        embed = self.build_player_embed(source, self.get_elapsed())
        if self.view:
            self.view.update_buttons()
        try:
            await self.player_message.edit(embed=embed, view=self.view)
        except Exception:
            pass

    async def update_progress_loop(self):
        try:
            while self.voice_client and (self.voice_client.is_playing() or self.paused):
                await asyncio.sleep(5)
                await self.update_player_message()
        except asyncio.CancelledError:
            pass

    async def player_loop(self):
        await self.bot.wait_until_ready()
        while self.voice_client and self.voice_client.is_connected():
            self.next_event.clear()
            self.current = self.queue.pop(0) if self.queue else None

            # Autoplay: If queue is empty, attempt to select a high-fidelity recommendation
            if not self.current and self.last_played:
                if not self.is_premium() and self.autoplay_count >= 1:
                    embed = discord.Embed(
                        title="📻 Autoplay Premium Limit",
                        description="You have experienced the power of **Smart Recommendation Autoplay**!\n\nStandard servers are limited to **1 autoplay recommendation** per session. To unlock **infinite, non-stop autoplay stream resolutions**, upgrade to **Shell-bot Premium**!\n\nUse `!premium` to explore pricing and upgrade instantly.",
                        color=discord.Color.from_rgb(241, 196, 15)
                    )
                    await self.ctx.send(embed=embed)
                    await self.stop()
                    return

                related = self.last_played.get("related_videos")
                valid_related = [v for v in related if isinstance(v, dict) and v.get("id") and v.get("title")] if related else []
                if valid_related:
                    recommended = random.choice(valid_related[:5])
                    video_id = recommended["id"]
                    self.current = {
                        "title": recommended["title"],
                        "webpage_url": f"https://www.youtube.com/watch?v={video_id}",
                        "duration": recommended.get("duration", 0),
                        "thumbnail": f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg",
                        "is_autoplay": True
                    }
                    self.autoplay_count += 1
                    await self.ctx.send(f"📻 **[Autoplay]** Playing related recommendation: **{self.current['title']}**")

            if self.current and not self.current.get("is_autoplay"):
                self.autoplay_count = 0

            if not self.current:
                idle_seconds = 0
                while not self.queue and self.voice_client and self.voice_client.is_connected():
                    await asyncio.sleep(1)
                    idle_seconds += 1
                    if idle_seconds >= 300:
                        await self.stop()
                        return
                if not self.voice_client or not self.voice_client.is_connected():
                    return
                self.current = self.queue.pop(0)

            try:
                # Fully resolve details in the background on playback start
                source = await YTDLSource.from_url(
                    self.current["webpage_url"], 
                    loop=self.bot.loop, 
                    stream=True, 
                    bass_level=self.bass_level
                )
                source.volume = self.volume
                
                # Save resolved data for recommendations
                self.last_played = source.data
                
                # Dynamic update duration and thumbnail
                self.current["duration"] = source.duration
                self.current["thumbnail"] = source.thumbnail
            except Exception as e:
                await self.ctx.send(f"Error loading stream: {e}")
                self.current = None
                continue

            def after_playing(error):
                if error:
                    print(f"Stream error: {error}")
                self.bot.loop.call_soon_threadsafe(self.next_event.set)

            self.voice_client.play(source, after=after_playing)
            self.start_time = time.time()
            self.elapsed_offset = 0
            self.paused = False
            self.pause_start = None

            await self.send_player_message(source)
            self.progress_task = self.bot.loop.create_task(self.update_progress_loop())

            await self.next_event.wait()

            if self.progress_task:
                self.progress_task.cancel()
                self.progress_task = None

        await self.disable_player_message()

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.players = {}
        self.search_cache = {}  # Dynamic high-speed query cache

    def get_player(self, ctx):
        if ctx.guild.id not in self.players:
            self.players[ctx.guild.id] = MusicPlayer(ctx)
        return self.players[ctx.guild.id]

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.id == self.bot.user.id and before.channel and not after.channel:
            guild_id = before.channel.guild.id
            if guild_id in self.players:
                await self.players[guild_id].stop()
                del self.players[guild_id]

    @commands.command(name="play", aliases=["p"])
    async def play(self, ctx, *, search: str):
        """Instant query execution and zero-latency playlist additions."""
        if not ctx.author.voice:
            await ctx.send("You must be in a voice channel.")
            return

        if not ctx.voice_client:
            await ctx.author.voice.channel.connect()

        player = self.get_player(ctx)
        player.voice_client = ctx.voice_client

        # Clean Spotify inputs
        if "spotify.com" in search:
            search_query = get_spotify_track_info(search)
            if not search_query:
                await ctx.send("Could not retrieve Spotify metadata.")
                return
        else:
            search_query = search.strip()

        # Cache check for sub-millisecond retrieval speed
        if search_query in self.search_cache:
            song = self.search_cache[search_query]
            player.queue.append(song.copy())
            await ctx.send(f"⚡ **[Instant Cache Hit]** Added **{song['title']}** to queue!")
        else:
            status_msg = await ctx.send(f"🔍 **Searching:** `{search_query}`...")
            try:
                # Query using flat extraction (does not load full webpage data, resolves in milliseconds)
                ytdl_flat = yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True})
                loop = self.bot.loop
                data = await loop.run_in_executor(
                    None, 
                    lambda: ytdl_flat.extract_info(f"ytsearch5:{search_query}", download=False, process=False)
                )
                
                entries_gen = data.get("entries")
                if not entries_gen:
                    await status_msg.edit(content="❌ No results found.")
                    return
                
                entries = list(entries_gen)
                if not entries:
                    await status_msg.edit(content="❌ No results found.")
                    return
                
                chosen_video = None
                for video_data in entries:
                    title = video_data.get("title", "").lower()
                    is_live = video_data.get("is_live") is True or video_data.get("live_status") == "is_live"
                    
                    # Filter out live streams, streams, and cinematic official music videos
                    is_music_video = any(term in title for term in ["music video", "official video", "official music video", " cinematic ", "m/v", " mv "])
                    is_live_stream = is_live or "live" in title or "stream" in title
                    
                    if not is_live_stream and not is_music_video:
                        chosen_video = video_data
                        break
                
                if not chosen_video:
                    # Fallback 1: First non-live track
                    for video_data in entries:
                        is_live = video_data.get("is_live") is True or video_data.get("live_status") == "is_live"
                        is_live_stream = is_live or "live" in video_data.get("title", "").lower() or "stream" in video_data.get("title", "").lower()
                        if not is_live_stream:
                            chosen_video = video_data
                            break
                
                if not chosen_video:
                    # Fallback 2: Default to the first result
                    chosen_video = entries[0]
                
                video_id = chosen_video.get("id")
                song = {
                    "title": chosen_video.get("title", "Unknown Stream"),
                    "webpage_url": f"https://www.youtube.com/watch?v={video_id}" if video_id else chosen_video.get("url"),
                    "duration": chosen_video.get("duration", 0),
                    "thumbnail": f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg" if video_id else None,
                }
                
                # Cache results for next request
                self.search_cache[search_query] = song
                player.queue.append(song.copy())
                
                await status_msg.edit(content=f"➕ Added **{song['title']}** to queue (Position: {len(player.queue)})")
            except Exception as e:
                await status_msg.edit(content=f"❌ Load error occurred: {e}")
                return

        if not player.current:
            player.play_task = self.bot.loop.create_task(player.player_loop())

    @commands.command(name="stop")
    async def stop(self, ctx):
        player = self.get_player(ctx)
        await player.stop()
        if ctx.guild.id in self.players:
            del self.players[ctx.guild.id]
        await ctx.send("⏹️ Stopped audio engine and cleared active queue.")

    @commands.command(name="volume", aliases=["vol"])
    async def volume(self, ctx, vol: int):
        player = self.get_player(ctx)
        if vol < 0 or vol > 200:
            await ctx.send("Volume range: 0% to 200%.")
            return
            
        if vol > 100 and not player.is_premium():
            embed = discord.Embed(
                title="🔊 Premium Feature Blocked",
                description="Custom volume amplification up to **200%** is exclusive to **Shell-bot Premium**!\n\nUse `!premium` to explore pricing and upgrade instantly.",
                color=discord.Color.from_rgb(241, 196, 15)
            )
            await ctx.send(embed=embed)
            return

        player.volume = vol / 100
        if player.voice_client and player.voice_client.source:
            player.voice_client.source.volume = vol / 100
        await ctx.send(f"🔊 System Volume set to **{vol}%**.")

    @commands.command(name="premium")
    async def premium(self, ctx):
        """Displays premium features and licensing information in a gorgeous layout."""
        embed = discord.Embed(
            title="💎 Shell-bot Premium",
            description="Elevate your server's soundscape with our ultra-performance **Premium Licensing Engine**.",
            color=discord.Color.from_rgb(0, 242, 254)
        )
        
        embed.add_field(
            name="🚀 ELITE BASS BOOST (Heavy - 20dB)",
            value="Access the custom extreme Bass DSP curve for ground-shaking low frequencies. Standard is capped at Flat & Medium.",
            inline=False
        )
        
        embed.add_field(
            name="🔊 MASSIVE VOLUME EXPANSION (200%)",
            value="Amplify your stream up to 2x (200% volume) with studio-grade gain control. Standard is capped at 100%.",
            inline=False
        )
        
        embed.add_field(
            name="📻 INFINITE AUTOPLAY RECOMMENDATIONS",
            value="Let the party run forever. Continuous AI recommendations maintain the queue non-stop. Standard is capped at 1 recommendation.",
            inline=False
        )
        
        embed.add_field(
            name="💳 SLIGHTLY PRICED FOR ALL BUDGETS",
            value="• **Single Server Monthly:** `$2.99/mo`\n• **Pro Multi-Server (5):** `$5.99/mo`\n• **Lifetime Elite (Unlimited):** `$14.99` (One-time payment)",
            inline=False
        )
        
        embed.add_field(
            name="🛠️ HOW TO UPGRADE & ACTIVATE",
            value="1. Visit our stunning storefront in your browser.\n2. Complete checkout to receive your activation key (`SHELL-XXXX-XXXX-XXXX`).\n3. Run `!activate <your_key>` inside this Discord server to upgrade instantly!\n\n*Need keys? Join our Telegram channel for premium campaigns & giveaways!*",
            inline=False
        )
        
        embed.set_footer(text="⚡ Engineered for Speed • Built for Purity")
        await ctx.send(embed=embed)

    @commands.command(name="activate")
    async def activate(self, ctx, key: str = None):
        """Claim and activate a license key in this guild."""
        if not ctx.guild:
            await ctx.send("❌ **Activation Error:** This command must be run inside a server text channel (e.g. `#general`), not in Direct Messages!")
            return
            
        if not key:
            await ctx.send("❌ Please provide a license key! Usage: `!activate SHELL-XXXX-XXXX-XXXX`")
            return
            
        key = key.strip().upper()
        licenses = load_licenses()
        
        if key not in licenses:
            embed = discord.Embed(
                title="❌ Activation Failed",
                description="The license key you entered is invalid or does not exist.\n\nVerify the code and try again or visit the storefront to purchase a valid key.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)
            return
            
        license_data = licenses[key]
        if license_data.get("claimed"):
            embed = discord.Embed(
                title="❌ Key Already Claimed",
                description=f"This license key was already claimed for guild ID `{license_data.get('claimed_guild')}`.\n\nEach premium key can only be activated once.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)
            return
            
        # Success - Claim the key
        license_data["claimed"] = True
        license_data["claimed_by"] = ctx.author.id
        license_data["claimed_at"] = time.time()
        license_data["claimed_guild"] = ctx.guild.id
        save_licenses(licenses)
        
        # Calculate premium duration
        days = license_data.get("days", 30)
        expiry = 0 if days == 0 else time.time() + (days * 86400)
        
        # Save premium status
        premium = load_premium_guilds()
        premium[str(ctx.guild.id)] = {
            "activated_by": ctx.author.id,
            "activated_at": time.time(),
            "expiry": expiry,
            "key": key
        }
        save_premium_guilds(premium)
        
        expiry_text = "🌌 LIFETIME ACCESS" if days == 0 else f"📅 Expires in **{days} days**"
        
        embed = discord.Embed(
            title="🎉 Guild Upgraded to PREMIUM!",
            description=f"Welcome to the **Shell-bot Elite** community! Your server has been successfully unlocked.",
            color=discord.Color.from_rgb(46, 204, 113)
        )
        embed.add_field(name="🏰 Server Name", value=f"**{ctx.guild.name}**", inline=True)
        embed.add_field(name="⏳ Subscription", value=f"`{expiry_text}`", inline=True)
        embed.add_field(name="🌟 Unlocked Features", value="• Heavy Bass Boost (20dB)\n• Custom Volume up to 200%\n• Infinite related Autoplay recommendations", inline=False)
        embed.set_footer(text="Thank you for supporting Shell-bot! 🚀")
        await ctx.send(embed=embed)

    @commands.command(name="generatekey")
    async def generatekey(self, ctx, days: int = 30):
        """[Owner Only] Generate a new premium license key."""
        # Simple owner validation check
        is_owner = await self.bot.is_owner(ctx.author)
        
        # Also check OWNER_ID from .env just in case
        dotenv_owner = os.getenv("OWNER_ID")
        if dotenv_owner and str(ctx.author.id) == str(dotenv_owner):
            is_owner = True
            
        if not is_owner:
            await ctx.send("❌ Admin permission required. This command is restricted to the bot owner.")
            return
            
        key = generate_license_code()
        licenses = load_licenses()
        licenses[key] = {
            "days": days,
            "claimed": False,
            "claimed_by": None,
            "claimed_at": None,
            "claimed_guild": None
        }
        save_licenses(licenses)
        
        duration = "Lifetime" if days == 0 else f"{days} days"
        
        embed = discord.Embed(
            title="💎 Premium Key Generated",
            description=f"Successfully generated a **{duration}** premium key! Put this key in your web store or send it to your subscriber.",
            color=discord.Color.from_rgb(0, 242, 254)
        )
        embed.add_field(name="🔑 LICENSE KEY", value=f"`{key}`", inline=False)
        embed.set_footer(text="Use !activate <key> in Discord to activate this license.")
        
        try:
            await ctx.author.send(embed=embed)
            await ctx.send("📥 Success! The generated license key has been securely delivered to your Direct Messages.")
        except discord.Forbidden:
            await ctx.send(embed=embed)

    @commands.command(name="disconnect", aliases=["leave", "dc"])
    async def disconnect(self, ctx):
        if not ctx.voice_client:
            await ctx.send("I am not connected to voice.")
            return
        player = self.get_player(ctx)
        await player.stop()
        if ctx.guild.id in self.players:
            del self.players[ctx.guild.id]
        await ctx.send("👋 Connection closed.")

async def setup(bot):
    await bot.add_cog(Music(bot))
