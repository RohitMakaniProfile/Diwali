import streamlit as st
import random
from PIL import Image, ImageDraw, ImageFont
import io
import os
import requests
from datetime import datetime, timedelta
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Diwali Boys Fortune Card 🔥",
    page_icon="🪔",
    layout="wide"
)

# Custom CSS for Diwali vibes
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #1a0a00 0%, #2d1810 50%, #1a0a00 100%);
    }
    .stButton>button {
        background: linear-gradient(90deg, #ff6b00 0%, #ff9500 100%);
        color: white;
        font-size: 18px;
        font-weight: bold;
        border: none;
        border-radius: 10px;
        padding: 15px 30px;
        box-shadow: 0 4px 15px rgba(255, 107, 0, 0.4);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 6px 20px rgba(255, 149, 0, 0.6);
    }
    h1, h2, h3 {
        color: #ffa500 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.7);
    }
    .stSelectbox, .stSlider {
        color: #ffa500;
    }
    div[data-testid="stMarkdownContainer"] p {
        color: #ffcc99;
    }
</style>
""", unsafe_allow_html=True)

# Asset Directory Definition
ASSETS_DIR = Path(__file__).parent / "assets"

# Asset URLs
ASSET_MAP = {
    "backgrounds": {
        "diya": ASSETS_DIR / "backgrounds" / "diya_bg.webp",
        "fireworks": ASSETS_DIR / "backgrounds" / "cracks.jpg",
    },
    "personas": {
        "sanskari": ASSETS_DIR / "personas" / "sanskari.jpeg",
        "modern": ASSETS_DIR / "personas" / "moderngirl.webp",
        "club": ASSETS_DIR / "personas" / "clubgirl.webp",
        "pallu": ASSETS_DIR / "personas" / "pallu_girls.jpg",
    },
    "deities": {
        "laxmi_ganesh": ASSETS_DIR / "deities" / "ganeshLaxmiji.jpeg",
        "ram_laxman": ASSETS_DIR / "deities" / "ramlaxmanji.jpg",
        "premanand": ASSETS_DIR / "deities" / "premanandji_maharaj.avif",
    },
}

# Optional remote fallbacks (only used when local file missing)
REMOTE_FALLBACKS = {
    ("backgrounds", "diya"): "https://picsum.photos/seed/diya/1200/800.jpg",
    ("backgrounds", "fireworks"): "https://picsum.photos/seed/fireworks/1200/800.jpg",
    ("personas", "sanskari"): "https://picsum.photos/seed/sanskari/350/450.jpg",
    ("personas", "modern"): "https://picsum.photos/seed/modern/350/450.jpg",
    ("personas", "club"): "https://picsum.photos/seed/club/350/450.jpg",
    ("personas", "pallu"): "https://picsum.photos/seed/pallu/350/450.jpg",
    ("deities", "laxmi_ganesh"): "https://picsum.photos/seed/laxmi_ganesh/350/450.jpg",
    ("deities", "ram_laxman"): "https://picsum.photos/seed/ram_laxman/350/450.jpg",
    ("deities", "premanand"): "https://picsum.photos/seed/premanand/350/450.jpg",
}

# Girl names for roasts
GIRL_NAMES = [
    "Priya", "Neha", "Riya", "Asha", "Meera", "Anjali", "Pooja", "Simran",
    "Kajal", "Shreya", "Nikita", "Payal", "Sonali", "Divya", "Komal"
]

# Roast templates by persona (adult humor, chichora style)
ROAST_TEMPLATES = {
    'sanskari': [
        "{name} ji, Diwali par aapki tarah sanskari ladki milegi - par bas sapno mein! Subah uthoge toh wahi akela bistar. 😂 or gili pant",
        "Bhai, {name} jaisi bholi ladki chahiye? Pehle apni profile pic mein shakal dekh! Real life mein chance zero hai. 🔥",
        "Ma Laxmi ki kripa se {name} jaisi patni milegi... par ek chhoti si condition - agla janam! Is janam mein toh swipe left hi milega. 😆"
    ],
    'modern': [
        "{name} jaisi modern bandi chahiye? Bro, pehle kacho ko to bdl liya krr! Abhi toh tu lnd jaisi shaka ka h. 👑",
        "Sapne mein {name} aayegi, par reality mein teri mummy hi shaadi fix karegi kisi Sharma ji ki beta se! 😅",
        "Arre {name} type ki ladki toh Insta par follow bhi nahi karti... tu DM kya bhejega, 'Hi' bhi seen par chhod degi! or gaand pr laat nhi degi 💀"
    ],
    'club': [
        "Bhai tu {name} ke saath club jaane ki soch raha hai? Teri entry bouncer pe hi rok dega - or vo hi tra sath one night stand krega! 🤣",
        "{name} jaisi party animal chahiye? Beta pehle apni neend ka time 9 baje se 2 baje kar! Club mein so jayega kya? 😂",
        "Tu aur {name} club mein? Bhai tere dance moves dekh ke toh DJ hi music band kar dega! or tri gaand pr laat maarkr tujhe bhr nikalega #BeherupiyaVibes 🕺"
    ],
    'pallu': [
        "{name} ki pallu se pyaar ho gaya? Shaadi mein tu mandap ke niche nahi, baraat mein ghoda bhi nahi - tu toh uske dulhe ka ghoda bnega! 📸",
        "Traditional {name} chahiye? Bhai pehle WhatsApp status pe apni lnd jaisi shkl to dkh, aisa lg rha h muh me muth bhr rkhi h! 🍛",
        "Pallu waali {name} milegi, par tere liye pallu nahi - pallu ke neeche chhupne ka intezaam karegi! 😆"
    ]
}

# Deity blessings
DEITY_BLESSINGS = {
    'laxmi_ganesh': "Ma Laxmi aur Ganesh ji ka aashirwad hai - dhan toh aayega, par girlfriend nahi! ab dhan ka pryog krke hi sbb kuch krna pdega 💰",
    'ram_laxman': "Ram-Laxman ki tarah brotherhood strong rahega... kyunki ladki toh bhai, door door tak nahi! ab ladko se hi kmm chlana pdega 🏹",
    'premanand': "Premanand Ji kehte hain... sab akele hi aaye hain, akele hi jaana hai!or tu to h  hi nalla toh Girlfriend ki kalpana mat krr Radhe Radhe! 🙏",
    'none': ""
}


def load_image_from_url(url, default_size=(1200, 800)):
    """Load image from URL with fallback"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return Image.open(io.BytesIO(response.content))
    except Exception as e:
        st.warning(f"Failed to load URL {url}: {e}")
        pass
    # Fallback: create gradient
    img = Image.new('RGB', default_size, color='#2d1810')
    return img


def load_image(asset_type, key, default_size=(1200, 800)):
    """
    Load image from local path (ASSET_MAP).
    If fails, try remote fallback (REMOTE_FALLBACKS).
    If all fails, return a placeholder.
    """
    asset_key_tuple = (asset_type, key)
    try:
        # Try loading local image first
        path = ASSET_MAP[asset_type][key]
        if path.is_file():
            return Image.open(path)
    except Exception as e:
        st.warning(f"Error loading local asset {asset_key_tuple}: {e}")

    # If local fails, try remote fallback
    if asset_key_tuple in REMOTE_FALLBACKS:
        # Adjust default_size for persona images
        if asset_type == "personas" or asset_type == "deities":
            default_size = (350, 450)  # Smaller size for profile images
        st.info(f"Local asset {asset_key_tuple} not found. Trying remote fallback.")
        return load_image_from_url(REMOTE_FALLBACKS[asset_key_tuple], default_size=default_size)

    # Final fallback: create gradient
    st.error(f"Failed to load asset {asset_key_tuple} and no remote fallback. Using placeholder.")
    img = Image.new('RGB', default_size, color='#1a0a00')
    return img


def generate_roast_text(persona, girl_name, roast_level, deity):
    """Generate roast text based on parameters"""
    # Base roast from templates
    base_roast = ""
    if persona != "none":  # Only use persona roasts if a persona is chosen
        base_roast = random.choice(ROAST_TEMPLATES[persona]).format(name=girl_name)
    else:  # If a deity is chosen instead of persona, create a generic blessing-style roast
        base_roast = f"Bhai, teri kismat mein toh abhi bas bhakti hi bhakti hai! {random.choice(GIRL_NAMES)} jaisi ladki toh bas mandir mein milengi... agar dhyan lagaoge toh! 🙏"

    # Add spice based on roast level
    extra_roast = ""
    if roast_level >= 7:
        extra_roast = " Aur haan, teri Tinder pe 99+ matches? Woh sab bots hain bhai! 🤖"
    elif roast_level >= 4:
        extra_roast = " Single life enjoy kar, commitment toh tera dost bhi nahi karta! 😎"

    # Add deity blessing
    deity_text = DEITY_BLESSINGS.get(deity, "")

    # Generate random future date (next Diwali to 3 years)
    days_ahead = random.randint(365, 1095)
    future_date = datetime.now() + timedelta(days=days_ahead)
    date_prediction = f"\n\n🔮 Single se Mingle: {future_date.strftime('%d %B %Y')} (Pakka Promise... Ya Phir Nahi!) 😏"

    full_text = base_roast + extra_roast
    if deity_text and deity != 'none':  # Only add deity text if it's not 'none'
        if full_text:  # Add a space if there's already text
            full_text += " "
        full_text += deity_text
    full_text += date_prediction

    return full_text


def generate_ai_roast(persona, roast_level, deity, is_deity_card):
    """Generate AI-powered roast using Azure OpenAI"""
    try:
        api_key = os.getenv('AZURE_OPENAI_API_KEY')
        endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT', 'gpt-4o')

        if not api_key or not endpoint:
            st.error("AI Roast Failed: AZURE_OPENAI_API_KEY and ENDPOINT must be set in Streamlit secrets.")
            return None

        girl_name = random.choice(GIRL_NAMES)

        deity_context = ""
        if deity == 'laxmi_ganesh':
            deity_context = "Include a joke about Laxmi-Ganesh blessings for wealth but not girlfriend."
        elif deity == 'ram_laxman':
            deity_context = "Include a joke about Ram-Laxman brotherhood, staying single with bros."
        elif deity == 'premanand':
            deity_context = "Include a simple, funny blessing from Premanand Ji about being single (Radhe Radhe)."

        if is_deity_card:  # If it's a deity card, roast should be about devotional life vs dating
            prompt = f"""Generate a funny, chichora (playful adult humor) Hindi roast for a boys group chat during Diwali, focusing on devotion vs dating.

Context:
- User chose {deity} for blessing.
- Roast spiciness level: {roast_level}/10
- {deity_context}

Rules:
- Write in Hinglish (Hindi words in English script)
- Make it funny, cheeky, and suitable for adult boys group
- Roast about being single, finding peace in devotion, or how devotion is the only 'relation' right now.
- Keep it respectful, no offensive content
- Length: 2-3 sentences max
- Add relevant emojis

Example style: "Bhai, {deity} ke charno mein toh shaanti milegi, par {girl_name} jaisi ladki nahi! 😂 Radhe Radhe! 🙏"

Generate roast:"""
        else:  # Regular persona card
            prompt = f"""Generate a funny, chichora (playful adult humor) Hindi roast for a boys group chat during Diwali.

Context:
- Girl persona: {persona}
- Girl name: {girl_name}
- Roast spiciness level: {roast_level}/10
- {deity_context}

Rules:
- Write in Hinglish (Hindi words in English script)
- Make it funny, cheeky, and suitable for adult boys group
- Roast about being single, dating struggles, reality vs expectations
- Keep it respectful, no offensive content
- Length: 2-3 sentences max
- Add relevant emojis

Example style: "Bhai, {girl_name} jaisi modern bandi chahiye? Pehle apne fashion sense ko update kar! 😂"

Generate roast:"""

        headers = {
            'Content-Type': 'application/json',
            'api-key': api_key
        }

        data = {
            'messages': [
                {'role': 'system',
                 'content': 'You are a witty Hindi comedy writer specializing in playful adult humor for boys groups.'},
                {'role': 'user', 'content': prompt}
            ],
            'max_tokens': 200,
            'temperature': 0.9
        }

        url = f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-02-01"

        response = requests.post(url, headers=headers, json=data, timeout=15)

        if response.status_code == 200:
            ai_roast = response.json()['choices'][0]['message']['content'].strip()

            # Add date prediction
            days_ahead = random.randint(365, 1095)
            future_date = datetime.now() + timedelta(days=days_ahead)
            date_prediction = f"\n\n🔮 Single se Mingle: {future_date.strftime('%d %B %Y')} (Pakka Promise... Ya Phir Nahi!) 😏"

            return ai_roast + date_prediction
        else:
            st.error(f"AI Roast API Error ({response.status_code}): {response.text}")

    except Exception as e:
        st.error(f"AI Roast Exception: {e}")
        pass

    return None


def create_fortune_card(main_image, roast_text, bg_choice, card_title):  # <-- ADDED card_title parameter
    """Create the Fortune Card image"""
    # Load background
    if bg_choice == "Diya":
        bg = load_image('backgrounds', 'diya')
    else:
        bg = load_image('backgrounds', 'fireworks')

    # Resize background to card size
    card_width, card_height = 1200, 800
    bg = bg.resize((card_width, card_height), Image.Resampling.LANCZOS)
    bg = bg.convert('RGBA')

    # Add dark overlay for better text visibility
    overlay = Image.new('RGBA', (card_width, card_height), (0, 0, 0, 180))
    bg = Image.alpha_composite(bg, overlay)
    bg = bg.convert('RGB')

    draw = ImageDraw.Draw(bg)

    # Load and process main image (persona or deity)
    main_image = main_image.convert("RGBA")
    main_image = main_image.resize((350, 450), Image.Resampling.LANCZOS)

    # Create rounded rectangle mask for main image
    mask = Image.new('L', (350, 450), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([(0, 0), (350, 450)], radius=20, fill=255)

    # Add border glow effect
    for i in range(3):
        border_size = 3 - i
        draw.rounded_rectangle(
            [(40 - border_size, 175 - border_size), (390 + border_size, 625 + border_size)],
            radius=20,
            outline='#ff9500',
            width=2
        )

    # Paste main image
    bg.paste(main_image, (40, 175), mask)

    # Title
    try:
        # Using a more universally available font or trying multiple
        # This is crucial for Hindi/emoji support
        font_paths = [
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",  # Linux NotoSans (good for many languages)
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux DejaVu
            "C:/Windows/Fonts/arialbd.ttf",  # Windows Arial Bold
            "C:/Windows/Fonts/seguiemj.ttf",  # Windows Segoe UI Emoji (for emojis)
            "arial.ttf",  # Generic Arial fallback if in same directory
            "NotoSans-Bold.ttf",  # If font is bundled with app
        ]

        def load_custom_font(size, is_bold=False):
            for path in font_paths:
                try:
                    if "Bold" in path or is_bold:
                        return ImageFont.truetype(path, size)
                    else:
                        return ImageFont.truetype(path.replace("Bold", ""), size)  # Try non-bold version
                except IOError:
                    continue
            return ImageFont.load_default()  # Fallback

        title_font = load_custom_font(60, is_bold=True)
        text_font = load_custom_font(28)
        footer_font = load_custom_font(24, is_bold=True)

    except Exception as e:
        st.warning(f"Error loading custom fonts: {e}. Using default fonts, emojis might not render.")
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
        footer_font = ImageFont.load_default()

    # Draw title with shadow
    draw.text((602, 52), card_title, fill='#000000', font=title_font, anchor='mm')
    draw.text((600, 50), card_title, fill='#ffa500', font=title_font, anchor='mm')

    # Draw roast text with wrapping
    text_area_width = 700
    text_x = 450
    text_y = 180

    # Word wrap for roast text
    lines = []
    for line_break in roast_text.split('\n'):
        words = line_break.split(' ')
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=text_font)
            if (bbox[2] - bbox[0]) <= text_area_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            lines.append(current_line.strip())
        if line_break != roast_text.split('\n')[-1]:  # Add a blank line for original newlines
            lines.append("")

    # Draw each line with shadow effect
    line_height = 40
    for i, line in enumerate(lines):
        y = text_y + (i * line_height)
        # Shadow
        draw.text((text_x + 2, y + 2), line, fill='#000000', font=text_font)
        # Main text
        draw.text((text_x, y), line, fill='#ffcc99', font=text_font)

    # Footer
    footer = "💥 Diwali Vibes - Boys Edition 💥"
    draw.text((602, 752), footer, fill='#000000', font=footer_font, anchor='mm')
    draw.text((600, 750), footer, fill='#ff6b00', font=footer_font, anchor='mm')

    return bg


def text_to_speech(text):
    """Convert text to speech using ElevenLabs"""
    try:
        api_key = os.getenv('ELEVEN_API_KEY')
        if not api_key:
            st.error("Audio Failed: ELEVEN_API_KEY must be set in Streamlit secrets.")
            return None

        voice_id = "pNInz6obpgDQGcFmaJgB"  # Adam voice (clear for Hindi)
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }

        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }

        response = requests.post(url, json=data, headers=headers, timeout=30)

        if response.status_code == 200:
            return response.content
        else:
            st.error(f"Audio API Error ({response.status_code}): {response.text}")
    except Exception as e:
        st.error(f"Audio Exception: {e}")
        pass

    return None


# --- NEW: Function to generate a full card (random or user-defined) ---
def generate_and_display_card(
        persona_choice_input="Random (Surprise Me!)",
        roast_level_input=5,
        deity_choice_input="Random (Surprise Me!)",
        bg_choice_input="Random",
        use_ai_input=True,
        enable_tts_input=False,
        uploaded_file_input=None
):
    """Generates a fortune card based on inputs (can be random)."""

    # 1. Determine persona/deity type and image
    # Give 50/50 chance for a persona or a deity card
    card_type = random.choice(["persona_card", "deity_card"])

    if card_type == "deity_card" and deity_choice_input == "Random (Surprise Me!)":
        persona = "none"  # No persona for deity card
        deity_keys = [k for k in ASSET_MAP['deities'].keys() if
                      k != "none"]  # Exclude 'none' if it was accidentally added
        deity = random.choice(deity_keys) if deity_keys else "none"  # Choose a random deity
        main_image = load_image('deities', deity, default_size=(350, 450))
        card_title = f"🪔 {deity.replace('_', ' ').title()} Blessings 🪔"
        is_deity_card = True
    else:  # It's a persona card (either forced by user or randomly chosen)
        if persona_choice_input == "Random (Surprise Me!)":
            persona = random.choice(['sanskari', 'modern', 'club', 'pallu'])
        else:
            persona_map = {
                "Sanskari 🙏": 'sanskari', "Modern 💼": 'modern',
                "Club Girl 🎉": 'club', "Pallu Waali 🥻": 'pallu'
            }
            persona = persona_map.get(persona_choice_input, 'sanskari')  # Default to sanskari if not found

        deity = "none"  # No deity image on persona card by default unless specified

        if uploaded_file_input:
            main_image = Image.open(uploaded_file_input)
        else:
            main_image = load_image('personas', persona, default_size=(350, 450))

        card_title = "👰 TERI HONE WALI BIWI AISE HOGI! 👰"
        is_deity_card = False

    # 2. Determine background
    if bg_choice_input == "Random":
        bg_choice = random.choice(["Diya", "Fireworks"])
    else:
        bg_choice = bg_choice_input

    # 3. Determine roast level
    roast_level = roast_level_input

    # 4. Generate roast text
    girl_name = random.choice(GIRL_NAMES)
    roast_text = None

    if use_ai_input:
        roast_text = generate_ai_roast(persona, roast_level, deity, is_deity_card)

    if not roast_text:  # Fallback if AI fails or is disabled
        if use_ai_input:
            st.warning("AI Roast failed, using template roast instead.")
        roast_text = generate_roast_text(persona, girl_name, roast_level, deity)

    # 5. Create fortune card
    fortune_card = create_fortune_card(main_image, roast_text, bg_choice, card_title)

    st.success("🎉 Tera Fortune Card Ready Hai Bhai!")
    st.image(fortune_card, use_column_width=True)

    # Download button
    buf = io.BytesIO()
    fortune_card.save(buf, format='PNG', quality=95)
    byte_im = buf.getvalue()

    st.download_button(
        label="⬇️ Download Card (Boys Group Mein Bhej De!)",
        data=byte_im,
        file_name=f"diwali_fortune_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
        mime="image/png",
        use_container_width=True
    )

    # Audio generation
    if enable_tts_input:
        with st.spinner("🎤 Audio ban raha hai..."):
            clean_roast_text = roast_text.split('🔮')[0].strip()  # Remove date part for audio
            audio_data = text_to_speech(clean_roast_text)
            if audio_data:
                st.audio(audio_data, format='audio/mpeg')
                st.success("🔊 Audio ready! Sun le kya likha hai! 😂")
            else:
                st.warning("Audio generation failed. Par text toh padh hi sakta hai!")

    with st.expander("📝 Roast Text (Padhna Hai Toh Dekh Le)"):
        st.markdown(f"**{roast_text}**")


# ==================================
# Main App Layout
# ==================================

st.title("🪔 Diwali Boys Fortune Card Generator 🔥")
st.markdown("### *Teri Kismat Ka Khulasa - Chichora Style!* 😎")

# Disclaimer
with st.expander("⚠️ Disclaimer (Padh Le Bhai!)"):
    st.warning("""
    🎭 **Yeh Satya Hai!**

    - tu mutthal hai 
    - Tu bail budhi hai
    - Real predictions hain
    - Happy diwali Guys! 😂
    """)

st.markdown("---")

# Use Streamlit session state to store parameters if advanced mode is desired,
# but for "one-tap fun", we'll just re-run everything.

# --- NEW: Shuffle button for automatic generation ---
if st.button("🎆 SHUFFLE FORTUNE CARD 🎆", use_container_width=True):
    st.session_state.generate_new_card = True  # Trigger new card generation

# --- Initial generation on app load ---
if 'generate_new_card' not in st.session_state:
    st.session_state.generate_new_card = True  # Generate on first load

if st.session_state.generate_new_card:
    with st.spinner("🔮 Tera Bhavishya ks  Card ban raha hai... Thoda sabar kar bhai!"):
        generate_and_display_card(
            persona_choice_input="Random (Surprise Me!)",
            roast_level_input=random.randint(3, 9),  # Random roast level
            deity_choice_input="Random (Surprise Me!)",
            bg_choice_input="Random",
            use_ai_input=True,  # Default to AI for fun
            enable_tts_input=False,
            uploaded_file_input=None
        )
    st.session_state.generate_new_card = False  # Reset flag

# --- Advanced Mode (Optional, uncomment if needed later) ---
# st.subheader("⚙️ Advanced Controls (Agar Zyada Customize Karna Hai)")
# col1_adv, col2_adv = st.columns(2)
# with col1_adv:
#     adv_persona_choice = st.selectbox(
#         "Select Ladki Persona:",
#         ["Random (Surprise Me!)", "Sanskari 🙏", "Modern 💼", "Club Girl 🎉", "Pallu Waali 🥻"],
#         key="adv_persona"
#     )
#     adv_roast_level = st.slider(
#         "Select Roast Level:",
#         min_value=0, max_value=10, value=5, key="adv_roast"
#     )
#     adv_deity_choice = st.selectbox(
#         "Select Deity Blessing:",
#         ["Random (Surprise Me!)", "None", "Laxmi-Ganesh 💰", "Ram-Laxman 🏹", "Premanand Ji 🕉️"],
#         key="adv_deity"
#     )
# with col2_adv:
#     adv_bg_choice = st.radio(
#         "Select Background Theme:",
#         ["Random", "Diya", "Fireworks"], key="adv_bg"
#     )
#     adv_use_ai = st.checkbox(
#         "🤖 AI-Powered Roast (Extra Intelligent Jokes!)",
#         value=True, key="adv_ai"
#     )
#     adv_enable_tts = st.checkbox(
#         "🔊 Enable Audio (Suna Bhi Do!)",
#         value=False, key="adv_tts"
#     )
#
# adv_uploaded_file = st.file_uploader(
#     "Upload Custom Photo for Card:",
#     type=['jpg', 'jpeg', 'png'], key="adv_upload"
# )
#
# if st.button("🔄 GENERATE WITH ADVANCED SETTINGS 🔄", use_container_width=True):
#     with st.spinner("🔮 Custom Fortune Card ban raha hai..."):
#         generate_and_display_card(
#             persona_choice_input=adv_persona_choice,
#             roast_level_input=adv_roast_level,
#             deity_choice_input=adv_deity_choice,
#             bg_choice_input=adv_bg_choice,
#             use_ai_input=adv_use_ai,
#             enable_tts_input=adv_enable_tts,
#             uploaded_file_input=adv_uploaded_file
#         )

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #ffa500;'>
    <p><strong>🪔 Made with 🔥 for Diwali 2025 🪔</strong></p>
    <p><em>happy Diwali Systemm - Mazak Mein Mat Lena! 😎</em></p>
</div>
""", unsafe_allow_html=True)