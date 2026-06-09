#!/usr/bin/env python3
"""
⚡ Studio-Grade Music Bot - Telegram Channel Advertisement Tool
Highly-polished utility to automatically find your private Telegram channel ID
and broadcast beautiful, premium-designed promotional posts with graphics.
"""

import os
import sys
import argparse
import requests
from dotenv import load_dotenv

# Load env variables
DOTENV_PATH = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=DOTENV_PATH)

# Premium Ad Templates in Bulletproof HTML format
AD_STYLES = {
    1: {
        "name": "Visual Cyberpunk Theme",
        "description": "Bold, rich with modern emojis, highlighting features and audio visualizer aesthetics.",
        "text": (
            "⚡️ <b>STUDIO-GRADE MUSIC STREAMING HAS ARRIVED</b> ⚡️\n\n"
            "Say goodbye to slow, lagging music bots. Experience the ultimate high-fidelity Discord audio player engineered for sheer speed and audio purity. 🎧\n\n"
            "🔥 <b>ENGINEERED FEATS:</b>\n"
            "• 🚀 <b>Sub-0.2s Instant Playback:</b> Near-zero latency with flat search caching.\n"
            "• 🎛️ <b>Tactile Control Panel:</b> Interactive 6-button player card (Pause, Skip, Bass Boost, Vol+, Vol-, Stop).\n"
            "• 📻 <b>Smart Autoplay:</b> Never let the music die. Auto-resolves related tracks instantly when the queue ends.\n"
            "• 📊 <b>Live Visualizer:</b> Beautiful, live beat-synced visual waveforms directly in Discord.\n\n"
            "🎚️ <b>AUDIO PIPELINE SPECS:</b>\n"
            "• Custom FFmpeg studio filtering.\n"
            "• Real-time Bass-Boost (Flat ➜ Medium ➜ Heavy).\n"
            "• Programmatic anti-video/anti-dialog filters for clean audio releases.\n\n"
            "👉 <b>Experience Studio Audio Now:</b> <a href=\"https://t.me/+UqIDtTkCAaI3ZjNl\">Join Telegram Channel</a>"
        )
    },
    2: {
        "name": "Elite Tech Specs Theme",
        "description": "Audiophile and developer focused. Emphasizes latency metrics and engineering excellence.",
        "text": (
            "🔊 <b>THE ELITE MUSIC BOT: TECH & PERFORMANCE SPECS</b> 🔊\n\n"
            "For the audiophiles and developers who demand absolute peak performance and studio fidelity.\n\n"
            "📊 <b>PERFORMANCE METRICS:</b>\n"
            "• <b>Search Latency:</b> &lt; 200ms using asynchronous metadata extraction.\n"
            "• <b>Cache Hit Latency:</b> 0ms (Zero-latency query memory).\n"
            "• <b>EQ Profiles:</b> 3-tier active studio mapping (Flat, 10dB, 20dB on-the-fly).\n"
            "• <b>Equalizer Waveform:</b> Dynamic live-updating ASCII visualization.\n\n"
            "🛠️ <b>HOW IT WORKS:</b>\n"
            "The bot utilizes advanced asynchronous processing to stream directly with pristine audio pipelines, avoiding typical bottlenecks.\n\n"
            "👉 <b>Get setup & explore the channel:</b> <a href=\"https://t.me/+UqIDtTkCAaI3ZjNl\">Join Telegram Channel</a>"
        )
    },
    3: {
        "name": "Minimalist & Clean Theme",
        "description": "Short, punchy, conversion-optimized copy focusing on core benefits.",
        "text": (
            "🎵 <b>Studio-Grade Music. Zero Latency. Full Control.</b> 🎵\n\n"
            "Unleash the ultimate sound experience in your Discord server.\n\n"
            "🚀 <b>What makes it elite?</b>\n"
            "• Instant play (Sub-0.2s search)\n"
            "• Interactive 6-button control board\n"
            "• High-Fidelity Bass Booster\n"
            "• Infinite Autoplay Recommendations\n\n"
            "🔗 <b>Join our channel for details:</b> <a href=\"https://t.me/+UqIDtTkCAaI3ZjNl\">Join Telegram Channel</a>"
        )
    },
    4: {
        "name": "Premium Storefront Launch Theme",
        "description": "Announces the launch of the Web Storefront & Premium licensing system with pricing packages.",
        "text": (
            "💎 <b>SHELL-BOT PREMIUM STOREFRONT LAUNCHED</b> 💎\n\n"
            "Elevate your Discord server's soundscape with our ultra-performance <b>Premium Licensing Engine</b>! The wait is over. Experience elite audio features at unbeatable pricing. 🎧\n\n"
            "🌟 <b>EXCLUSIVE PREMIUM FEATURES:</b>\n"
            "• 🚀 <b>Elite Bass Boost (Heavy - 20dB):</b> Custom DSP curves for ground-shaking low frequencies.\n"
            "• 🔊 <b>Volume Amplification (200%):</b> Amplify your stream up to 2x with flat studio gain.\n"
            "• 📻 <b>Infinite Autoplay:</b> Let the party run forever with continuous smart recommendations.\n\n"
            "💳 <b>SLIGHTLY PRICED SUBSCRIPTIONS:</b>\n"
            "• 💎 <b>Basic Monthly:</b> $2.99/mo (Upgrade 1 Server)\n"
            "• 🚀 <b>Pro Monthly:</b> $5.99/mo (Upgrade 5 Servers)\n"
            "• 🔥 <b>Lifetime Elite:</b> $14.99 (Unlimited Servers, Lifetime updates!)\n\n"
            "🛠️ <b>HOW TO UPGRADE IN 3 STEPS:</b>\n"
            "1. Visit our stunning storefront in your browser.\n"
            "2. Complete checkout to get your activation key.\n"
            "3. Run <code>!activate &lt;your_key&gt;</code> in your Discord server!\n\n"
            "👉 <b>Explore our stunning web storefront & grab a key:</b> <a href=\"https://t.me/+UqIDtTkCAaI3ZjNl\">Visit Web Storefront</a>"
        )
    }
}

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_header(title):
    print("=" * 60)
    print(f" {title} ".center(60, "▒"))
    print("=" * 60)

def load_config():
    """Load configuration from environment variables."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    channel_id = os.getenv("TELEGRAM_CHANNEL_ID")
    return token, channel_id

def save_config(token, channel_id):
    """Write configuration back to .env file preserving existing values."""
    config_dict = {}
    lines = []
    
    # Read existing lines if file exists
    if os.path.exists(DOTENV_PATH):
        with open(DOTENV_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
    # Set our values
    token_written = False
    channel_written = False
    
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("TELEGRAM_BOT_TOKEN="):
            new_lines.append(f"TELEGRAM_BOT_TOKEN={token}\n")
            token_written = True
        elif stripped.startswith("TELEGRAM_CHANNEL_ID="):
            new_lines.append(f"TELEGRAM_CHANNEL_ID={channel_id}\n")
            channel_written = True
        else:
            new_lines.append(line)
            
    if not token_written:
        new_lines.append(f"TELEGRAM_BOT_TOKEN={token}\n")
    if not channel_written:
        new_lines.append(f"TELEGRAM_CHANNEL_ID={channel_id}\n")
        
    with open(DOTENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

def test_token(token):
    """Verify if the token is valid."""
    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get("ok"):
            return data["result"]["username"]
    except Exception as e:
        print(f"⚠️ Network error connecting to Telegram: {e}")
    return None

def find_channel_id(token):
    """Poll getUpdates to automatically resolve the channel ID."""
    print("\n🔍 Starting Channel ID Discovery...")
    print("------------------------------------------------------------")
    print("👉 ACTION REQUIRED:")
    print("1. Add your bot as an ADMINISTRATOR in your Telegram channel.")
    print("2. Ensure it has the permission to 'Post Messages'.")
    print("3. Write a test post in the channel (e.g., 'Hello bot!') to trigger an update.")
    print("------------------------------------------------------------")
    input("Press ENTER once you have done the steps above to look for updates...")
    
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if not data.get("ok"):
            print(f"❌ Error from Telegram: {data.get('description', 'Unknown error')}")
            return None
            
        updates = data.get("result", [])
        if not updates:
            print("⚠️ No updates found! Make sure you posted a NEW message after adding the bot.")
            return None
            
        found_chats = {}
        for update in updates:
            # Check for channel post
            if "channel_post" in update:
                chat = update["channel_post"]["chat"]
                found_chats[chat["id"]] = {
                    "title": chat.get("title", "Unnamed Channel"),
                    "type": chat.get("type", "channel")
                }
            # Check for standard message
            elif "message" in update:
                chat = update["message"]["chat"]
                found_chats[chat["id"]] = {
                    "title": chat.get("title", chat.get("username", "Private Chat")),
                    "type": chat.get("type", "chat")
                }
                
        if not found_chats:
            print("⚠️ Updates were found, but no channel or chat messages were identified.")
            return None
            
        print("\n🎉 SUCCESS! Found the following chats:")
        for idx, (chat_id, info) in enumerate(found_chats.items(), 1):
            print(f"  [{idx}] Title: '{info['title']}' | Type: {info['type']} | ID: {chat_id}")
            
        choice = input("\nSelect the chat number to save as your target channel (or 'c' to cancel): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(found_chats):
            selected_id = list(found_chats.keys())[int(choice) - 1]
            return str(selected_id)
            
    except Exception as e:
        print(f"❌ Failed to fetch updates: {e}")
    return None

def send_ad(token, channel_id, style_num):
    """Broadcasts the banner image and caption to the Telegram channel."""
    style = AD_STYLES.get(style_num)
    if not style:
        print("❌ Invalid style selection.")
        return False
        
    banner_path = os.path.join(os.path.dirname(__file__), "promo_banner.png")
    if not os.path.exists(banner_path):
        print(f"❌ Error: Cannot find 'promo_banner.png' in the root directory: {banner_path}")
        return False
        
    print(f"\n🚀 Sending '{style['name']}' to Channel ID: {channel_id}...")
    url = f"https://api.telegram.org/bot{token}/sendPhoto"
    
    try:
        with open(banner_path, "rb") as banner_file:
            payload = {
                "chat_id": channel_id,
                "caption": style["text"],
                "parse_mode": "HTML"
            }
            files = {
                "photo": banner_file
            }
            r = requests.post(url, data=payload, files=files, timeout=15)
            res = r.json()
            
            if res.get("ok"):
                print("🌟 Advertisement sent successfully! Check your channel.")
                return True
            else:
                print(f"❌ Telegram API Error: {res.get('description', 'Unknown error')}")
                if "chat not found" in res.get("description", "").lower():
                    print("💡 Tip: Verify the channel ID is correct and that the bot is an Administrator inside your channel.")
    except Exception as e:
        print(f"❌ Network or file error while broadcasting: {e}")
    return False

def run_interactive_mode():
    """Interactive text-based wizard flow."""
    clear_screen()
    print_header("Telegram Ad Campaign & Automation")
    
    token, channel_id = load_config()
    bot_username = None
    
    # 1. Check or verify Bot Token
    if token:
        print(f"✓ Loaded token from .env: {token[:10]}...{token[-5:] if len(token) > 15 else ''}")
        bot_username = test_token(token)
        if bot_username:
            print(f"✓ Valid Bot Connection: @{bot_username}")
        else:
            print("⚠️ Loaded token is invalid or inactive. Let's configure a new one.")
            token = None
            
    if not token:
        print("\n🔧 Step 1: Configure Telegram Bot Token")
        print("To proceed, you need to get a bot token from @BotFather on Telegram.")
        token = input("👉 Enter your Telegram Bot Token: ").strip()
        if not token:
            print("❌ Token cannot be empty. Exiting.")
            sys.exit(1)
            
        bot_username = test_token(token)
        if not bot_username:
            print("❌ Invalid token! Connection failed. Please check your token and try again.")
            sys.exit(1)
        print(f"🎉 Success! Bot connected: @{bot_username}")
        save_config(token, channel_id or "")
        
    # 2. Check or discover Channel ID
    if channel_id:
        print(f"✓ Loaded target Channel ID from .env: {channel_id}")
    else:
        print("\n🔧 Step 2: Resolve Target Channel ID")
        print("Your private channel ID is needed (typically starting with -100).")
        option = input("Would you like to run the Automatic Discovery Tool? (y/n): ").strip().lower()
        if option == 'y':
            discovered_id = find_channel_id(token)
            if discovered_id:
                channel_id = discovered_id
                save_config(token, channel_id)
                print(f"✓ Channel ID saved: {channel_id}")
            else:
                print("⚠️ Discovery tool could not find your channel.")
                
        if not channel_id:
            channel_id = input("\nEnter your Telegram Channel ID manually (e.g., -100123456789): ").strip()
            if not channel_id:
                print("❌ Channel ID cannot be empty. Exiting.")
                sys.exit(1)
            save_config(token, channel_id)
            print(f"✓ Saved Channel ID: {channel_id}")

    # 3. Main Menu
    while True:
        print("\n" + "=" * 60)
        print("⚡ MAIN MENU ⚡".center(60))
        print("=" * 60)
        print(f"Bot Active: @{bot_username} | Target Channel: {channel_id}")
        print("-" * 60)
        print("1) Preview Ad Copies in terminal")
        print("2) Broadcast Ad copy to Telegram Channel")
        print("3) Re-run Automatic Channel ID Finder")
        print("4) Configure new Bot Token / Channel ID")
        print("q) Quit utility")
        
        choice = input("\n👉 Select an option: ").strip()
        
        if choice == "1":
            clear_screen()
            print_header("Ad Copy Templates Preview")
            for num, style in AD_STYLES.items():
                print(f"\n[{num}] {style['name']}")
                print(f"Description: {style['description']}")
                print("-" * 50)
                # Strip HTML tags just for cleaner terminal preview
                clean_text = style['text'].replace("<b>", "").replace("</b>", "").replace("<i>", "").replace("</i>", "").replace("<code>", "`").replace("</code>", "`").replace("<a href=\"", "").replace("\">Join Telegram Channel</a>", "")
                print(clean_text)
                print("-" * 50)
            input("\nPress ENTER to return to the main menu...")
            clear_screen()
            
        elif choice == "2":
            clear_screen()
            print_header("Broadcast to Telegram Channel")
            print("Select an Ad Style to publish:")
            for num, style in AD_STYLES.items():
                print(f"  {num}) {style['name']} - {style['description']}")
            style_choice = input("\n👉 Choose style number (or 'c' to cancel): ").strip()
            if style_choice.isdigit() and int(style_choice) in AD_STYLES:
                send_ad(token, channel_id, int(style_choice))
            else:
                print("Cancelled or invalid selection.")
            input("\nPress ENTER to return to the main menu...")
            clear_screen()
            
        elif choice == "3":
            discovered_id = find_channel_id(token)
            if discovered_id:
                channel_id = discovered_id
                save_config(token, channel_id)
                print(f"✓ Saved Channel ID: {channel_id}")
            input("\nPress ENTER to return to the main menu...")
            clear_screen()
            
        elif choice == "4":
            print("\nUpdating credentials...")
            new_tok = input(f"New Token [Press Enter to keep current]: ").strip()
            new_chan = input(f"New Channel ID [Press Enter to keep current]: ").strip()
            if new_tok:
                token = new_tok
                bot_username = test_token(token) or "unknown"
            if new_chan:
                channel_id = new_chan
            save_config(token, channel_id)
            print("✓ Settings updated and saved!")
            input("\nPress ENTER to return to the main menu...")
            clear_screen()
            
        elif choice.lower() == "q":
            print("\nGoodbye! Happy advertising! 🚀")
            break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Broadcaster tool for Discord Music Bot ad campaigns.")
    parser.add_argument("--token", help="Telegram Bot Token")
    parser.add_argument("--channel", help="Telegram Channel ID")
    parser.add_argument("--style", type=int, choices=[1, 2, 3, 4], help="Ad Copy style number (1-4)")
    parser.add_argument("--find-id", action="store_true", help="Launch the channel ID finder utility")
    
    args = parser.parse_args()
    
    # If explicit CLI arguments are provided, bypass interactive mode
    if args.token or args.channel or args.style or args.find_id:
        tok = args.token or os.getenv("TELEGRAM_BOT_TOKEN")
        chan = args.channel or os.getenv("TELEGRAM_CHANNEL_ID")
        
        if not tok:
            print("❌ Error: Missing Telegram Bot Token. Use --token or set TELEGRAM_BOT_TOKEN in .env")
            sys.exit(1)
            
        if args.find_id:
            discovered = find_channel_id(tok)
            if discovered:
                print(f"\n✓ Found channel ID: {discovered}")
                save = input("Would you like to save this ID to .env? (y/n): ").strip().lower()
                if save == 'y':
                    save_config(tok, discovered)
                    print("✓ Saved configuration!")
            sys.exit(0)
            
        if not chan:
            print("❌ Error: Missing Channel ID. Use --channel or set TELEGRAM_CHANNEL_ID in .env")
            sys.exit(1)
            
        if args.style:
            success = send_ad(tok, chan, args.style)
            sys.exit(0 if success else 1)
        else:
            print("❌ Error: Please specify a style number with --style [1, 2, 3, 4] to send an ad via CLI.")
            sys.exit(1)
    else:
        # Launch Interactive Wizard
        try:
            run_interactive_mode()
        except KeyboardInterrupt:
            print("\n\nProcess interrupted. Goodbye!")
            sys.exit(0)
