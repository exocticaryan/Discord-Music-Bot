# ⚡ Studio-Grade High-Fidelity Music Streamer (Shell-bot)

An elite, high-performance, and visually stunning Discord music bot engineered for speed, audio purity, and live interaction. Designed specifically as a premium self-hosted product with resale-grade quality.

---

## 🚀 Elite Premium Features

### ⚡ Sub-0.2s Instant Search & Playback
- **Flat Search Querying**: Resolves searches in milliseconds using lightweight metadata extraction (`extract_flat`). Full stream resolving is handled smoothly in the background when the song plays.
- **Zero-Latency Search Caching**: Remembers previously loaded queries, delivering instant **0ms** cache-hit loading times for popular tracks.

### 📻 Dynamic Recommendation Autoplay
- When the active queue is empty, the bot automatically selects from the top 5 highly relevant **related recommendations** (`related_videos`) to maintain a continuous, active music stream.
- The embed dynamically displays a `📻 Autoplay (Recommended)` label, ceasing instantly once a new command is received.

### 🎛️ Tactile 6-Button Control Panel
A beautiful, responsive grid-based interactive button layout built directly into the Now Playing card:
- ⏸️ / ▶️ **Pause & Resume**: Seamless status toggles.
- ⏭️ **Next (Skip)**: Instantly skip to the next queued or autoplay track.
- 🚀 **Bass Boost Toggle**: Toggles on the fly between Flat, Medium (10dB), and Heavy (20dB) FFmpeg audio profiles.
- 🔉 / 🔊 **Volume Toggles**: Instantly adjust playback volume up or down by 10%.
- ⏹️ **Stop & Leave**: Gracefully close connection, clear active queues, and reset autoplay.

### 📊 Industrial Studio-Grade Embed Design
- **Animated Audio Equalizer**: Simulated live beat-synced visualizer waveforms (` ▃ ▅ █ ▆ ▅ ▃ `) that cycle dynamically every 5 seconds.
- **Visual Progress Knob**: Tactile slider bar showing elapsed and total times:
  `01:23 ───●─────────── 04:30`
- **Stream Telemetry**: Displays professional diagnostics (volume percentage, FFmpeg PCM active pipeline, and stream quality bitrates).

---

## 🛠️ Quick Installation Guide

### 1. Prerequisites
- **Python 3.8+**
- **FFmpeg** (Ensure it is added to your System's Path variables)

### 2. Dependency Setup
Clone or unzip the codebase, open your terminal inside the directory, and install:
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a file named `.env` in the root folder and add your Discord Bot Token:
```env
BOT_TOKEN=your_discord_bot_token_here
```

### 4. Boot Up the Bot
```bash
python bot.py
```

---

## ⚙️ Pristine, High-Performance Codebase
- **Ultra-Lightweight**: Entire bot cog, telemetry views, and caching engines are packed into under 500 lines of highly optimized, clean, and well-documented Python code.
- **Strict Anti-Video Filters**: Programmatically blocks cinematically long official music videos (preventing slow dialog intros) and live radio streams, prioritizing clean studio audio releases.
