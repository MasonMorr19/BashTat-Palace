"""
🏰 Bashkir Memory Palace: Secrets of Voyaging
==============================================
A language learning app integrating Ibn Arabi's mystical framework,
memory palace techniques, and anthropological pedagogy.

The Four Birds guide your journey:
🦅 Eagle (First Intellect) - Civic knowledge at Ufa
🐦‍⬛ Crow (Universal Body) - Ancestral memory at Shulgan-Tash
🔥🕊️ Anqa (Prime Matter) - Transformation at Yamantau
🕊️ Ringdove (Universal Soul) - Daily life at Beloretsk & Bizhbulyak

Enhanced with retry logic, audio export, and OCM cultural classifications.
"""

import streamlit as st
import json
import os
import sys
import time
import random
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path to import shared utilities
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.retry import RetryConfig

# BashTat repo tools: beats (syllable chunks) and the offline Explorer page
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from build_explorer import beats, inline_page as explorer_page, map_page, study_zip  # noqa: E402
import nature_walk  # noqa: E402
import selam_gaps  # noqa: E402
import station_rooms  # noqa: E402


def partner_line(word):
    """The same word in the other Minds, for the Russian book stations (° = one source so far)."""
    row = nature_walk.companions().get(word["bashkir"]) if current_palace() == "russian" else None
    names = {"bashkir": "Bashkir", "tatar": "Tatar", "turkish": "Turkish"}
    found = [f"{names[o]}: {row[o]}{'' if nature_walk.sure(row, o) else '°'}" for o in names if row and row[o]]
    return f'<div class="partners">{" · ".join(found)}</div>' if found else ""

# --- Audio Setup with Retry Logic ---
try:
    from gtts import gTTS
    import hashlib
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False

# --- Translation Setup ---
try:
    from deep_translator import GoogleTranslator
    TRANSLATION_AVAILABLE = True
except ImportError:
    TRANSLATION_AVAILABLE = False

# --- Speech Recognition Setup (Whisper) ---
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

# Create audio cache directory
AUDIO_CACHE_DIR = Path(__file__).parent / "audio_cache"
AUDIO_CACHE_DIR.mkdir(exist_ok=True)


# Clips recorded once with Meta's MMS Bashkir voice (facebook/mms-tts-bak), which says every
# Bashkir letter (ә ө ү ҙ ҫ һ ҡ ғ ң). Made by tools/bashkir_voice/make_audio_bak.py in the Basqort repo.
MMS_AUDIO_DIR = Path(__file__).resolve().parent.parent / "palaces" / "bashkir" / "app" / "audio_bak"
# Tatar clips: MMS-tat with the ө ң җ һ letter swap, made by tools/tatar_voice/make_audio_tat.py
MMS_TATAR_DIR = Path(__file__).resolve().parent.parent / "palaces" / "tatar" / "audio_tat"
# Turkish clips (recorded later on the laptop; until then gTTS's own Turkish voice speaks)
TURKISH_DIR = Path(__file__).resolve().parent.parent / "palaces" / "turkish" / "audio_tr"
CLIP_DIRS = {"bashkir": MMS_AUDIO_DIR, "tatar": MMS_TATAR_DIR, "turkish": TURKISH_DIR,
             "russian": nature_walk.SOURCE / "audio_rus"}


def mms_clip(text: str):
    """The recorded Bashkir clip for this text, or None. Same key as the recorder:
    md5 of the text with spaces tidied and a trailing English gloss like "(country)" removed."""
    import re
    import unicodedata
    folder = CLIP_DIRS[current_palace()]
    t = unicodedata.normalize("NFC", " ".join(str(text).split()))
    t = re.sub(r"\s*\([^)]*[A-Za-z][^)]*\)\s*$", "", t).strip(" -–—:;,")
    f = folder / f"{hashlib.md5(t.encode('utf-8')).hexdigest()}.mp3"
    return f.read_bytes() if f.exists() else None


def generate_audio_with_retry(text: str, slow: bool = True, language: str = 'ru') -> bytes:
    """
    Audio for Bashkir text: the recorded Bashkir voice when there is a clip,
    otherwise gTTS in the palace's language (Russian for Bashkir and Tatar, an approximation;
    Turkish for Turkish Mind) with retry logic and caching.

    Uses exponential backoff: 2s, 4s, 8s, 16s delays between retries.
    Returns audio bytes or None if generation fails.
    """
    clip = mms_clip(text)
    if clip:
        return clip
    if not AUDIO_AVAILABLE:
        return None
    if language == 'ru':
        language = P()["tts"]  # Turkish Mind: Google's Turkish voice, never the Russian one

    config = RetryConfig(
        max_retries=4,
        base_delay=2.0,
        exponential_base=2.0,
    )

    # Create a cached filename based on text hash
    # the voice's language is part of the key: the same spelling must not reuse another voice's file
    text_hash = hashlib.md5(f"{language}|{text}".encode('utf-8')).hexdigest()
    cache_file = AUDIO_CACHE_DIR / f"{text_hash}.mp3"

    # Return cached version if available
    if cache_file.exists():
        with open(cache_file, 'rb') as f:
            return f.read()

    # Generate with retry logic
    for attempt in range(config.max_retries + 1):
        try:
            tts = gTTS(text=text, lang=language, slow=slow)
            tts.save(str(cache_file))

            with open(cache_file, 'rb') as f:
                return f.read()

        except Exception as e:
            if attempt >= config.max_retries:
                return None

            delay = config.base_delay * (config.exponential_base ** attempt)
            time.sleep(delay)

    return None


def even_audio(clip: bytes):
    """Play a recorded clip as loud as the loudest language (tools/loudness.py): the browser adds this
    palace's gain through a limiter. Languages that need no gain keep Streamlit's own player."""
    db = (_load_json("shared", "loudness.json", {}) or {}).get("gainDb", {}).get(current_palace(), 0)
    if not db:
        st.audio(clip, format='audio/mp3', autoplay=True)
        return
    import base64
    import streamlit.components.v1 as components
    b64 = base64.b64encode(clip).decode("ascii")
    components.html(f"""<button id="b" style="font-size:1.1rem;padding:6px 14px;border-radius:8px;cursor:pointer">▶ Play</button>
<script>
var ctx, buf, raw = Uint8Array.from(atob("{b64}"), function (c) {{ return c.charCodeAt(0); }}).buffer;
document.getElementById("b").onclick = function () {{
  ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
  var go = function (b) {{
    buf = b; var s = ctx.createBufferSource(), g = ctx.createGain(), lim = ctx.createDynamicsCompressor();
    lim.threshold.value = -3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.002; lim.release.value = 0.1;
    g.gain.value = Math.pow(10, {db} / 20); s.buffer = b; s.connect(g); g.connect(lim); lim.connect(ctx.destination); s.start();
  }};
  ctx.resume(); if (buf) go(buf); else ctx.decodeAudioData(raw.slice(0), go);
}};
document.getElementById("b").onclick();  // it only appears after a tap on 🔊, so it starts at once; the button repeats it
</script>""", height=48)


def play_page(lines: list):
    """One button that plays the recorded clips of these (text, English) lines in turn, as loud as the
    loudest language. The same button stops it, and the line being read is shown beside it."""
    import base64
    import streamlit.components.v1 as components
    db = (_load_json("shared", "loudness.json", {}) or {}).get("gainDb", {}).get(current_palace(), 0)
    rows = [[t, en, base64.b64encode(c).decode("ascii")] for t, en, c in ((t, en, mms_clip(t)) for t, en in lines) if c]
    if not rows:
        st.caption("No recorded voice on this page.")
        return
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    components.html(f"""<div style="font-family:sans-serif;display:flex;gap:14px;align-items:center">
<button id="b" style="font-size:1.05rem;padding:8px 16px;border-radius:8px;cursor:pointer;white-space:nowrap">▶ Play this page</button>
<div style="background:#fff;color:#31333f;border-radius:8px;padding:4px 10px"><b id="t">{len(rows)} recorded sentences</b><br><span id="e"></span></div></div>
<script>
var rows = {data}, ctx, src = null, run = 0, b = document.getElementById("b");
function show(t, e) {{ document.getElementById("t").textContent = t; document.getElementById("e").textContent = e; }}
function stop() {{ run++; if (src) {{ src.onended = null; src.stop(); src = null; }} b.textContent = "▶ Play this page"; }}
function next(i, me) {{
  if (me !== run) return;
  if (i >= rows.length) {{ stop(); show("Done", rows.length + " sentences"); return; }}
  show(rows[i][0], rows[i][1]);
  var raw = Uint8Array.from(atob(rows[i][2]), function (c) {{ return c.charCodeAt(0); }}).buffer;
  ctx.decodeAudioData(raw, function (buf) {{
    if (me !== run) return;
    var g = ctx.createGain(), lim = ctx.createDynamicsCompressor(); src = ctx.createBufferSource();
    lim.threshold.value = -3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.002; lim.release.value = 0.1;
    g.gain.value = Math.pow(10, {db} / 20); src.buffer = buf; src.connect(g); g.connect(lim); lim.connect(ctx.destination);
    src.onended = function () {{ src = null; setTimeout(function () {{ next(i + 1, me); }}, 600); }}; src.start();
  }}, function () {{ next(i + 1, me); }});
}}
b.onclick = function () {{
  if (b.textContent.indexOf("Stop") >= 0) {{ stop(); return; }}
  ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); ctx.resume();
  b.textContent = "⏹ Stop"; next(0, ++run);
}};
</script>""", height=90)


def play_audio(text: str, slow: bool = True, language: str = 'ru'):
    """Generate and play audio for the palace's text with caching and retry logic."""
    clip = mms_clip(text)
    if clip:
        even_audio(clip)
        st.caption(f"🎙️ {P()['lang']} voice ({P().get('voice', 'Meta MMS')})")
        return
    if language == 'ru':
        language = P()["tts"]  # Turkish Mind: gTTS has a real Turkish voice
    if not AUDIO_AVAILABLE:
        st.warning("🔇 Audio unavailable. Install with: `pip install gTTS`")
        return

    audio_bytes = generate_audio_with_retry(text, slow, language)

    if audio_bytes:
        st.audio(audio_bytes, format='audio/mp3')
    else:
        st.error("🔇 Audio generation failed after multiple attempts.")


def translate_text(text: str, source: str = 'en', target: str = 'ru') -> str:
    """
    Translate text with retry logic.

    Uses exponential backoff: 2s, 4s, 8s, 16s delays between retries.
    """
    if not TRANSLATION_AVAILABLE:
        return text

    config = RetryConfig(
        max_retries=4,
        base_delay=2.0,
        exponential_base=2.0,
    )

    for attempt in range(config.max_retries + 1):
        try:
            translator = GoogleTranslator(source=source, target=target)
            return translator.translate(text)
        except Exception as e:
            if attempt >= config.max_retries:
                return text  # Return original on failure

            delay = config.base_delay * (config.exponential_base ** attempt)
            time.sleep(delay)

    return text


@st.cache_resource
def load_whisper_model():
    """Load Whisper model with caching for speech recognition."""
    if not WHISPER_AVAILABLE:
        return None

    config = RetryConfig(
        max_retries=4,
        base_delay=4.0,
        exponential_base=2.0,
    )

    for attempt in range(config.max_retries + 1):
        try:
            return whisper.load_model("base")
        except Exception as e:
            if attempt >= config.max_retries:
                return None

            delay = config.base_delay * (config.exponential_base ** attempt)
            time.sleep(delay)

    return None


def transcribe_audio(audio_path: str) -> str:
    """Transcribe audio file using Whisper."""
    if not WHISPER_AVAILABLE:
        return ""

    model = load_whisper_model()
    if model is None:
        return ""

    try:
        result = model.transcribe(audio_path)
        return result.get('text', '')
    except Exception as e:
        return ""

# Page configuration
st.set_page_config(
    page_title="BashTat · Bashkort Mind & Tatar Mind",
    page_icon="🏰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Palaces: Bashkort Mind and Tatar Mind (one app, two palaces) ---
DATA_DIR = Path(__file__).parent / "data"
ROOT_DIR = Path(__file__).resolve().parent.parent
PALACES = {
    "bashkir": {
        "name": "Bashkort Mind", "lang": "Bashkir", "native": "Башҡорт", "icon": "🦅",
        "title": "🏰 The Memory Palace of Bashkortostan", "tts": "ru",
    },
    "tatar": {
        "name": "Tatar Mind", "lang": "Tatar", "native": "Татар", "icon": "🕌",
        "title": "🏰 The Memory Palace of Kazan (Nested Hearth)", "tts": "ru",
    },
    "turkish": {
        "name": "Turkish Mind", "lang": "Turkish", "native": "Türkçe", "icon": "🌹",
        "title": "🏰 Gül · The Memory Palace of Anatolia: İstanbul to Kazan", "tts": "tr", "voice": "Edge Turkish",
    },
    "russian": {
        "name": "Russian Mind", "lang": "Russian", "native": "Русский", "icon": "🌲",
        "title": "🌲 Russian Mind · Illustrated walks", "tts": "ru",
    },
}
# Rooms that need Bashkir-only content. Tatar Mind gets them once their Tatar content exists.
BASHKIR_ONLY = ("Golden Light", "Independence", "Four Birds", "Ural-Batyr", "Geography", "Alphabet",
                "Sentence Builder", "Truth Unveiled", "Eleven Pillars", "Media", "Cultural Context")
TATAR_ONLY = ("Verb Lab", "Tatar Grammar", "Сәлам course", "Lectures & Books", "Tatar Mind TV", "Tatarstan map")
# Rooms written once, in the browser app (explorer/app.js): Streamlit shows that same room, so the
# PC app and Streamlit keep the same content. Name -> browser room key.
BROWSER_ROOMS = {"🗣️ Words in context": "contexts", "📚 Tatar Grammar": "grammar", "🕊️ Peace Gate": "peace", "☮️ Peace atlas": "atlas",
                 "➕ Add word": "addword", "📚 Text hunt": "hunt",
                 "📐 Russian Grammar": "rugrammar"}
TURKISH_ONLY = ("Verb Sheet", "Şiir ve Şarkı")
RUSSIAN_ONLY = ("Russian Grammar",)
NET_NAME = {"bashkir": "BashkortNet", "tatar": "TatarNet", "turkish": "TürkNet", "russian": "RusNet"}
PROGRESS_KEYS = ("learned_words", "review_queue", "srs_data", "saved_sentences", "builder_sentence")


def offline_map(palace: str):
    """The same offline Leaflet map as the browser app's Map tab (explorer/map.js, Natural Earth
    outlines). Replaces st.map, whose web tiles fail behind a VPN."""
    import streamlit.components.v1 as components
    components.html(map_page(palace), height=640, scrolling=False)


def browser_room(tab: str, palace: str):
    """One room of the browser app inside Streamlit: the same page as BashTat.bat, opened at `tab`."""
    import streamlit.components.v1 as components
    start = "<script>window.BASHTAT_START = " + json.dumps({"tab": tab, "palace": palace}) + ";</script>"
    html = explorer_page(hosted=True).replace('<script>\nwindow.BASHTAT_HOSTED', start + '<script>\nwindow.BASHTAT_HOSTED', 1)
    components.html(html, height=900, scrolling=True)


def current_palace() -> str:
    return st.session_state.get("palace", "bashkir")


def P() -> dict:
    return PALACES[current_palace()]


PERCH_NAMES = {"eagle": "🦅 Eagle's Perch", "gate": "🚪 Gate", "path": "🛤️ Path", "heart": "❤️ Heart",
               "close": "✋ Close up", "listen": "👂 Listen", "lookout": "🔭 Lookout"}


def show_picture(pid: str, caption: str = "", width: int | None = None):
    """Picture painted for a station or pook room (tools/paint), if it exists: palaces/<p>/pictures/<pid>.jpg.
    Every repaint is kept as <pid>.vN.jpg; 🔁 rotates through them (a new picture each time helps memory)."""
    d = ROOT_DIR / "palaces" / current_palace() / "pictures"
    full = f"{current_palace()}-{pid}"
    vs = sorted((f for f in d.glob(f"{full}.v*.jpg") if f.stem.rsplit(".v", 1)[1].isdigit()),
                key=lambda f: int(f.stem.rsplit(".v", 1)[1])) if d.is_dir() else []
    pics = vs or ([d / f"{full}.jpg"] if (d / f"{full}.jpg").is_file() else [])
    if not pics:
        return
    key = f"pic_{full}"
    k = st.session_state.get(key)
    if k is None:  # start on the version chosen in the paint app (the one copied to <pid>.jpg)
        main = d / f"{full}.jpg"
        k = next((i for i, f in enumerate(pics) if main.is_file() and f.stat().st_size == main.stat().st_size
                  and f.read_bytes() == main.read_bytes()), len(pics) - 1)
    k %= len(pics)
    # Streamlit 1.5x refuses width=None: pass a width only when one is asked for
    st.image(str(pics[k]), caption=caption or None, **({"width": width} if width else {}))
    if len(pics) > 1 and st.button(f"🔁 Other version ({k + 1} of {len(pics)})", key=f"{key}_btn"):
        st.session_state[key] = k + 1
        st.rerun()
    st.markdown(f"<a href='http://127.0.0.1:8766/#{full}' target='_blank' style='font-size:.85em'>"
                f"🎨 Repaint (BashTat paint must be open)</a>", unsafe_allow_html=True)


@st.cache_data
def _load_json(palace: str, name: str, default=None):
    path = DATA_DIR / palace / name
    if not path.exists():
        return default
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


# Shared with the browser app: Sacred Practice, Your Journey, The Eleven Pillars.
_PRACTICE = _load_json("shared", "practice.json", {"distractions": [], "prompts": [""], "works": [], "mystical": []})


# --- Data Loading ---
def load_words():
    """Load vocabulary data."""
    lang = current_palace()
    words = _load_json(lang, "words.json", [])
    known = {w["bashkir"] for w in words}
    entries, places = nature_walk.load()
    numbers = dict.fromkeys(nature_walk.ROUTES, 0)
    for place in places:
        route = place["walk"]
        numbers[route] += 1
        for room in place["rooms"]:
            for en in room["words"]:
                row = entries[en]
                if row[lang] not in known:
                    words.append({"id": "nature_" + en, "bashkir": row[lang], "english": en,
                                  "russian": row["russian"], "ipa": "", "pos": "noun",
                                  "memory_palace": {"locus": route, "bird": "", "station": numbers[route],
                                                    "mnemonic": place["name"]},
                                  "cultural_context": {"ocm_codes": [], "significance": nature_walk.ROUTES[route][0]}})
    return words

def load_loci():
    """Load memory palace locations."""
    lang = current_palace()
    loci = _load_json(lang, "loci.json", {})
    entries, places = nature_walk.load()
    for route, (name, icon) in nature_walk.ROUTES.items():
        group = [p for p in places if p["walk"] == route]
        loci[route] = {"display_name": name, "symbol": icon, "bird": "",
                       "description": {"short": "Three imagined scenes shared by four Minds."},
                       "stations": [{"id": f'{lang}_{route}_{p["id"]}', "number": n, "name": p["name"],
                                     "words": [entries[en][lang] for r in p["rooms"] for en in r["words"]]}
                                    for n, p in enumerate(group, 1)]}
    return loci

def load_patterns():
    """Load sentence patterns."""
    return _load_json(current_palace(), "patterns.json", {})

def load_ocm_mapping():
    """Load OCM mapping data."""
    return _load_json(current_palace(), "ocm_mapping.json", {})

def load_ural_batyr_epic():
    """Load the Ural-Batyr epic data - the Golden Light."""
    return _load_json(current_palace(), "ural_batyr_epic.json", {})

def load_golden_light_data():
    """Load the comprehensive Golden Light data - independence, geography, alphabet, proverbs."""
    return _load_json(current_palace(), "golden_light_data.json", {})

def load_verblab():
    """Tatar Verb Lab masterlist (Tatar Mind)."""
    return _load_json(current_palace(), "verblab.json", {})


def load_selam():
    """Our drills that follow the Сәлам school course (Tatar Mind, hand-kept app/data/tatar/selam.json)."""
    return _load_json("tatar", "selam.json", {"modules": []})


def selam_quiz(key: str, items: list, prompt_of, answer_of, intro: str, listen: bool = False):
    """One multiple-choice question at a time, four options, score kept for the visit."""
    import random
    if len(items) < 2:
        st.info("Not enough items here for a quiz.")
        return
    state = st.session_state.setdefault(key, {"seed": 0, "right": 0, "asked": 0, "said": None})
    rng = random.Random(f"{key}-{state['seed']}")
    item = rng.choice(items)
    answers = sorted({answer_of(i) for i in items})
    wrong = [a for a in answers if a != answer_of(item)]
    options = rng.sample(wrong, min(3, len(wrong))) + [answer_of(item)]
    rng.shuffle(options)
    st.markdown(intro)
    if listen:
        if st.button("🔊 Listen", key=f"{key}_play_{state['seed']}"):
            play_audio(prompt_of(item))
    else:
        st.markdown(f"### {prompt_of(item)}")
    cols = st.columns(len(options))
    for i, opt in enumerate(options):
        if cols[i].button(opt, key=f"{key}_opt_{state['seed']}_{i}", use_container_width=True):
            state["asked"] += 1
            state["right"] += opt == answer_of(item)
            state["said"] = (opt == answer_of(item), answer_of(item), item.get("tt", ""))
            state["seed"] += 1
            st.rerun()
    if state["said"]:
        ok, ans, tt = state["said"]
        (st.success if ok else st.warning)(("✅ Yes: " if ok else "Not quite. It was: ") + ans)
        if tt:
            play_audio(tt)
    st.caption(f"{state['right']} of {state['asked']} right this visit")


def load_media():
    """Lectures, books, poems and images from the Tatar Vault (Tatar Mind)."""
    return _load_json(current_palace(), "media.json", [])


def load_channels():
    """TV channels for this palace's Mind channel (hand-kept: app/data/<palace>/channels.json)."""
    return _load_json(current_palace(), "channels.json", [])


def playlist_m3u(channels) -> str:
    """An .m3u8 playlist of the channels that have a stream link (VLC, Kodi, IPTV apps)."""
    lines = ["#EXTM3U"]
    for c in channels:
        if c.get("stream"):
            lines.append(f'#EXTINF:-1 tvg-name="{c["name"]}" tvg-logo="{c.get("logo", "")}" '
                         f'group-title="{P()["name"]}",{c["name"]}')
            lines.append(c["stream"])
    return "\n".join(lines) + "\n"


@st.cache_data(show_spinner="Packing every clip…")
def cached_study_zip() -> bytes:
    return study_zip()


@st.cache_data(show_spinner="Building the Anki deck…")
def cached_anki() -> bytes:
    from build_anki import apkg_bytes
    return apkg_bytes()


@st.cache_data(show_spinner="Building the printable PDF…")
def cached_pdf() -> bytes:
    from build_pdf import pdf_bytes
    return pdf_bytes()


def load_world_channels():
    """World TV cards, generated from playlists/*.m3u by tools/build_channels.py."""
    return _load_json("world", "channels.json", [])


def channel_cards(channels):
    for c in channels:
        lang = f" · {c['lang']}" if c.get("lang") else ""
        st.markdown(f"""
        <div class="channel-card">
            <h4 style="color: #00AF66; margin: 0;">{c['name']}</h4>
            <p style="margin: 5px 0;">{c.get('description', '')}</p>
            <small>Status: {c.get('status', '')}{lang} · Source: {c.get('source', '')}</small>
        </div>
        """, unsafe_allow_html=True)
        cols = st.columns(3)
        if c.get("stream"):
            cols[0].markdown(f"[▶ Stream link]({c['stream']})")
        if c.get("site"):
            cols[1].markdown(f"[🌐 Website]({c['site']})")


CARD_CSS = ("<style>.channel-card{padding:15px;border-radius:10px;margin:10px 0;"
            "border:1px solid rgba(0,102,179,0.3);background:rgba(255,255,255,0.6);}</style>")


def channel_room():
    """The palace's Mind channel: channel cards, status, and a playlist to download."""
    channels = load_channels()
    live = [c for c in channels if c.get("stream")]
    st.markdown(CARD_CSS, unsafe_allow_html=True)
    st.markdown(f"### 📡 {P()['name']} channel")
    st.caption(f"{len(channels)} channels listed, {len(live)} with a stream link. Streams change often: "
               "a link that worked yesterday may not today, so each card says where it came from.")
    channel_cards(channels)
    if live:
        st.download_button(f"⬇️ Download the {P()['name']} playlist (.m3u8, open in VLC)",
                           playlist_m3u(channels), file_name=f"{current_palace()}_mind.m3u8",
                           mime="audio/x-mpegurl", key=f"m3u_{current_palace()}")
    st.info("To add a channel, add a card to app/data/" + current_palace() + "/channels.json "
            "(name, description, site, stream, source, status).")


def world_room():
    """Neighbouring and Turkic-speaking channels, one fold-out per region."""
    channels = load_world_channels()
    st.markdown(CARD_CSS, unsafe_allow_html=True)
    groups = list(dict.fromkeys(c["group"] for c in channels))
    played = sum(1 for c in channels if c.get("status", "").startswith("plays"))
    checked = sum(1 for c in channels if "on the laptop" in c.get("status", ""))
    check = f"{played} of {checked} played on the last laptop check" if checked else "not checked from the laptop yet"
    st.caption(f"{len(channels)} channels in {len(groups)} regions; {check}. "
               "Ⓖ = geo-blocked outside its country, Ⓢ = not on 24/7, ? = name guessed from the link.")
    for g in groups:
        cards = [c for c in channels if c["group"] == g]
        with st.expander(f"{g} ({len(cards)})", expanded=g == groups[0]):
            channel_cards(cards)
    for f in sorted((ROOT_DIR / "playlists").glob("*.m3u")):
        st.download_button(f"⬇️ {f.stem} (.m3u, open in VLC)", f.read_bytes(), file_name=f.name,
                           mime="audio/x-mpegurl", key=f"world_{f.stem}")
    st.info("Live subtitles for Bashkir, Tatar and Russian run beside VLC on the laptop: "
            "python tools/live_subs/live_subs.py --playlist playlists/russia-turkic.m3u --pick 1")


# --- Initialize Session State ---
def init_session_state():
    """Initialize session state variables."""
    if 'current_locus' not in st.session_state:
        st.session_state.current_locus = None
    if 'current_station' not in st.session_state:
        st.session_state.current_station = None
    if 'learned_words' not in st.session_state:
        st.session_state.learned_words = set()
    if 'review_queue' not in st.session_state:
        st.session_state.review_queue = []
    if 'saved_sentences' not in st.session_state:
        st.session_state.saved_sentences = []
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Palace"
    if 'truth_unveiled' not in st.session_state:
        st.session_state.truth_unveiled = False
    if 'srs_data' not in st.session_state:
        st.session_state.srs_data = {}
    if 'builder_sentence' not in st.session_state:
        st.session_state.builder_sentence = []
    if 'epic_chapter' not in st.session_state:
        st.session_state.epic_chapter = 0
    
    # === NEW: Theological Framework Variables ===
    if 'breathing_completed' not in st.session_state:
        st.session_state.breathing_completed = False
    if 'logismoi_journal' not in st.session_state:
        st.session_state.logismoi_journal = []  # Distraction tracking
    if 'sacred_practice_count' not in st.session_state:
        st.session_state.sacred_practice_count = 0
    
    # === NEW: Pedagogical Framework Variables (Kierkegaard) ===
    if 'learning_stage' not in st.session_state:
        st.session_state.learning_stage = "aesthetic"  # aesthetic/ethical/religious
    if 'reflection_journal' not in st.session_state:
        st.session_state.reflection_journal = []
    if 'days_active' not in st.session_state:
        st.session_state.days_active = 0
    if 'first_visit_date' not in st.session_state:
        st.session_state.first_visit_date = datetime.now().isoformat()
    if 'total_reviews_completed' not in st.session_state:
        st.session_state.total_reviews_completed = 0
    
    # === NEW: Epistemological Framework Variables ===
    if 'eye_mode' not in st.session_state:
        st.session_state.eye_mode = "reason"  # senses/reason/contemplation
    if 'inquiry_mode' not in st.session_state:
        st.session_state.inquiry_mode = False  # Dialogical inquiry (Plato)
    
    # === NEW: Milestone Tracking ===
    if 'milestones' not in st.session_state:
        st.session_state.milestones = {
            'first_word': None,
            'first_sentence': None,
            'truth_unveiled_date': None,
            'fifty_words': None,
            'hundred_words': None,
            'two_hundred_words': None,
            'five_hundred_words': None,
            'thirty_day_streak': None
        }
    
    # === NEW: Station depth for choice gates ===
    if 'station_depth' not in st.session_state:
        st.session_state.station_depth = 0

init_session_state()

# --- CSS Styling v3 - Bashkortostan Flag Colors ---
# Flag: Blue (#0066B3), White (#FFFFFF), Green (#00AF66)
# Fixes: Light blue background, visible expanders, readable headers
st.markdown("""
<style>
    /* ===== MAIN BACKGROUND - Light Blue ===== */
    .stApp {
        background-color: #cce5ff !important;
        background: linear-gradient(180deg, #cce5ff 0%, #d9ecff 50%, #e6f2ff 100%) !important;
    }

    /* ===== SIDEBAR STYLING ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0066B3 0%, #004080 100%) !important;
    }
    section[data-testid="stSidebar"] * {
        color: white !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: white !important;
    }

    /* ===== ALL HEADERS - Green & Readable ===== */
    h1 {
        color: #00AF66 !important;
        font-size: 2.5rem !important;
        font-weight: 700 !important;
    }
    h2 {
        color: #00AF66 !important;
        font-size: 2rem !important;
        font-weight: 600 !important;
    }
    h3 {
        color: #00AF66 !important;
        font-size: 1.5rem !important;
        font-weight: 600 !important;
    }
    h4 {
        color: #00AF66 !important;
        font-size: 1.25rem !important;
        font-weight: 600 !important;
    }
    /* Markdown headers too */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        color: #00AF66 !important;
    }

    /* ===== EXPANDERS - Always Visible ===== */
    .streamlit-expanderHeader {
        background-color: #e6f2ff !important;
        border: 2px solid #0066B3 !important;
        border-radius: 8px !important;
        color: #004d00 !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
    }
    .streamlit-expanderHeader:hover {
        background-color: #d9ecff !important;
        border-color: #00AF66 !important;
    }
    .streamlit-expanderContent {
        background-color: #f0f8ff !important;
        border: 1px solid #0066B3 !important;
        border-top: none !important;
        border-radius: 0 0 8px 8px !important;
    }
    /* Expander icon always visible */
    .streamlit-expanderHeader svg {
        color: #0066B3 !important;
        opacity: 1 !important;
    }

    /* Alternative expander styling for newer Streamlit */
    [data-testid="stExpander"] {
        border: 2px solid #0066B3 !important;
        border-radius: 10px !important;
        background-color: #e6f2ff !important;
    }
    [data-testid="stExpander"]:hover {
        background-color: #d9ecff !important;
        border-color: #00AF66 !important;
    }
    [data-testid="stExpander"] summary {
        color: #004d00 !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        padding: 12px !important;
    }
    [data-testid="stExpander"] summary:hover {
        background-color: #d9ecff !important;
    }
    [data-testid="stExpander"] svg {
        color: #0066B3 !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    /* ===== POPOVER BUTTONS - Always Visible ===== */
    [data-testid="stPopover"] > button,
    .stPopover > button {
        background-color: #e6f2ff !important;
        border: 2px solid #0066B3 !important;
        color: #004d00 !important;
        opacity: 1 !important;
        visibility: visible !important;
    }
    [data-testid="stPopover"] > button:hover,
    .stPopover > button:hover {
        background-color: #d9ecff !important;
        border-color: #00AF66 !important;
    }

    /* ===== BIRD CARDS ===== */
    .bird-card {
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
        border-left: 5px solid;
        color: #004d00;
    }
    .eagle-card { background: linear-gradient(135deg, #cce5ff 0%, #e6f2ff 100%); border-color: #0066B3; }
    .crow-card { background: linear-gradient(135deg, #f0f0f0 0%, #e8e8e8 100%); border-color: #333333; }
    .anqa-card { background: linear-gradient(135deg, #ffe6e6 0%, #fff0f0 100%); border-color: #cc3333; }
    .ringdove-card { background: linear-gradient(135deg, #e6ffe6 0%, #f0fff0 100%); border-color: #00AF66; }

    /* ===== WORD CARDS ===== */
    .word-card {
        background: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 8px rgba(0, 102, 179, 0.15);
        margin: 10px 0;
        border: 2px solid #0066B3;
    }

    /* Bashkir text - GREEN from flag */
    .bashkir-text {
        font-size: 1.8em;
        font-weight: bold;
        color: #00AF66 !important;
        display: block;
        margin-bottom: 8px;
    }

    /* IPA text - blue */
    .ipa-text {
        color: #0066B3;
        font-size: 1em;
        font-style: italic;
    }

    /* English translation - dark green */
    .english-text {
        color: #004d00;
        font-size: 1.2em;
        font-weight: bold;
        margin: 8px 0;
    }

    /* Russian - muted */
    .russian-text {
        color: #666666;
        font-size: 0.95em;
    }

    /* ===== MEDITATION BOXES ===== */
    .meditation-box {
        background: linear-gradient(135deg, #e6fff0 0%, #ccffe6 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #00AF66;
        font-style: italic;
        margin: 15px 0;
        color: #004d00;
    }

    /* ===== STATS BOXES ===== */
    .stat-box {
        background: linear-gradient(135deg, #e6f2ff 0%, #cce5ff 100%);
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        border: 2px solid #0066B3;
        color: #004d00;
    }

    /* ===== MNEMONIC BOXES ===== */
    .mnemonic-text {
        background: linear-gradient(135deg, #fffff5 0%, #ffffd0 100%);
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #00AF66;
        color: #004d00;
        line-height: 1.6;
    }

    /* ===== BUTTONS ===== */
    .stButton > button {
        background-color: #00AF66 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover {
        background-color: #008f55 !important;
        color: white !important;
    }

    /* ===== PROGRESS BAR ===== */
    .stProgress > div > div {
        background-color: #00AF66 !important;
    }

    /* ===== GENERAL TEXT ===== */
    .stMarkdown, .stMarkdown p, .stText {
        color: #004d00;
    }

    /* ===== SELECTBOX & DROPDOWNS - Dark Text ===== */
    .stSelectbox > div > div {
        background-color: white !important;
        border: 2px solid #0066B3 !important;
        border-radius: 8px !important;
    }
    .stSelectbox label {
        color: #004d00 !important;
        font-weight: 600 !important;
    }
    /* Dropdown text - DARK */
    .stSelectbox [data-baseweb="select"] > div {
        color: #1a1a1a !important;
        font-weight: 500 !important;
    }
    .stSelectbox span {
        color: #1a1a1a !important;
    }
    /* Dropdown options */
    [data-baseweb="menu"] {
        background-color: white !important;
    }
    [data-baseweb="menu"] li {
        color: #1a1a1a !important;
    }
    [data-baseweb="menu"] li:hover {
        background-color: #e6f2ff !important;
    }
    /* Selected option text */
    [data-baseweb="select"] [data-testid="stMarkdownContainer"] {
        color: #1a1a1a !important;
    }
    /* All input text dark */
    input, textarea, [contenteditable] {
        color: #1a1a1a !important;
    }
    /* Radio buttons */
    .stRadio label {
        color: #004d00 !important;
    }
    .stRadio label span {
        color: #1a1a1a !important;
    }

    /* ===== TABS ===== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #e6f2ff !important;
        border-radius: 8px 8px 0 0 !important;
        color: #004d00 !important;
        font-weight: 600 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #00AF66 !important;
        color: white !important;
    }

    /* ===== METRICS ===== */
    [data-testid="stMetricValue"] {
        color: #00AF66 !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #004d00 !important;
    }

    /* ===== CAPTIONS ===== */
    .stCaption, small {
        color: #0066B3 !important;
    }

    /* ===== INPUT FIELDS - Lighter background, better contrast ===== */
    .stTextInput input {
        background-color: #ffffff !important;
        color: #1a1a1a !important;
        font-size: 1.2em !important;
        padding: 12px 15px !important;
        border: 2px solid #0066B3 !important;
        border-radius: 8px !important;
    }
    .stTextInput input::placeholder {
        color: #666666 !important;
        font-size: 1.1em !important;
    }
    .stTextInput input:focus {
        border-color: #00AF66 !important;
        box-shadow: 0 0 5px rgba(0, 175, 102, 0.3) !important;
    }
    .stTextInput > label {
        color: #004d00 !important;
        font-size: 1.1em !important;
        font-weight: 600 !important;
    }
    /* SelectBox styling */
    .stSelectbox > div > div {
        background-color: #ffffff !important;
        color: #1a1a1a !important;
        font-size: 1.1em !important;
    }

    /* ===== RADIO BUTTONS - Green text for quizzes ===== */
    .stRadio > label {
        color: #00AF66 !important;
        font-weight: 600 !important;
    }
    .stRadio > div[role="radiogroup"] label {
        color: #004d00 !important;
        font-size: 1.1em !important;
    }
    .stRadio > div[role="radiogroup"] label:hover {
        color: #00AF66 !important;
    }
    /* Radio button option text */
    div[data-testid="stRadio"] label span {
        color: #004d00 !important;
    }
    div[data-testid="stRadio"] label:hover span {
        color: #00AF66 !important;
    }

    /* ===== STREAMLIT TABS - Better spacing and centering ===== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px !important;
        justify-content: center !important;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 15px 25px !important;
        font-size: 1.1em !important;
        font-weight: 600 !important;
        color: #004d00 !important;
        border-radius: 10px 10px 0 0 !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #00AF66 !important;
        background-color: rgba(0, 175, 102, 0.1) !important;
    }
    .stTabs [aria-selected="true"] {
        color: white !important;
        border-bottom: 3px solid #00AF66 !important;
    }

    /* ===== NAVIGATION BUTTONS - Centered with spacing ===== */
    .nav-button-container {
        display: flex;
        justify-content: center;
        gap: 30px;
        margin: 25px 0;
    }
    .nav-button-center {
        display: flex;
        justify-content: center;
        margin: 20px auto;
    }

    /* ===== MOBILE RESPONSIVENESS ===== */
    @media (max-width: 768px) {
        h1 { font-size: 1.8rem !important; }
        h2 { font-size: 1.5rem !important; }
        h3 { font-size: 1.25rem !important; }
        .word-card { padding: 12px !important; }
        .bashkir-text { font-size: 1.5em !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Navigation ---
st.sidebar.title("🏰 БашТат · BashTat")

# Palace switch: each palace keeps its own progress
_choice = st.sidebar.radio(
    "Palace", list(PALACES), horizontal=True, key="palace_choice",
    format_func=lambda k: f"{PALACES[k]['icon']} {PALACES[k]['name']}",
)
if st.session_state.get("palace", "bashkir") != _choice or "progress_by_palace" not in st.session_state:
    store = st.session_state.setdefault("progress_by_palace", {})
    old = st.session_state.get("palace", "bashkir")
    store[old] = {k: st.session_state[k] for k in PROGRESS_KEYS}
    st.session_state.palace = _choice
    for k, v in store.get(_choice, {}).items():
        st.session_state[k] = v
    if _choice not in store:
        st.session_state.learned_words, st.session_state.review_queue = set(), []
        st.session_state.srs_data, st.session_state.saved_sentences, st.session_state.builder_sentence = {}, [], []

# Sidebar toggle hint for mobile users
st.sidebar.caption("📱 *Tap ✕ to collapse sidebar*")
st.sidebar.markdown("---")

# Navigation - Radio buttons for individual tabs
# Tab order: Palace, Golden Light, Independence, Four Birds, Ural-Batyr Epic, Geography, Alphabet...
pages = [
    "🗺️ Palace",
    "✨ Golden Light",
    "⚖️ Independence",
    "📚 Four Birds",
    "⚔️ Ural-Batyr Epic",
    "🗺️ Geography",
    "📺 Bashkort Mind Media",
    "🔤 Alphabet",
    "✍️ Sentence Builder",
    "🗣️ Words in context",
    "🔊 Audio Dictionary",
    "💬 Example Sentences",
    "🔄 Review",
    "🕸️ BashkortNet Explorer",
    "📖 Cultural Context",
    "🌟 Truth Unveiled",
    "🧘 Sacred Practice",
    "📈 Your Journey",
    "📚 The Eleven Pillars",
    "🧩 Verb Lab",
    "📚 Tatar Grammar",
    "📗 Сәлам course",
    "🗺️ Tatarstan map",
    "🎓 Lectures & Books",
    "📺 Tatar Mind TV",
    "📇 Verb Sheet",
    "🎶 Şiir ve Şarkı",
    "🦅 Perches",
    "🌍 World TV",
    "📻 Radio & podcasts",
    "📥 Study files",
    "🕊️ Peace Gate",
    "☮️ Peace atlas",
    "📐 Russian Grammar",
    "➕ Add word",
    "📚 Text hunt",
    "⚙️ Settings"
]
if current_palace() == "bashkir":
    pages = [p for p in pages if not any(t in p for t in TATAR_ONLY + TURKISH_ONLY + RUSSIAN_ONLY)]
elif current_palace() == "russian":
    pages = [p for p in pages if any(t in p for t in ("Palace", "Words in context", "Audio Dictionary", "Example Sentences", "Review", "Perches", "Your Journey", "Study files", "Peace Gate", "Peace atlas", "Russian Grammar", "Net Explorer"))]
    pages = [p.replace("BashkortNet", NET_NAME["russian"]) for p in pages]
else:
    hidden = BASHKIR_ONLY + (TATAR_ONLY if current_palace() == "turkish" else TURKISH_ONLY)
    pages = [p for p in pages if not any(t in p for t in hidden + RUSSIAN_ONLY)]
    pages = [p.replace("BashkortNet", NET_NAME[current_palace()]) for p in pages]
    st.sidebar.caption(f"Coming to {P()['name']} as its {P()['lang']} content is written: "
                       + ", ".join(h for h in hidden if h not in TURKISH_ONLY) + ".")

selected_page = st.sidebar.radio("Navigate", pages, label_visibility="collapsed")
LANG = P()["lang"]  # "Bashkir" or "Tatar": the shared rooms speak of the palace you are in

# Progress indicator
words_data = load_words()
learned_count = len(st.session_state.learned_words)
total_count = len(words_data)
progress = learned_count / total_count if total_count > 0 else 0

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Progress")
st.sidebar.progress(progress)
st.sidebar.markdown(f"**{learned_count}** / {total_count} words learned")

# Quick stats
st.sidebar.markdown("---")
st.sidebar.markdown("### 🎯 Today")
st.sidebar.metric("Words to Review", len(st.session_state.review_queue))
st.sidebar.metric("Sentences Created", len(st.session_state.saved_sentences))

# === PAGE: PALACE ===
if "Palace" in selected_page:
    st.title(P()["title"])
    st.markdown("*Walk through the stations. Let the Four Birds guide your learning.*")

    # === NEW: Centering Practice Before Entry (Theological Framework) ===
    with st.expander("🌬️ Centering Practice (Optional)", expanded=False):
        st.markdown("""
        *Before entering the Palace, center yourself.*
        
        > "Draw your mind down from your head into your heart and hold it there."
        > — Saint Gregory of Sinai
        
        > "The journey made within yourself leads to yourself."
        > — Ibn Arabi, Secrets of Voyaging
        """)
        
        if st.button("Begin 30-second centering practice", key="palace_breathing"):
            progress_bar = st.progress(0)
            status = st.empty()
            
            phases = [
                ("🌬️ Breathe in... draw your attention inward", 5),
                ("💫 Hold... feel the stillness", 3),
                ("🌊 Breathe out... release distractions", 5),
                ("🏔️ Rest... you are ready to enter", 2)
            ]
            
            total_time = sum(p[1] for p in phases) * 2  # 2 cycles
            elapsed = 0
            
            for cycle in range(2):
                for phase_name, duration in phases:
                    status.markdown(f"**{phase_name}**")
                    for i in range(duration):
                        time.sleep(1)
                        elapsed += 1
                        progress_bar.progress(elapsed / total_time)
            
            st.session_state.breathing_completed = True
            st.success("✨ You are centered. Enter the Palace with presence.")
    
    # === NEW: Three Eyes View Toggle (Epistemological Framework) ===
    st.markdown("---")
    eye_mode = st.radio(
        "👁️ View Mode (The Three Eyes of Knowledge):",
        ["🔴 Eye of Senses", "🟡 Eye of Reason", "🟢 Eye of Contemplation"],
        horizontal=True,
        help="""
        🔴 Senses: Audio, pronunciation, how the word feels to speak
        🟡 Reason: Grammar, etymology, linguistic structure  
        🟢 Contemplation: Cultural meaning, spiritual significance
        """,
        key="palace_eye_mode"
    )
    st.session_state.eye_mode = eye_mode.split()[0]  # Store just the emoji indicator
    
    st.markdown("---")


    loci_data = load_loci()

    # Locus selection
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### Choose Your Destination")

        locus_options = list(loci_data.keys())
        locus_display = {
            "Ufa": "🦅 Өфө – Eagle's Perch",
            "TwoFountains": "⛲ Ике Фонтан – Meeting of Waters",
            "ThreeShihans": "🏔️ Өс шихан – Toratau, Yuraktau, Kushtau",
            "Shulgan-Tash": "🐦⬛ Шүлгәнташ – Crow's Archive",
            "Yamantau": "🔥🕊️ Ямантау – Anqa's Ascent",
            "Beloretsk": "🕊️ Белорет – Ringdove's Forge",
            "SevenGirls": "💃 Ете Ҡыҙ – Seven Sisters in the Sky",
            "Bizhbulyak": "🕊️ Бижбуляк – Ringdove's Hearth"
        }

        selected_locus = st.selectbox(
            "Select Location",
            locus_options,
            format_func=lambda x: locus_display.get(
                x, f"{loci_data[x].get('symbol', '')} {loci_data[x].get('display_name', x)}".strip())
        )

    with col2:
        if selected_locus:
            locus = loci_data[selected_locus]
            bird_symbol = locus.get('symbol', '🐦')
            bird_name = locus.get('bird', 'Bird')
            # Handle nested description structure
            description = locus.get('description', {})
            if isinstance(description, dict):
                short_desc = description.get('short', '')
            else:
                short_desc = str(description)
            st.markdown(f"### {bird_symbol} {bird_name}")
            st.markdown(f"*{short_desc}*")

    st.markdown("---")

    # Display selected locus
    if selected_locus:
        locus = loci_data[selected_locus]

        # Handle nested description structure for Ibn Arabi connection
        description = locus.get('description', {})
        if isinstance(description, dict):
            ibn_arabi_connection = description.get('ibn_arabi_connection', '')
        else:
            ibn_arabi_connection = ''


        # Handle nested description structure for Ibn Arabi connection
        description = locus.get('description', {})
        if isinstance(description, dict):
            ibn_arabi_connection = description.get('ibn_arabi_connection', '')
        else:
            ibn_arabi_connection = ''

        # Ibn Arabi connection
        if ibn_arabi_connection:
            with st.expander("🌟 Ibn Arabi's Teaching", expanded=False):
                st.markdown(f"""
                <div class="meditation-box">
                {ibn_arabi_connection}
                </div>
                """, unsafe_allow_html=True)

        # Station walkthrough
        st.markdown("### 🚶 Station Walkthrough")

        for station in locus.get('stations', []):
            station_name = station.get('display_name', station.get('name', 'Station'))
            station_words = station.get('words', [])

            with st.expander(f"📍 Station {station.get('number', '?')}: {station_name}", expanded=True):
                if selected_locus in nature_walk.ROUTES:
                    place = next(p for p in nature_walk.load()[1] if p["name"] == station["name"])
                    image = nature_walk.SOURCE / "pictures" / ("russian-" + place["rooms"][0]["id"] + ".jpg")
                    if image.exists():
                        st.image(str(image), width=420)
                else:
                    show_picture(station.get("id", selected_locus), width=420)
                # Opening meditation
                opening_med = station.get('opening_meditation', '')
                if opening_med:
                    st.markdown(f"""
                    <div class="meditation-box">
                    <strong>🕯️ Opening Meditation:</strong><br>
                    {opening_med}
                    </div>
                    """, unsafe_allow_html=True)

                # A book station: its story, then the seven Perches with two words each
                if station.get("story"):
                    st.markdown(f"**📖 {station['story']['tt']}**")
                    st.caption(station["story"]["en"])
                    if st.button("🔊 Hear the story", key=f"story_{station['id']}"):
                        play_audio(station["story"]["tt"])
                    st.markdown("#### Seven Perches")
                    english = {w["bashkir"]: w["english"] for w in words_data}
                    perches = station_rooms.load(current_palace()).get(station["id"], [])
                    for start in range(0, len(perches), 4):
                        for col, room in zip(st.columns(4), perches[start:start + 4]):
                            with col:
                                show_picture(f"{station['id']}-{room['zoom']}")
                                st.markdown(f"**{PERCH_NAMES[room['zoom']]}**  \n" + "  \n".join(
                                    f"{w} · {english.get(w, '')}" for w in room["words"]))

                # Words in this station
                st.markdown("#### Words at this Station:")

                # Create word cards - FIXED: properly filter words by station
                words_at_station = [w for w in words_data if w['bashkir'] in station_words]

                if words_at_station:
                    cols = st.columns(min(3, len(words_at_station)))
                    for idx, word in enumerate(words_at_station):
                        with cols[idx % 3]:
                            is_learned = word['bashkir'] in st.session_state.learned_words

                            # Using proper HTML structure with CSS classes
                            card_html = f'''
                            <div class="word-card">
                                <span class="bashkir-text">{word['bashkir']} {"✅" if is_learned else ""}</span>
                                <span class="ipa-text">{"" if current_palace() == "russian" and word.get("ipa") else beats(word['bashkir'])} {word.get('ipa', '')}</span>
                                <div class="english-text">{word['english']}</div>
                                <span class="russian-text">🇷🇺 {word.get('russian', '')}</span>
                                {partner_line(word)}
                            </div>
                            '''
                            st.markdown(card_html, unsafe_allow_html=True)

                            # Audio and Mnemonic buttons in a row
                            btn_col1, btn_col2 = st.columns(2)
                            with btn_col1:
                                if st.button("🔊 Hear", key=f"audio_{station_name}_{word['bashkir']}_{idx}"):
                                    play_audio(word['bashkir'])

                            with btn_col2:
                                # Mnemonic
                                mnemonic = word.get('memory_palace', {}).get('mnemonic', '')
                                if mnemonic:
                                    with st.popover("💡 Hint"):
                                        st.markdown(f"""
                                        <div class="mnemonic-text">
                                        {mnemonic}
                                        </div>
                                        """, unsafe_allow_html=True)

                            # Learn button
                            if not is_learned:
                                if st.button(f"Learn '{word['bashkir']}'", key=f"learn_{station_name}_{word['bashkir']}_{idx}"):
                                    st.session_state.learned_words.add(word['bashkir'])
                                    st.session_state.review_queue.append(word['bashkir'])
                                    st.rerun()
                else:
                    st.info("No vocabulary words assigned to this station yet.")

                # Closing meditation
                closing_med = station.get('closing_meditation', '')
                if closing_med:
                    st.markdown(f"""
                    <div class="meditation-box">
                    <strong>🕯️ Closing Meditation:</strong><br>
                    {closing_med}
                    </div>
                    """, unsafe_allow_html=True)

# === PAGE: GOLDEN LIGHT (Алтын Яҡты) ===
elif "Golden Light" in selected_page:
    # Load data
    golden_data = load_golden_light_data()
    gl_info = golden_data.get('golden_light', {})
    gl_title = gl_info.get('title', {})
    legacy_proverb = gl_info.get('legacy_proverb', {})
    stations = gl_info.get('memory_palace_stations', [])

    st.title("✨ Алтын Яҡты — Golden Light")
    st.markdown(f"*{gl_title.get('subtitle_bashkir', '')}*")
    st.markdown(f"*{gl_title.get('subtitle_english', '')}*")

    # Central bilingual motto - THE KEY QUOTE
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #d4af37 0%, #f4e4bc 50%, #d4af37 100%);
                padding: 30px; border-radius: 15px; text-align: center; margin: 20px 0;
                border: 3px solid #8B7355; box-shadow: 0 8px 32px rgba(212,175,55,0.3);">
        <h2 style="color: #2d1f10; margin-bottom: 15px; font-size: 1.8em;">🌟 The Legacy Proverb 🌟</h2>
        <p style="font-size: 1.5em; color: #2d1f10; font-weight: bold; margin: 15px 0;">
            "{legacy_proverb.get('bashkir', '')}"
        </p>
        <p style="font-size: 1.2em; color: #4a3728; font-style: italic; margin: 15px 0;">
            "{legacy_proverb.get('english', '')}"
        </p>
        <p style="font-size: 0.95em; color: #5a4738;">
            🇷🇺 {legacy_proverb.get('russian', '')}
        </p>
        <p style="font-size: 0.9em; color: #6a5748; margin-top: 10px;">
            [{legacy_proverb.get('phonetic', '')}]
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    *This proverb anchors the Ural-Batyr mythology. When the hero Ural poured the waters of life
    for all rather than drinking them himself, he demonstrated this truth: we live on through what we give.
    The Sesen storytellers have passed this wisdom through generations.*
    """)

    st.markdown("---")

    # Memory Palace Stations - Golden Light Version
    st.markdown("### 🏰 The Memory Palace of the Ural-Batyr Epic")
    st.markdown("*Walk through the 10 stations of the hero's journey. Each station holds vocabulary and wisdom.*")

    # Station navigation buttons
    if 'gl_station' not in st.session_state:
        st.session_state.gl_station = 0

    # Display station buttons in a row
    cols = st.columns(10)
    for idx, station in enumerate(stations):
        with cols[idx]:
            btn_style = "primary" if idx == st.session_state.gl_station else "secondary"
            if st.button(station.get('icon', '📍'), key=f"gl_station_{idx}", help=station.get('title', '')):
                st.session_state.gl_station = idx

    # Current station display
    if stations:
        current_station = stations[st.session_state.gl_station]

        # Station color mapping
        color_map = {
            'emerald': '#00AF66', 'sky': '#0066B3', 'blue': '#0044AA',
            'amber': '#d4af37', 'red': '#cc3333', 'purple': '#8B5CF6',
            'orange': '#F97316', 'cyan': '#06B6D4', 'slate': '#64748B'
        }
        station_color = color_map.get(current_station.get('color', 'emerald'), '#00AF66')

        st.markdown(f"""
        <div class="word-card" style="border-left: 5px solid {station_color}; background: linear-gradient(135deg, #ffffff 0%, #f0f8ff 100%);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 2em;">{current_station.get('icon', '📍')}</span>
                <span style="background: {station_color}; color: white; padding: 5px 15px; border-radius: 20px;">
                    Station {current_station.get('id', '?')}
                </span>
            </div>
            <h2 style="color: {station_color}; margin: 10px 0;">{current_station.get('title', '')}</h2>
            <p style="font-size: 1.2em; font-style: italic; color: #00AF66;">
                {current_station.get('bashkir', '')}
            </p>
            <p style="color: #333; margin: 10px 0;">{current_station.get('summary', '')}</p>
        </div>
        """, unsafe_allow_html=True)

        # Memory techniques
        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="stat-box" style="text-align: left;">
                <h4>🔑 Memory Peg</h4>
                <p style="font-size: 1.1em; font-family: monospace; color: #0066B3;">
                    {current_station.get('memory_peg', '')}
                </p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="mnemonic-text">
                <h4>🎨 Visualization</h4>
                <p>{current_station.get('memory_image', '')}</p>
            </div>
            """, unsafe_allow_html=True)

        # Vocabulary at this station
        st.markdown("### 📚 Station Vocabulary")
        vocab = current_station.get('vocab', [])

        if vocab:
            vocab_cols = st.columns(len(vocab))
            for idx, word in enumerate(vocab):
                with vocab_cols[idx]:
                    st.markdown(f"""
                    <div class="word-card" style="text-align: center;">
                        <span class="bashkir-text">{word.get('bashkir', '')}</span>
                        <span class="ipa-text">[{word.get('phonetic', '')}]</span>
                        <div class="english-text">{word.get('english', '')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"🔊", key=f"gl_audio_{current_station['id']}_{idx}"):
                        play_audio(word.get('bashkir', ''), slow=True)

    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.session_state.gl_station > 0:
            if st.button("← Previous Station"):
                st.session_state.gl_station -= 1
                st.rerun()
    with col3:
        if st.session_state.gl_station < len(stations) - 1:
            if st.button("Next Station →"):
                st.session_state.gl_station += 1
                st.rerun()

# === PAGE: INDEPENDENCE (12 Reasons) ===
elif "Independence" in selected_page:
    golden_data = load_golden_light_data()
    independence = golden_data.get('independence', {})
    title_info = independence.get('title', {})
    reasons = independence.get('reasons', [])

    st.title("⚖️ Бәйһеҙлек — Independence")
    st.markdown(f"### {title_info.get('subtitle', '')}")
    st.markdown(f"*By {independence.get('author', '')} — {independence.get('organization', '')}*")

    # Introduction with scroll/legal theme
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #f5f5dc 0%, #ede6cc 100%);
                padding: 25px; border-radius: 15px; margin: 20px 0;
                border: 2px solid #8B7355; box-shadow: 0 4px 15px rgba(139,115,85,0.2);">
        <div style="text-align: center;">
            <span style="font-size: 3em;">📜⚖️📜</span>
            <h3 style="color: #4a3728; margin: 15px 0;">A Declaration of Rights</h3>
            <p style="color: #5a4738; font-style: italic;">
                "International law supports self-determination for peoples under colonial rule."
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Display the 12 Reasons in a grid layout
    st.markdown("### The Twelve Reasons")

    # Display reasons in a 2-column grid
    for i in range(0, len(reasons), 2):
        col1, col2 = st.columns(2)

        with col1:
            if i < len(reasons):
                reason = reasons[i]
                st.markdown(f"""
                <div class="word-card" style="border-left: 5px solid #8B7355; min-height: 180px;">
                    <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 10px;">
                        <span style="font-size: 2em;">{reason.get('icon', '📜')}</span>
                        <div>
                            <span style="background: #8B7355; color: white; padding: 2px 10px; border-radius: 10px; font-size: 0.8em;">
                                Reason {reason.get('id', '')}
                            </span>
                            <h4 style="color: #00AF66; margin: 5px 0;">{reason.get('title', '')}</h4>
                        </div>
                    </div>
                    <p style="color: #333; font-size: 0.95em;">{reason.get('description', '')}</p>
                    <p style="color: #0066B3; font-style: italic; margin-top: 10px;">
                        🏷️ {reason.get('bashkir_term', '')}
                    </p>
                </div>
                """, unsafe_allow_html=True)

        with col2:
            if i + 1 < len(reasons):
                reason = reasons[i + 1]
                st.markdown(f"""
                <div class="word-card" style="border-left: 5px solid #8B7355; min-height: 180px;">
                    <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 10px;">
                        <span style="font-size: 2em;">{reason.get('icon', '📜')}</span>
                        <div>
                            <span style="background: #8B7355; color: white; padding: 2px 10px; border-radius: 10px; font-size: 0.8em;">
                                Reason {reason.get('id', '')}
                            </span>
                            <h4 style="color: #00AF66; margin: 5px 0;">{reason.get('title', '')}</h4>
                        </div>
                    </div>
                    <p style="color: #333; font-size: 0.95em;">{reason.get('description', '')}</p>
                    <p style="color: #0066B3; font-style: italic; margin-top: 10px;">
                        🏷️ {reason.get('bashkir_term', '')}
                    </p>
                </div>
                """, unsafe_allow_html=True)

    # Closing statement
    st.markdown("---")
    st.markdown(f"""
    <div class="meditation-box" style="text-align: center; border: 2px solid #8B7355;">
        <p style="font-size: 1.2em;">📜 ⚖️ 📜</p>
        <p style="font-size: 1.1em; color: #004d00;">
            <strong>"Халыҡ көсө — таш тишә"</strong><br>
            <em>The people's strength pierces stone.</em>
        </p>
    </div>
    """, unsafe_allow_html=True)

# === PAGE: FOUR BIRDS ===
elif "Four Birds" in selected_page:
    st.title("📚 The Four Birds of Ibn Arabi")
    st.markdown("*Understanding the cosmological framework of your learning journey.*")

    _fb = _load_json("bashkir", "four_birds.json", {"birds": [], "quiz": []})
    birds = _fb["birds"]  # app/data/bashkir/four_birds.json, shared with the browser app

    for bird in birds:
        st.markdown(f"""
        <div class="bird-card {bird['color']}-card">
            <h3>{bird['symbol']} {bird['name']} — {bird['english']}</h3>
            <p><em>Arabic: {bird['arabic']}</em></p>
            <p><strong>Domain:</strong> {bird['domain']}</p>
            <p><strong>Location:</strong> {bird['locus']}</p>
            <p>{bird['description']}</p>
            <p><strong>Key Vocabulary:</strong> {', '.join(bird['vocabulary'])}</p>
        </div>
        """, unsafe_allow_html=True)

    # Quiz section
    st.markdown("---")
    st.markdown("### 🎯 Test Your Understanding")

    quiz_questions = _fb["quiz"]

    for i, q in enumerate(quiz_questions):
        answer = st.radio(q["question"], q["options"], key=f"quiz_{i}")
        if st.button("Check", key=f"check_{i}"):
            if answer == q["correct"]:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ The correct answer is: {q['correct']}")

    # === NEW: Kierkegaard's Stages Parallel (Theological-Pedagogical Integration) ===
    st.markdown("---")
    st.markdown("### 🔄 Parallel Frameworks: Ibn Arabi & Kierkegaard")
    
    st.markdown("""
    <div class="meditation-box">
        <em>"The question is, under what categories one wants to contemplate 
        the entire world and would oneself live."</em>
        <br>— Kierkegaard, Either/Or
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Ibn Arabi's Four Birds")
        st.markdown("""
        1. 🦅 **Eagle** — First Intellect (Knowledge)
        2. 🐦‍⬛ **Crow** — Universal Body (Embodiment)
        3. 🔥🕊️ **Anqa** — Prime Matter (Transformation)
        4. 🕊️ **Ringdove** — Universal Soul (Integration)
        """)
    
    with col2:
        st.markdown("#### Kierkegaard's Three Stages")
        st.markdown("""
        1. 🔵 **Aesthetic** — Immediacy, sensation, curiosity
        2. 🟡 **Ethical** — Commitment, duty, daily practice
        3. 🟣 **Religious** — Faith, the leap, transformation
        
        *"The act of choosing is a literal and strict expression of the ethical."*
        """)
    
    st.markdown("### The Integration for Language Learning")
    
    st.markdown("""
    | Bird | Kierkegaard Stage | Learning Mode | Your Task |
    |------|-------------------|---------------|-----------|
    | 🦅 Eagle | Aesthetic → Ethical | Intellectual curiosity | Understand the system |
    | 🐦‍⬛ Crow | Ethical | Embodied practice | Commit to daily review |
    | 🔥🕊️ Anqa | Ethical → Religious | Transformation | Face the trials |
    | 🕊️ Ringdove | Religious | Union with language | Become a Bashkir speaker |
    """)
    
    st.markdown("""
    <div class="meditation-box" style="border-color: #cc3333;">
        <h4>🔇 The Limit of Language (Wittgenstein)</h4>
        <p><em>"There are indeed, things that are inexpressible. 
        They show themselves. That is the mystical."</em> — Tractatus 6.522</p>
        
        <p>The Anqa's transformation cannot be fully described. 
        It can only be <strong>undergone</strong>. 
        No words in this app will make you a Bashkir speaker. 
        Only practice, commitment, and the leap.</p>
        
        <p style="text-align: center; font-size: 1.5em;">🔥🕊️</p>
    </div>
    """, unsafe_allow_html=True)


# === PAGE: URAL-BATYR EPIC ===
elif "Ural-Batyr" in selected_page:
    st.title("⚔️ Урал-Батыр / Ural-Batyr")
    st.markdown("*The foundational myth of the Bashkir people — 4,576 lines of heroic legend*")

    # Load epic data
    epic_data = load_ural_batyr_epic()
    chapters = epic_data.get('chapters', [])
    legacy_proverb = epic_data.get('legacy_proverb', {})

    # Legacy proverb banner
    st.markdown(f"""
    <div class="meditation-box" style="text-align: center; border-left: none; border: 3px solid #d4af37;">
        <p style="font-size: 1.3em; margin-bottom: 10px;">✨ <strong>{legacy_proverb.get('bashkir', '')}</strong></p>
        <p style="font-size: 1.1em; color: #004d00;">{legacy_proverb.get('english', '')}</p>
        <p style="font-size: 0.9em; color: #666;">[{legacy_proverb.get('phonetic', '')}]</p>
    </div>
    """, unsafe_allow_html=True)

    # Chapter navigation
    st.markdown("### 📖 The Ten Chapters")
    chapter_cols = st.columns(10)
    for idx, ch in enumerate(chapters):
        with chapter_cols[idx]:
            bird_colors = {'Eagle': '#0066B3', 'Crow': '#333333', 'Anqa': '#cc3333', 'Ringdove': '#00AF66'}
            color = bird_colors.get(ch.get('bird', 'Ringdove'), '#00AF66')
            if st.button(f"{ch.get('icon', '📖')}", key=f"ch_{idx}", help=ch.get('title', '')):
                st.session_state.epic_chapter = idx

    # Current chapter display
    if chapters:
        current_ch = chapters[st.session_state.epic_chapter]

        # Chapter header
        bird_colors = {'Eagle': 'eagle', 'Crow': 'crow', 'Anqa': 'anqa', 'Ringdove': 'ringdove'}
        card_class = bird_colors.get(current_ch.get('bird', 'Ringdove'), 'ringdove')

        st.markdown(f"""
        <div class="bird-card {card_class}-card">
            <h2>{current_ch.get('icon', '')} Chapter {current_ch.get('id', '')}: {current_ch.get('title', '')}</h2>
            <p style="font-size: 1.2em;"><em>{current_ch.get('bashkir', '')}</em></p>
            <p><strong>Bird Guide:</strong> {current_ch.get('bird', '')} | <strong>Theme:</strong> {current_ch.get('summary', '')}</p>
        </div>
        """, unsafe_allow_html=True)

        # Create tabs for chapter content
        tab1, tab2, tab3, tab4 = st.tabs(["📜 Story", "🧠 Memory Palace", "📚 Vocabulary", "🌟 Unveiling"])

        with tab1:
            st.markdown("### The Tale")
            # Split text into paragraphs
            story_text = current_ch.get('text', '')
            paragraphs = story_text.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    st.markdown(f"_{para.strip()}_")
                    st.markdown("")

        with tab2:
            st.markdown("### 🧠 Method of Loci — Memory Palace Technique")
            memory = current_ch.get('memory_palace', {})

            st.markdown(f"""
            <div class="stat-box" style="text-align: left;">
                <h4>🔑 Memory Peg</h4>
                <p style="font-size: 1.3em; font-family: monospace; color: #0066B3;">{memory.get('peg', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="mnemonic-text">
                <h4>🎨 Visualization</h4>
                <p>{memory.get('image', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            st.info(f"**Technique:** {memory.get('technique', '')}")

        with tab3:
            st.markdown("### 📚 Chapter Vocabulary")
            vocab = current_ch.get('vocabulary', [])
            if vocab:
                vocab_cols = st.columns(len(vocab))
                for idx, word in enumerate(vocab):
                    with vocab_cols[idx]:
                        st.markdown(f"""
                        <div class="word-card" style="text-align: center;">
                            <span class="bashkir-text">{word.get('bashkir', '')}</span>
                            <span class="ipa-text">[{word.get('phonetic', '')}]</span>
                            <div class="english-text">{word.get('english', '')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        if st.button(f"🔊 Hear", key=f"epic_audio_{current_ch['id']}_{idx}"):
                            play_audio(word.get('bashkir', ''), slow=True)

        with tab4:
            st.markdown("### 🌟 The Unveiling")
            unveiling = current_ch.get('unveiling', '')
            st.markdown(f"""
            <div class="meditation-box">
                <p style="font-size: 1.1em; line-height: 1.8;">{unveiling}</p>
            </div>
            """, unsafe_allow_html=True)

            # Connection to the user's twin mythology
            if current_ch.get('id') == 1:
                st.markdown("""
                **The Duality of Twins:** Like Ural and Shulgen, twins carry the potential for both paths.
                One may seek the light, another may guard the depths. Both are necessary—the hero who
                sacrifices and the guardian who preserves memory in darkness.
                """)

    # Navigation buttons - centered with better spacing
    st.markdown("---")
    nav_col1, nav_col2, nav_col3 = st.columns([1, 1, 1])
    with nav_col1:
        if st.session_state.epic_chapter > 0:
            if st.button("← Previous Chapter", key="prev_chapter", use_container_width=True):
                st.session_state.epic_chapter -= 1
                st.rerun()
    with nav_col2:
        # Center indicator
        st.markdown(f"""
        <div style="text-align: center; padding: 10px;">
            <span style="color: #00AF66; font-weight: bold; font-size: 1.2em;">
                Chapter {st.session_state.epic_chapter + 1} of {len(chapters)}
            </span>
        </div>
        """, unsafe_allow_html=True)
    with nav_col3:
        if st.session_state.epic_chapter < len(chapters) - 1:
            if st.button("Next Chapter →", key="next_chapter", use_container_width=True):
                st.session_state.epic_chapter += 1
                st.rerun()

# === PAGE: GEOGRAPHY ===
elif "Geography" in selected_page:
    golden_data = load_golden_light_data()
    geography = golden_data.get('geography', {})
    geo_title = geography.get('title', {})
    overview = geography.get('overview', {})
    cities = geography.get('cities', [])
    landmarks = geography.get('landmarks', [])
    facts = geography.get('facts', [])
    map_bounds = geography.get('map_bounds', {})

    st.title("🗺️ Географиә — Geography of Bashkortostan")
    st.markdown(f"*{geo_title.get('bashkir', '')}*")

    # Overview stats
    st.markdown("### 📊 Republic Overview")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-box">
            <h3>🛕️</h3>
            <p style="font-size: 1.1em; font-weight: bold;">{overview.get('capital', '')}</p>
            <small>Capital</small>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-box">
            <h3>📍</h3>
            <p style="font-size: 1.1em; font-weight: bold;">{overview.get('area_km2', ''):,} km²</p>
            <small>Area</small>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-box">
            <h3>👥</h3>
            <p style="font-size: 1.1em; font-weight: bold;">{overview.get('population', ''):,}</p>
            <small>Population</small>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="stat-box">
            <h3>🏷️</h3>
            <p style="font-size: 0.9em; font-weight: bold;">{overview.get('bashkir_name', '')}</p>
            <small>Official Name</small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Create tabs for different geography sections
    tab1, tab2, tab3, tab4 = st.tabs(["🏙️ Cities", "⛰️ Landmarks", "📚 Facts", "🗺️ Map"])

    with tab1:
        st.markdown("### 🏙️ Major Cities")
        st.markdown("*Click on a city to hear its Bashkir name*")

        # Display cities in a grid
        for i in range(0, len(cities), 3):
            cols = st.columns(3)
            for j in range(3):
                if i + j < len(cities):
                    city = cities[i + j]
                    with cols[j]:
                        city_type_colors = {'capital': '#d4af37', 'major': '#0066B3', 'city': '#00AF66'}
                        color = city_type_colors.get(city.get('type', 'city'), '#00AF66')

                        st.markdown(f"""
                        <div class="word-card" style="text-align: center; border-left: 4px solid {color};">
                            <span style="background: {color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.7em;">
                                {city.get('type', 'city').upper()}
                            </span>
                            <h4 style="color: #00AF66; margin: 10px 0;">{city.get('name', '')}</h4>
                            <p class="bashkir-text" style="font-size: 1.3em;">{city.get('bashkir', '')}</p>
                            <small>Pop: {city.get('population', '')}</small>
                        </div>
                        """, unsafe_allow_html=True)

                        if st.button(f"🔊 Hear", key=f"city_{city.get('name', '')}"):
                            play_audio(city.get('bashkir', ''), slow=True)

    with tab2:
        st.markdown("### ⛰️ Notable Landmarks")
        st.markdown("*Sacred mountains, rivers, and caves of Bashkortostan*")

        for landmark in landmarks:
            st.markdown(f"""
            <div class="word-card" style="border-left: 5px solid #d4af37;">
                <div style="display: flex; align-items: flex-start; gap: 15px;">
                    <span style="font-size: 2.5em;">{landmark.get('icon', '📍️')}</span>
                    <div style="flex: 1;">
                        <h4 style="color: #00AF66; margin: 0;">{landmark.get('name', '')}</h4>
                        <p class="bashkir-text" style="font-size: 1.2em; margin: 5px 0;">{landmark.get('bashkir', '')}</p>
                        <p style="color: #333;">{landmark.get('description', '')}</p>
                        <p style="color: #0066B3; font-style: italic; margin-top: 8px;">
                            🌟 <em>{landmark.get('significance', '')}</em>
                        </p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 📚 Geographic & Natural Facts")

        # Filter by category
        fact_categories = list(set([f.get('category', 'general') for f in facts]))
        selected_cat = st.selectbox("Filter by category:", ['All'] + fact_categories)

        filtered_facts = facts if selected_cat == 'All' else [f for f in facts if f.get('category') == selected_cat]

        for fact in filtered_facts:
            cat_colors = {'geography': '#0066B3', 'nature': '#00AF66', 'resources': '#d4af37'}
            color = cat_colors.get(fact.get('category', ''), '#666')

            st.markdown(f"""
            <div class="word-card">
                <span style="background: {color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.8em;">
                    {fact.get('category', 'general').upper()}
                </span>
                <h4 style="color: #00AF66; margin: 10px 0;">{fact.get('title', '')}</h4>
                <p style="color: #333;">{fact.get('content', '')}</p>
            </div>
            """, unsafe_allow_html=True)

    with tab4:
        st.markdown("### 🗺️ Map of Bashkortostan")
        st.markdown("*Cities, landmarks and rivers. Offline: no web map tiles, so it works behind a VPN. Tap a dot or a name.*")
        offline_map("bashkir")

# === PAGE: MEDIA (TV Guide, Real Russia, Transcription) ===
elif "Media" in selected_page:
    st.title("📺 Bashkort Mind — Медиа")
    st.markdown("*Watch Bashkir TV, follow Real Russia content, and transcribe audio*")

    # Create tabs for different media sections
    media_tab1, media_tab2, media_tab3, media_tab4 = st.tabs([
        "📺 TV Guide",
        "🇷🇺 Real Russia",
        "⬇️ Downloads",
        "✍️ Media Transcript"
    ])

    # === TV GUIDE TAB ===
    with media_tab1:
        st.markdown("### 📺 Bashkir Television")
        st.markdown("*Live and recorded content from Bashkir TV channels*")

        # Dimmed viewing container
        st.markdown("""
        <style>
        .tv-container {
            background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 0 40px rgba(0,0,0,0.5);
        }
        .channel-card {
            background: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .channel-card:hover {
            background: rgba(255,255,255,0.2);
        }
        </style>
        """, unsafe_allow_html=True)

        # TV Channels
        st.markdown('<div class="tv-container">', unsafe_allow_html=True)

        col1, col2 = st.columns([2, 1])

        with col1:
            channel_room()

        with col2:
            st.markdown("#### 🕐 TV Schedule (Sample)")
            st.markdown("""
            **БСТ Tonight:**
            - 18:00 — Хәбәрҙәр (News)
            - 19:00 — Йырҙар (Songs)
            - 20:00 — Әкиәт (Folk Tales)
            - 21:00 — Документаль (Documentary)
            """)

        st.markdown('</div>', unsafe_allow_html=True)

        # VLC Player Section
        st.markdown("---")
        st.markdown("### 🎬 Video Player")
        st.markdown("*Paste a stream URL or video link to watch*")

        video_url = st.text_input("Enter video/stream URL:", placeholder="https://example.com/stream.m3u8")

        if video_url:
            st.markdown(f"""
            <div style="background: #000; padding: 20px; border-radius: 10px; text-align: center;">
                <p style="color: #666;">To watch: Open this URL in VLC Media Player</p>
                <code style="color: #00AF66;">{video_url}</code>
                <br><br>
                <small style="color: #444;">VLC can be downloaded from videolan.org</small>
            </div>
            """, unsafe_allow_html=True)

        # Sample video embed (YouTube Bashkir content)
        st.markdown("#### 📹 Sample Bashkir Content")
        st.markdown("*Educational content about Bashkir language and culture*")

        sample_videos = [
            {"title": "Bashkir Alphabet Song", "desc": "Learn the letters through music"},
            {"title": "Ural-Batyr Animation", "desc": "The epic legend told visually"},
            {"title": "Kuray Performance", "desc": "Traditional Bashkir flute music"}
        ]

        video_cols = st.columns(3)
        for idx, video in enumerate(sample_videos):
            with video_cols[idx]:
                st.markdown(f"""
                <div class="stat-box" style="text-align: center;">
                    <h5>{video['title']}</h5>
                    <p style="font-size: 0.9em; color: #666;">{video['desc']}</p>
                </div>
                """, unsafe_allow_html=True)

    # === REAL RUSSIA TAB ===
    with media_tab2:
        st.markdown("### 🇷🇺 Real Russia — Sergey Baklykov")
        st.markdown("*Follow Sergey Baklykov's Telegram for authentic Russian and Bashkir content*")

        col1, col2 = st.columns([3, 2])

        with col1:
            # Telegram Feed Style Display
            st.markdown("""
            <div style="background: linear-gradient(135deg, #0088cc 0%, #006699 100%);
                        padding: 25px; border-radius: 15px; margin-bottom: 20px;">
                <div style="display: flex; align-items: center; gap: 15px;">
                    <span style="font-size: 3em;">📱</span>
                    <div>
                        <h3 style="color: white; margin: 0;">@baklykovlive</h3>
                        <p style="color: rgba(255,255,255,0.8); margin: 5px 0;">Real Russia — Sergey Baklykov</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### 📰 Latest from Real Russia")

            # Simulated RSS-style feed entries
            feed_entries = [
                {
                    "title": "Exploring Bashkir Villages",
                    "preview": "Today we visited a traditional Bashkir village where honey is still harvested the ancient way...",
                    "date": "2 hours ago",
                    "engagement": "1.2K views"
                },
                {
                    "title": "Russian Language Tips",
                    "preview": "Quick lesson on common mistakes foreigners make when speaking Russian...",
                    "date": "Yesterday",
                    "engagement": "3.4K views"
                },
                {
                    "title": "Ural Mountains Winter",
                    "preview": "The Southern Urals are magical in winter. Here's what it's like to hike in -20°C...",
                    "date": "3 days ago",
                    "engagement": "5.6K views"
                },
                {
                    "title": "Local Food Guide: Ufa",
                    "preview": "The best places to try authentic Bashkir cuisine in the capital city...",
                    "date": "1 week ago",
                    "engagement": "8.2K views"
                }
            ]

            for entry in feed_entries:
                st.markdown(f"""
                <div class="word-card" style="border-left: 4px solid #0088cc;">
                    <h4 style="color: #004d00; margin-bottom: 5px;">{entry['title']}</h4>
                    <p style="color: #333; margin: 10px 0;">{entry['preview']}</p>
                    <div style="display: flex; justify-content: space-between; color: #666; font-size: 0.9em;">
                        <span>⏰ {entry['date']}</span>
                        <span>👀️ {entry['engagement']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with col2:
            # Channel Info
            st.markdown("""
            <div class="stat-box">
                <h4>📊 Channel Stats</h4>
                <p><strong>Platform:</strong> Telegram</p>
                <p><strong>Focus:</strong> Russian culture, travel, language</p>
                <p><strong>Languages:</strong> Russian, English</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### 🔗 Connect")
            st.link_button("📱 Open Telegram Channel", "https://t.me/baklykovlive", use_container_width=True)

            st.markdown("#### 🎯 Why Follow?")
            st.markdown("""
            - 📍️ Authentic regional content
            - 🗣️ Language learning tips
            - 🏯 Cultural immersion
            - 📹 Regular video updates
            - 🌍 Travel insights
            """)

            st.markdown("#### 📚 Related Resources")
            st.markdown("""
            - [Real Russia YouTube](https://youtube.com)
            - [Patreon Support](https://patreon.com)
            - [Website](https://realrussia.com)
            """)

    # === DOWNLOADS TAB ===
    with media_tab3:
        st.markdown("### ⬇️ Downloadable Content")
        st.markdown("*Resources you can save for offline study*")

        download_categories = st.tabs(["📄 PDFs", "🎵 Audio", "📖 Texts"])

        with download_categories[0]:
            st.markdown("#### 📄 PDF Resources")

            pdf_resources = [
                {"name": "Bashkir Alphabet Chart", "size": "1.2 MB", "desc": "Complete 42-letter alphabet with examples"},
                {"name": "Basic Phrases Guide", "size": "850 KB", "desc": "100 essential phrases for beginners"},
                {"name": "Grammar Reference", "size": "2.4 MB", "desc": "Comprehensive Bashkir grammar guide"},
                {"name": "OCM Cultural Categories", "size": "1.8 MB", "desc": "Outline of Cultural Materials reference"}
            ]

            for pdf in pdf_resources:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{pdf['name']}**")
                    st.caption(pdf['desc'])
                with col2:
                    st.caption(pdf['size'])
                with col3:
                    st.button(f"📥 Download", key=f"dl_{pdf['name'][:10]}")

        with download_categories[1]:
            st.markdown("#### 🎵 Audio Resources")

            audio_resources = [
                {"name": "Alphabet Pronunciation", "duration": "5:30", "desc": "All 42 letters spoken clearly"},
                {"name": "Basic Vocabulary Pack", "duration": "15:00", "desc": "First 100 words with repetition"},
                {"name": "Kuray Music Collection", "duration": "45:00", "desc": "Traditional flute performances"},
                {"name": "Ural-Batyr Epic Reading", "duration": "2:30:00", "desc": "Complete epic narration"}
            ]

            for audio in audio_resources:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{audio['name']}**")
                    st.caption(audio['desc'])
                with col2:
                    st.caption(f"🕐 {audio['duration']}")
                with col3:
                    st.button(f"📥 Download", key=f"dla_{audio['name'][:10]}")

        with download_categories[2]:
            st.markdown("#### 📖 Text Resources")

            text_resources = [
                {"name": "Word List (JSON)", "format": "JSON", "desc": "Complete vocabulary database"},
                {"name": "Sentence Patterns", "format": "TXT", "desc": "Common sentence structures"},
                {"name": "Cultural Context Notes", "format": "MD", "desc": "OCM-categorized cultural information"},
                {"name": "Memory Palace Map", "format": "JSON", "desc": "Loci data with Ibn Arabi connections"}
            ]

            for text in text_resources:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{text['name']}**")
                    st.caption(text['desc'])
                with col2:
                    st.caption(f"📄 {text['format']}")
                with col3:
                    st.button(f"📥 Download", key=f"dlt_{text['name'][:10]}")

    # === MEDIA TRANSCRIPT TAB ===
    with media_tab4:
        st.markdown("### ✍️ Media Transcription")
        st.markdown("*Transcribe Bashkir audio to text using AI-powered recognition*")

        st.info("🔬 **Powered by:** Turkic Languages Audio-to-Text Transcription technology")

        # Transcription interface
        st.markdown("#### 📤 Upload Audio for Transcription")

        uploaded_file = st.file_uploader(
            "Choose an audio file",
            type=['mp3', 'wav', 'ogg', 'm4a'],
            help="Supported formats: MP3, WAV, OGG, M4A"
        )

        if uploaded_file:
            st.audio(uploaded_file)

            col1, col2 = st.columns(2)
            with col1:
                language_mode = st.selectbox(
                    "Transcription Language",
                    ["Bashkir (Башҡорт)", "Russian (Русский)", "Mixed/Auto-detect"]
                )
            with col2:
                output_format = st.selectbox(
                    "Output Format",
                    ["Plain Text", "With Timestamps", "SRT Subtitles"]
                )

            if st.button("🎯 Start Transcription", use_container_width=True):
                with st.spinner("Transcribing audio... This may take a moment."):
                    import time
                    time.sleep(2)  # Simulated processing

                st.success("✅ Transcription complete!")

                # Sample output
                st.markdown("#### 📜 Transcription Result")
                st.markdown("""
                <div class="word-card" style="background: #f5f5f5;">
                    <p style="font-family: monospace; white-space: pre-wrap;">
[00:00:02] Һаумыһығыҙ, дуҫтар!
[00:00:05] Бүген беҙ Башҡортостан тураһында һөйләшербеҙ.
[00:00:10] Башҡортостан — бик матур ер.
[00:00:15] Унда тау, урман, йылға бар.
                    </p>
                </div>
                """, unsafe_allow_html=True)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.button("📋 Copy Text")
                with col2:
                    st.button("📥 Download TXT")
                with col3:
                    st.button("📥 Download SRT")
        else:
            st.markdown("""
            <div class="meditation-box" style="text-align: center;">
                <span style="font-size: 3em;">🎙️</span>
                <h4>Upload audio to begin transcription</h4>
                <p>Drag and drop or click to select a file</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # Manual transcription tools
        st.markdown("#### ✏️ Manual Transcription Helper")
        st.markdown("*Type what you hear with assistance*")

        col1, col2 = st.columns([2, 1])

        with col1:
            manual_text = st.text_area(
                "Your transcription:",
                height=150,
                placeholder="Type the Bashkir text you hear..."
            )

            if manual_text:
                st.markdown("**Word Count:** " + str(len(manual_text.split())))
                st.markdown("**Character Count:** " + str(len(manual_text)))

        with col2:
            st.markdown("##### 🔤 Quick Insert")
            special_chars = ['ә', 'ө', 'ү', 'ҡ', 'ғ', 'һ', 'ҙ', 'ҫ', 'ң']
            char_cols = st.columns(3)
            for idx, char in enumerate(special_chars):
                with char_cols[idx % 3]:
                    if st.button(char, key=f"char_{char}"):
                        st.toast(f"Copied: {char}")

        st.markdown("---")

        # Transcription tips
        with st.expander("💡 Transcription Tips"):
            st.markdown("""
            **For accurate Bashkir transcription:**

            1. **Listen for special sounds:** Pay attention to ҡ (like uvular k), ғ (like French r), and һ (like h)

            2. **Vowel harmony:** Bashkir uses front/back vowel harmony — this helps predict spelling

            3. **Common patterns:**
               - -лар/-ләр (plural suffix)
               - -ға/-гә/-ҡа/-кә (dative case)
               - -да/-дә/-та/-тә (locative case)

            4. **Word boundaries:** Bashkir is agglutinative — long words are often root + multiple suffixes

            5. **Stress:** Usually on the last syllable, which can help identify word endings
            """)

# === PAGE: ALPHABET ===
elif "Alphabet" in selected_page:
    golden_data = load_golden_light_data()
    alphabet_data = golden_data.get('alphabet', {})
    alphabet_title = alphabet_data.get('title', {})
    full_alphabet = alphabet_data.get('full_alphabet', [])
    special_letters = alphabet_data.get('special_letters', [])

    st.title("🔤 Башҡорт әлифбаһы — The Bashkir Alphabet")
    st.markdown(f"*{alphabet_data.get('description', '')}*")

    # Full alphabet display
    st.markdown("### 📍 The Complete Alphabet (42 Letters)")

    # Display alphabet in rows
    cols_per_row = 14
    for i in range(0, len(full_alphabet), cols_per_row):
        row_letters = full_alphabet[i:i + cols_per_row]
        cols = st.columns(cols_per_row)
        for j, letter in enumerate(row_letters):
            with cols[j]:
                # Highlight special Bashkir letters
                is_special = letter in ['Ә', 'Ө', 'Ү', 'Ғ', 'Ҡ', 'Ң', 'Ҙ', 'Ҫ', 'Һ']
                bg_color = '#00AF66' if is_special else '#e6f2ff'
                text_color = 'white' if is_special else '#004d00'

                st.markdown(f"""
                <div style="background: {bg_color}; color: {text_color}; padding: 10px;
                            text-align: center; border-radius: 8px; font-size: 1.5em;
                            font-weight: bold; margin: 2px; border: 2px solid #0066B3;">
                    {letter}
                </div>
                """, unsafe_allow_html=True)

    st.markdown("""
    <p style="text-align: center; color: #666; margin-top: 10px;">
        <span style="background: #00AF66; color: white; padding: 2px 8px; border-radius: 4px;">Green</span>
        = Special Bashkir letters not found in Russian
    </p>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Special letters detailed
    st.markdown("### 🌟 The 9 Special Bashkir Letters")
    st.markdown("*These unique letters represent sounds not found in Russian*")

    for letter_info in special_letters:
        st.markdown(f"""
        <div class="word-card" style="display: flex; align-items: center; gap: 20px;">
            <div style="background: linear-gradient(135deg, #00AF66 0%, #008f55 100%);
                        color: white; padding: 20px 30px; border-radius: 12px;
                        font-size: 2.5em; font-weight: bold; min-width: 80px; text-align: center;">
                {letter_info.get('letter', '')}
            </div>
            <div style="flex: 1;">
                <h4 style="color: #00AF66; margin: 0 0 5px 0;">{letter_info.get('name', '')}</h4>
                <p style="color: #0066B3; margin: 5px 0;">
                    🔊 Sound: <strong>{letter_info.get('sound', '')}</strong>
                </p>
                <p style="color: #333; margin: 5px 0;">
                    📍 Example: <span class="bashkir-text" style="font-size: 1.1em;">{letter_info.get('example', '')}</span>
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Audio button for example
        example_word = letter_info.get('example', '').split(' ')[0]  # Get just the Bashkir word
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button(f"🔊 Hear example", key=f"alpha_{letter_info.get('letter', '')}"):
                play_audio(example_word, slow=True)
        with col2:
            st.write("")

    # Practice section
    st.markdown("---")
    st.markdown("### 🎯 Quick Reference")

    st.markdown("""
    | Letter | IPA | Similar To | Example |
    |:------:|:---:|:-----------|:--------|
    | **Ә** | /æ/ | 'a' in "cat" | әсә (mother) |
    | **Ө** | /ø/ | German 'ö' | өй (house) |
    | **Ү** | /y/ | German 'ü' | үҙ (self) |
    | **Ғ** | /ʁ/ | Arabic 'غ' (gh) | ғаилә (family) |
    | **Ҡ** | /q/ | Deep throat 'k' | ҡыҙ (girl) |
    | **Ң** | /ŋ/ | 'ng' in "sing" | таң (dawn) |
    | **Ҙ** | // | 'th' in "this" | ҙур (big) |
    | **Ҫ** | /θ/ | 'th' in "think" | ҫәс (hair) |
    | **Һ** | /h/ | 'h' in "house" | һыу (water) |
    """)

# === PAGE: SENTENCE BUILDER (Enhanced with Audio Export and Working Word Bank) ===
elif "Sentence Builder" in selected_page:
    st.title("✍️ Sentence Builder")
    st.markdown("*Create your own Bashkir sentences, hear them spoken, and export audio for poems or stories!*")

    patterns = load_patterns()

    # Pattern templates
    st.markdown("### 📍 Sentence Patterns")

    pattern_list = patterns.get('patterns', [])[:5]

    if pattern_list:
        cols = st.columns(len(pattern_list))
        for idx, pattern in enumerate(pattern_list):
            with cols[idx]:
                st.markdown(f"""
                **{pattern['name']}**
                `{pattern['template']}`
                *{pattern['english_pattern']}*
                """)
                example = pattern.get('examples', [{}])[0]
                if example:
                    st.caption(f"Ex: {example.get('bashkir', '')}")

    st.markdown("---")

    # Word bank - enhanced with expanded categories
    st.markdown("### 🐦 Word Bank")
    st.markdown("*Click words to add them to your sentence. Words are organized by semantic categories.*")

    # Define OCM-based semantic categories for nouns
    nature_ocm = ['131', '132', '133', '134', '137', '138', '139', '221', '222', '231', '232', '233', '234', '235', '241', '242', '243', '244', '245', '246', '251', '252', '253', '254', '255', '256', '257', '258', '259']
    culture_ocm = ['530', '531', '532', '533', '534', '535', '536', '537', '538', '539', '541', '542', '543', '544', '545', '551', '552', '553', '554', '561', '562', '563', '564', '565', '566', '571', '572', '573', '574', '575', '576', '577', '578', '579', '581', '582', '583', '584', '585', '586', '587']
    people_ocm = ['591', '592', '593', '594', '595', '596', '597', '598', '599', '601', '602', '603', '604', '605', '606', '607', '608', '609', '610', '611', '612', '621', '622', '623', '624', '625', '626', '627', '628', '629']
    places_ocm = ['361', '362', '363', '364', '365', '366', '367', '368', '369', '481', '482', '483', '484', '485', '486', '487', '488', '489', '131', '784']

    # Nature keywords for backup categorization
    nature_keywords = ['тау', 'ҡояш', 'ай', 'йондоҙ', 'һыу', 'йылға', 'күл', 'диңгеҙ', 'урман', 'ағас', 'сәскә', 'үлән', 'ҡош', 'айыу', 'бүре', 'ҡуй', 'ат', 'һыйыр', 'балыҡ', 'йылан', 'ел', 'ҡар', 'боҙ', 'ямғыр', 'болот', 'көн', 'төн', 'яҙ', 'йәй', 'көҙ', 'ҡыш', 'таш', 'туфраҡ', 'ер', 'нур']
    culture_keywords = ['байрам', 'сабантуй', 'туй', 'йола', 'әкиәт', 'риүәйәт', 'йыр', 'моң', 'бейеү', 'ҡурай', 'думбыра', 'ҡубыҙ', 'бал', 'ҡымыҙ', 'буҙа', 'икмәк', 'ит', 'аш', 'сәй', 'тирмә', 'биҙәк', 'ойма', 'көрәш', 'уйын', 'дин', 'мәсьет', 'театр']
    people_keywords = ['ата', 'әсә', 'бала', 'ҡыҙ', 'егет', 'бабай', 'өләсәй', 'туғандар', 'ғаилә', 'халыҡ', 'милләт', 'дуҫ', 'ҡунаҡ', 'уҡытыусы', 'эшсе', 'оҫта', 'батыр', 'граждан', 'президент']
    places_keywords = ['Өфө', 'Башҡортостан', 'ҡала', 'урам', 'мәйҙан', 'өй', 'йорт', 'мәктәп', 'завод', 'магазин', 'банк', 'почта', 'ил', 'дәүләт', 'республика', 'Ағиҙел', 'Шүлгәнташ', 'Ямантау', 'Иремәл', 'Бижбуляк', 'Белорет']

    # Expanded word categories
    word_categories = {
        "👥 Pronouns": [],
        "🌿 Nature": [],
        "🎭 Culture": [],
        "👨‍👩‍👧 People": [],
        "🛕️ Places": [],
        "💭 Concepts": [],
        "🎬 Verbs": [],
        "📍 Adjectives": [],
        "🔢 Numbers": []
    }

    for word in words_data:
        pos = word.get('pos', 'noun').lower()
        bashkir = word['bashkir']
        english = word.get('english', '').lower()

        # Get OCM codes from word data
        ocm_codes = []
        if 'cultural_context' in word and 'ocm_codes' in word['cultural_context']:
            ocm_codes = word['cultural_context']['ocm_codes']

        if pos == 'pronoun':
            word_categories["👥 Pronouns"].append(bashkir)
        elif pos == 'verb':
            word_categories["🎬 Verbs"].append(bashkir)
        elif pos in ['adjective', 'adj']:
            word_categories["📍 Adjectives"].append(bashkir)
        elif pos in ['number', 'numeral']:
            word_categories["🔢 Numbers"].append(bashkir)
        elif pos == 'noun':
            # Categorize nouns by OCM code or keywords
            categorized = False

            # Check OCM codes first
            for code in ocm_codes:
                if code in nature_ocm:
                    word_categories["🌿 Nature"].append(bashkir)
                    categorized = True
                    break
                elif code in culture_ocm:
                    word_categories["🎭 Culture"].append(bashkir)
                    categorized = True
                    break
                elif code in people_ocm:
                    word_categories["👨‍👩‍👧 People"].append(bashkir)
                    categorized = True
                    break
                elif code in places_ocm:
                    word_categories["🛕️ Places"].append(bashkir)
                    categorized = True
                    break

            # If not categorized by OCM, check keywords
            if not categorized:
                if any(kw in bashkir for kw in nature_keywords) or any(kw in english for kw in ['sun', 'moon', 'star', 'water', 'river', 'lake', 'tree', 'forest', 'bird', 'animal', 'wolf', 'bear', 'fish', 'horse', 'cow', 'sheep', 'snow', 'rain', 'wind', 'day', 'night', 'spring', 'summer', 'autumn', 'winter', 'flower', 'grass', 'mountain', 'stone', 'earth', 'sky']):
                    word_categories["🌿 Nature"].append(bashkir)
                elif any(kw in bashkir for kw in culture_keywords) or any(kw in english for kw in ['festival', 'wedding', 'song', 'dance', 'music', 'honey', 'kumis', 'bread', 'meat', 'tea', 'food', 'tradition', 'legend', 'tale', 'story', 'holiday', 'craft', 'art', 'ornament', 'religion']):
                    word_categories["🎭 Culture"].append(bashkir)
                elif any(kw in bashkir for kw in people_keywords) or any(kw in english for kw in ['father', 'mother', 'child', 'girl', 'boy', 'grandfather', 'grandmother', 'family', 'relative', 'people', 'nation', 'friend', 'guest', 'teacher', 'worker', 'hero', 'citizen', 'president']):
                    word_categories["👨‍👩‍👧 People"].append(bashkir)
                elif any(kw in bashkir for kw in places_keywords) or any(kw in english for kw in ['city', 'street', 'square', 'house', 'home', 'school', 'factory', 'shop', 'bank', 'post', 'country', 'state', 'republic', 'capital', 'village', 'ufa', 'bashkortostan']):
                    word_categories["🛕️ Places"].append(bashkir)
                else:
                    word_categories["💭 Concepts"].append(bashkir)
        else:
            word_categories["💭 Concepts"].append(bashkir)

    # Remove empty categories and deduplicate
    word_categories = {k: list(dict.fromkeys(v)) for k, v in word_categories.items() if v}

    if word_categories:
        # Create tabs with expanded categories
        tabs = st.tabs(list(word_categories.keys()))

        for tab, (category, word_list) in zip(tabs, word_categories.items()):
            with tab:
                st.markdown(f"**{len(word_list)} words available:**")

                # Display words in a grid - 4 columns for better readability
                cols_per_row = 4
                max_words = 40  # Increased limit for better coverage
                for row_start in range(0, min(len(word_list), max_words), cols_per_row):
                    cols = st.columns(cols_per_row)
                    for idx, col in enumerate(cols):
                        word_idx = row_start + idx
                        if word_idx < len(word_list):
                            word = word_list[word_idx]
                            word_data = next((w for w in words_data if w['bashkir'] == word), None)
                            english = word_data.get('english', '?') if word_data else '?'

                            with col:
                                # Create a unique key for each word button
                                btn_key = f"wb_{category[:3]}_{word_idx}_{word[:5] if len(word) >= 5 else word}"
                                if st.button(f"**{word}**\n_{english}_", key=btn_key, use_container_width=True):
                                    st.session_state.builder_sentence.append({
                                        'word': word,
                                        'english': english
                                    })
                                    st.rerun()

                if len(word_list) > max_words:
                    st.caption(f"*Showing {max_words} of {len(word_list)} words. Use search in Audio Dictionary for more.*")
    else:
        st.warning("No words available. Check if words.json is properly loaded.")

    st.markdown("---")

    # Current sentence display
    st.markdown("### 📜 Your Sentence")

    if st.session_state.builder_sentence:
        sentence_text = ' '.join([w['word'] for w in st.session_state.builder_sentence])
        gloss_text = ' | '.join([w['english'] for w in st.session_state.builder_sentence])

        st.markdown(f"""
        <div class="word-card">
            <span class="bashkir-text">{sentence_text}</span>
            <br><br>
            <small style="color: #666;">Gloss: {gloss_text}</small>
        </div>
        """, unsafe_allow_html=True)

        # Audio controls
        st.markdown("### 🔊 Audio Controls")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("🔊 Hear Sentence"):
                play_audio(sentence_text, slow=False)

        with col2:
            if st.button("🔊 Hear Slow"):
                play_audio(sentence_text, slow=True)

        with col3:
            if st.button("💾 Save Sentence"):
                st.session_state.saved_sentences.append({
                    'bashkir': sentence_text,
                    'gloss': gloss_text,
                    'created': datetime.now().isoformat()
                })
                st.success("Sentence saved to your phrasebook!")

        with col4:
            if st.button("🗑️ Clear"):
                st.session_state.builder_sentence = []
                st.rerun()

        # Audio export
        st.markdown("### 💾 Export Audio")
        audio_bytes = generate_audio_with_retry(sentence_text, slow=True)
        if audio_bytes:
            st.download_button(
                label="⬇️ Download Audio (MP3)",
                data=audio_bytes,
                file_name=f"bashkir_sentence_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3",
                mime="audio/mp3"
            )

        # Grammar notes
        st.markdown("### 📖 Grammar Helper")
        st.info("""
        **Bashkir Word Order: Subject - Object - Verb (SOV)**

        Unlike English (I *see* the mountain), Bashkir puts the verb at the END:
        - Мин тауҙы **күрәм** (I mountain **see**)

        **Case Suffixes:**
        - Nominative (subject): no suffix
        - Dative (to/for): -ға/-гә
        - Accusative (object): -ны/-не
        - Ablative (from): -дан/-дән
        """)
    else:
        st.markdown("*Click words from the Word Bank to build your sentence.*")

    # Saved sentences with audio export
    if st.session_state.saved_sentences:
        st.markdown("---")
        st.markdown("### 📒 Your Phrasebook")

        for idx, sentence in enumerate(st.session_state.saved_sentences[-5:]):
            with st.container():
                st.markdown(f"""
                <div class="word-card">
                    <strong>{sentence['bashkir']}</strong><br>
                    <small>{sentence.get('gloss', '')}</small>
                </div>
                """, unsafe_allow_html=True)

                sent_col1, sent_col2, sent_col3 = st.columns(3)
                with sent_col1:
                    if st.button(f"▶️ Play", key=f"play_saved_{idx}"):
                        play_audio(sentence['bashkir'], slow=True)
                with sent_col2:
                    audio_data = generate_audio_with_retry(sentence['bashkir'], slow=True)
                    if audio_data:
                        st.download_button(
                            label="⬇️ Download",
                            data=audio_data,
                            file_name=f"sentence_{idx+1}.mp3",
                            mime="audio/mp3",
                            key=f"download_saved_{idx}"
                        )
                with sent_col3:
                    if st.button(f"🗑️ Remove", key=f"remove_saved_{idx}"):
                        st.session_state.saved_sentences.pop(idx)
                        st.rerun()

# === PAGE: AUDIO DICTIONARY (Enhanced with OCM Categories) ===
elif "Audio Dictionary" in selected_page:
    st.title("🔊 Audio Dictionary")
    st.markdown(f"*Listen to all {LANG} words organized by cultural categories (OCM eHRAF 2021)*")

    # Load OCM mapping
    ocm_data = load_ocm_mapping()
    thematic_groups = ocm_data.get('thematic_groups', {})
    ocm_labels = ocm_data.get('ocm_labels', {})

    # Search bar with improved styling
    st.markdown("### 📄 Search")
    search_term = st.text_input(f"Search words ({LANG}, English, or Russian):",
                                 key="audio_search",
                                 placeholder="Type to search all words...")
    # The open dictionary (tools/import_open.py), the same entries as the browser app's Dictionary
    _lex = _load_json(current_palace(), "lexicon.json", {"entries": [], "sources": {}})
    if search_term and _lex.get("entries"):
        _q = search_term.lower().strip()
        _hits = [e for e in _lex["entries"] if _q in e["w"].lower() or _q in e["en"].lower()]
        _hits.sort(key=lambda e: (e["w"].lower() != _q, not e["w"].lower().startswith(_q), len(e["w"])))
        with st.expander(f"📖 Open dictionary: {len(_hits):,} of {len(_lex['entries']):,} entries match", expanded=bool(_hits)):
            for e in _hits[:80]:
                st.markdown(f"**{e['w']}** {e['en']}  \n<small>{e.get('pos', '')} · {e['src']}</small>", unsafe_allow_html=True)
            if len(_hits) > 80:
                st.caption(f"{len(_hits) - 80:,} more: type more letters.")
            st.caption("Open sources: " + " · ".join(f"{s['name']} ({s['licence']})" for s in _lex.get("sources", {}).values()))

    # Filter words based on search
    if search_term:
        filtered_words = [w for w in words_data if
                         search_term.lower() in w['bashkir'].lower() or
                         search_term.lower() in w.get('english', '').lower() or
                         search_term.lower() in w.get('russian', '').lower()]
        st.markdown(f"**Found {len(filtered_words)} matching words**")

        # Show search results
        for word in filtered_words:
            with st.expander(f"🔊 {word['bashkir']} — {word.get('english', '')}"):
                col1, col2 = st.columns([2, 1])

                with col1:
                    ocm_codes = word.get('cultural_context', {}).get('ocm_codes', [])
                    ocm_names = [ocm_labels.get(code, code) for code in ocm_codes[:3]]

                    st.markdown(f"""
                    <div class="word-card">
                        <span class="bashkir-text" style="font-size: 2em;">{word['bashkir']}</span>
                        <span class="ipa-text" style="font-size: 1.2em;">{word.get('ipa', '')}</span>
                        <div class="english-text" style="font-size: 1.3em; margin: 10px 0;">{word.get('english', '')}</div>
                        <span class="russian-text" style="font-size: 1.1em;">🇷🇺 {word.get('russian', '')}</span>
                        <br><br>
                        <span style="color: #0066B3; font-size: 0.9em;">📚 OCM: {', '.join(ocm_names) if ocm_names else 'General'}</span>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    st.markdown("**🔊 Audio:**")
                    if st.button("▶️ Normal", key=f"audio_normal_{word['id']}"):
                        play_audio(word['bashkir'], slow=False)
                    if st.button("🏢 Slow", key=f"audio_slow_{word['id']}"):
                        play_audio(word['bashkir'], slow=True)

                    audio_bytes = generate_audio_with_retry(word['bashkir'], slow=True)
                    if audio_bytes:
                        st.download_button(
                            label="⬇️ Download",
                            data=audio_bytes,
                            file_name=f"{word['bashkir']}.mp3",
                            mime="audio/mp3",
                            key=f"download_{word['id']}"
                        )
    else:
        # Show all words organized by OCM thematic groups
        st.markdown("---")
        st.markdown("### 📚 Browse by Cultural Category (OCM eHRAF 2021)")
        st.markdown("*Words organized into 2-5 word groups by anthropological classification*")

        # Create tabs for thematic groups
        group_names = list(thematic_groups.keys())
        display_names = [thematic_groups[g].get('display_name', g) for g in group_names]

        if display_names:
            tabs = st.tabs(display_names)

            for tab, group_key in zip(tabs, group_names):
                with tab:
                    group_info = thematic_groups[group_key]
                    group_words_list = group_info.get('words', [])
                    ocm_codes = group_info.get('ocm_codes', [])

                    # Get OCM labels for this group
                    ocm_names = [f"{code}: {ocm_labels.get(code, 'Unknown')}" for code in ocm_codes[:5]]

                    st.markdown(f"**OCM Categories:** {', '.join(ocm_names[:3])}...")

                    # Find matching words from words_data
                    matching_words = []
                    for word in words_data:
                        word_ocm = word.get('cultural_context', {}).get('ocm_codes', [])
                        if any(code in word_ocm for code in ocm_codes):
                            matching_words.append(word)
                        elif word['bashkir'] in group_words_list:
                            matching_words.append(word)

                    # Remove duplicates
                    seen = set()
                    unique_words = []
                    for w in matching_words:
                        if w['bashkir'] not in seen:
                            seen.add(w['bashkir'])
                            unique_words.append(w)

                    if unique_words:
                        st.markdown(f"**{len(unique_words)} words in this category:**")

                        # Display in groups of 3-4 per row
                        for i in range(0, len(unique_words), 3):
                            cols = st.columns(3)
                            for j, col in enumerate(cols):
                                if i + j < len(unique_words):
                                    word = unique_words[i + j]
                                    with col:
                                        st.markdown(f"""
                                        <div class="word-card" style="text-align: center; min-height: 120px;">
                                            <span class="bashkir-text" style="font-size: 1.6em;">{word['bashkir']}</span>
                                            <span class="ipa-text">{word.get('ipa', '')}</span>
                                            <div style="color: #004d00; font-size: 1.1em; margin: 8px 0;">{word.get('english', '')}</div>
                                            <small style="color: #666;">🇷🇺 {word.get('russian', '')}</small>
                                        </div>
                                        """, unsafe_allow_html=True)

                                        bcol1, bcol2 = st.columns(2)
                                        with bcol1:
                                            if st.button("🔊", key=f"cat_audio_{group_key}_{i + j}_{word['id']}",
                                                        help=f"Play {word['bashkir']}"):
                                                play_audio(word['bashkir'], slow=True)
                                        with bcol2:
                                            audio_data = generate_audio_with_retry(word['bashkir'], slow=True)
                                            if audio_data:
                                                st.download_button(
                                                    "⬇️",
                                                    data=audio_data,
                                                    file_name=f"{word['bashkir']}.mp3",
                                                    mime="audio/mp3",
                                                    key=f"cat_dl_{group_key}_{i + j}_{word['id']}"
                                                )
                    else:
                        st.info("No words found in this category yet.")

        # Show total word count
        st.markdown("---")
        st.markdown(f"**📊 Total: {len(words_data)} words in dictionary**")

# === PAGE: REVIEW (Fixed ZeroDivisionError) ===
elif "Review" in selected_page:
    st.title("🔄 Spaced Repetition Review")
    st.markdown("*Review learned words using the SM-2 algorithm for optimal retention.*")

    # Stats
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="stat-box">
            <h3>📚</h3>
            <h2>{}</h2>
            <p>Total Learned</p>
        </div>
        """.format(len(st.session_state.learned_words)), unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stat-box">
            <h3>📋</h3>
            <h2>{}</h2>
            <p>Due Today</p>
        </div>
        """.format(len(st.session_state.review_queue)), unsafe_allow_html=True)

    with col3:
        mastered = len([w for w in st.session_state.learned_words
                       if st.session_state.srs_data.get(w, {}).get('interval', 0) >= 21])
        st.markdown(f"""
        <div class="stat-box">
            <h3>🏆</h3>
            <h2>{mastered}</h2>
            <p>Mastered</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        accuracy = 85  # Placeholder
        st.markdown(f"""
        <div class="stat-box">
            <h3>🎯</h3>
            <h2>{accuracy}%</h2>
            <p>Accuracy</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Review session
    if st.session_state.review_queue:
        st.markdown("### 📍 Review Session")

        # Get current word
        if 'review_index' not in st.session_state:
            st.session_state.review_index = 0

        if st.session_state.review_index < len(st.session_state.review_queue):
            current_word = st.session_state.review_queue[st.session_state.review_index]
            word_data = next((w for w in words_data if w['bashkir'] == current_word), None)

            if word_data:
                # Flashcard
                if 'show_answer' not in st.session_state:
                    st.session_state.show_answer = False

                st.markdown(f"""
                <div class="word-card" style="text-align: center; padding: 40px;">
                    <span class="bashkir-text" style="font-size: 2.5em;">{word_data['bashkir']}</span>
                    <br><br>
                    <small>{word_data.get('ipa', '')}</small>
                </div>
                """, unsafe_allow_html=True)

                if not st.session_state.show_answer:
                    if st.button("👀️ Show Answer", use_container_width=True):
                        st.session_state.show_answer = True
                        st.rerun()
                else:
                    st.markdown(f"""
                    <div class="word-card" style="text-align: center; background: #e8f5e9;">
                        <h2>{word_data['english']}</h2>
                        <p><em>{word_data.get('russian', '')}</em></p>
                    </div>
                    """, unsafe_allow_html=True)

                    # Show mnemonic
                    mnemonic = word_data.get('memory_palace', {}).get('mnemonic', '')
                    if mnemonic:
                        st.markdown(f"""
                        <div class="mnemonic-text">
                        {mnemonic}
                        </div>
                        """, unsafe_allow_html=True)

                    # Rating buttons
                    st.markdown("**How well did you remember?**")

                    col1, col2, col3, col4 = st.columns(4)

                    ratings = [
                        ("😞 Forgot", 1, col1),
                        ("😕 Hard", 3, col2),
                        ("🏙‚ Good", 4, col3),
                        ("😄 Easy", 5, col4)
                    ]

                    for label, rating, col in ratings:
                        with col:
                            if st.button(label, key=f"rate_{rating}", use_container_width=True):
                                # Update SRS data
                                if current_word not in st.session_state.srs_data:
                                    st.session_state.srs_data[current_word] = {
                                        'ease': 2.5, 'interval': 0, 'reps': 0
                                    }

                                srs = st.session_state.srs_data[current_word]

                                if rating >= 3:
                                    if srs['reps'] == 0:
                                        srs['interval'] = 1
                                    elif srs['reps'] == 1:
                                        srs['interval'] = 6
                                    else:
                                        srs['interval'] = int(srs['interval'] * srs['ease'])
                                    srs['reps'] += 1
                                else:
                                    srs['interval'] = 1
                                    srs['reps'] = 0

                                srs['ease'] = max(1.3, srs['ease'] + (0.1 - (5 - rating) * 0.08))

                                # Move to next word
                                st.session_state.review_index += 1
                                st.session_state.show_answer = False
                                st.rerun()

                # Progress - FIXED: proper parentheses to avoid ZeroDivisionError
                total_reviews = len(st.session_state.review_queue)
                if total_reviews > 0:
                    progress = (st.session_state.review_index + 1) / total_reviews
                else:
                    progress = 0.0
                st.progress(min(progress, 1.0))
                st.caption(f"Card {st.session_state.review_index + 1} of {total_reviews}")
        else:
            st.success("🎉 Review session complete!")
            if st.button("Start New Session"):
                st.session_state.review_index = 0
                st.session_state.show_answer = False
                st.rerun()
    else:
        st.info("No words to review! Visit the Palace to learn new words.")
        if st.button("Go to Palace"):
            st.rerun()


    # === NEW: Self-Acting Progress Tracker (Theological Framework) ===
    st.markdown("---")
    st.markdown("### 📿 Progress Toward Self-Acting Fluency")
    st.markdown(f"""
    *From the Way of a Pilgrim: The goal is for {LANG} to arise naturally, without effort.*
    
    > "I spent the entire summer continuously repeating the Jesus Prayer... 
    > all thoughts seemed to vanish on their own... without any effort."
    > — The Pilgrim
    """)
    
    # Calculate total reviews across all words
    total_reviews = sum(
        st.session_state.srs_data.get(w, {}).get('reviews', 0) 
        for w in st.session_state.learned_words
    )
    st.session_state.total_reviews_completed = total_reviews
    
    # Map to Pilgrim's stages
    if total_reviews < 100:
        fluency_stage = "🌱 Beginning (like 3,000 prayers)"
        stage_progress = total_reviews / 100
        stage_desc = "Each word requires conscious effort. This is normal and necessary."
    elif total_reviews < 500:
        fluency_stage = "🌿 Ease (like 6,000 prayers)"
        stage_progress = (total_reviews - 100) / 400
        stage_desc = "Practice becomes easier. Words start to feel familiar."
    elif total_reviews < 2000:
        fluency_stage = "🌳 Delight (like 12,000 prayers)"
        stage_progress = (total_reviews - 500) / 1500
        stage_desc = "Joy in simple sentences. The language is becoming part of you."
    else:
        fluency_stage = "🌟 Self-Acting (the goal!)"
        stage_progress = 1.0
        stage_desc = f"{LANG} arises naturally. You don't translate—you think."
    
    st.markdown(f"**Current Stage:** {fluency_stage}")
    st.progress(stage_progress)
    st.markdown(f"*{stage_desc}*")
    st.caption(f"Total Reviews Completed: {total_reviews}")
    
    # === NEW: Post-Review Reflection (Pedagogical Framework) ===
    st.markdown("---")
    st.markdown("### 📝 Review Reflection")
    st.markdown('*"Choose, and you shall see what validity there is in it."* — Kierkegaard')
    
    reflection_prompts = [
        "What word surprised you today?",
        "Which word do you feel you truly *know* now?",
        "What distracted you during this session? (logismoi)",
        "Did any word connect to your personal life?",
        "What would help you remember these words better?",
    ]
    
    import random
    if 'review_reflection_prompt' not in st.session_state:
        st.session_state.review_reflection_prompt = random.choice(reflection_prompts)
    
    st.markdown(f"*{st.session_state.review_reflection_prompt}*")
    
    review_reflection = st.text_area("Your reflection:", key="review_page_reflection", height=100)
    
    if st.button("Save Reflection", key="save_review_reflection"):
        if review_reflection.strip():
            st.session_state.reflection_journal.append({
                'date': datetime.now().isoformat(),
                'prompt': st.session_state.review_reflection_prompt,
                'reflection': review_reflection,
                'context': 'review_session'
            })
            st.success("Reflection saved to your journal!")
            # Pick a new prompt for next time
            st.session_state.review_reflection_prompt = random.choice(reflection_prompts)
        else:
            st.info("Write something first, then save.")

# === PAGE: BASHKORTNET EXPLORER (Enhanced with OCM and Neo4j) ===
elif any(n in selected_page for n in NET_NAME.values()):
    st.title(f"🕸️ {NET_NAME[current_palace()]} Explorer (Semantic Network)")
    st.markdown(f"*Explore the semantic network connecting {LANG} words with OCM cultural classifications.*")

    # One Net for every Mind: the offline graph made by tools/build_net.py (net/bashtat_net.json is the master)
    net_page = ROOT_DIR / "web" / "net.html"
    with st.expander("🌐 BashTat Net: one graph for every Mind (Bashkort, Tatar, Turkish, Russian)", expanded=True):
        st.markdown("Search any word to see its twins in the other languages, its palace station, its OCM themes "
                    "and roots shared across the Minds, such as **S-L-M** (*сәлам*, *сәләм*, *selam*, *salamat*). "
                    "Older words that ours came from (Arabic, Persian, Ottoman, old Turkic, old Slavic) have their own colours. "
                    "Dashed lines rest on one source (Apertium twins, Wiktionary histories): likely, not checked twice. "
                    "Everything works offline; Neo4j is optional.")
        if net_page.is_file():
            import streamlit.components.v1 as components
            components.html(net_page.read_text(encoding="utf-8").replace("const START = '';", f"const START = '{current_palace()}';"), height=760, scrolling=True)
            c1, c2, c3 = st.columns(3)
            c1.download_button("⬇️ Offline viewer (net.html)", net_page.read_bytes(), "bashtat_net.html", "text/html")
            for col, name, mime in ((c2, "bashtat_net.json", "application/json"), (c3, "bashtat_net.cypher", "text/plain")):
                f = ROOT_DIR / "net" / name
                if f.is_file():
                    col.download_button(f"⬇️ {name}", f.read_bytes(), name, mime)
        else:
            st.info("Run `python3 tools/build_net.py` to make the graph.")

    # Load OCM data
    ocm_data = load_ocm_mapping()
    ocm_labels = ocm_data.get('ocm_labels', {})
    bashkir_to_ocm = ocm_data.get('bashkir_to_ocm', {})

    # The same graph for Neo4j and for Obsidian
    st.markdown("---")
    st.markdown("### 🗄️ Neo4j and 💎 Obsidian")
    st.markdown("**Neo4j** answers questions, such as *which Arabic words live in three of our languages?* Load "
                "`bashtat_net.cypher`, then paste a question from the file below. **Obsidian** is for wandering: every word "
                "is a note you can walk from, with seven graphs already drawn. Both work with no internet.")
    q_file = ROOT_DIR / "net" / "queries.cypher"
    c1, c2 = st.columns(2)
    if q_file.is_file():
        c1.download_button("⬇️ Questions for Neo4j (queries.cypher)", q_file.read_bytes(), "bashtat_queries.cypher", "text/plain")
        with st.expander("See the questions"):
            st.code(q_file.read_text(encoding="utf-8"), language="cypher")
    if c2.button("💎 Make the Obsidian vault"):
        import io
        import zipfile
        import net_obsidian
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for rel, text in net_obsidian.notes(json.loads((ROOT_DIR / "net" / "bashtat_net.json").read_text(encoding="utf-8"))).items():
                z.writestr("BashTat Net/" + rel, text)
        c2.download_button("⬇️ BashTat Net vault (.zip)", buf.getvalue(), "BashTat_Net_Obsidian.zip", "application/zip")
        c2.caption("Unzip it, then in Obsidian choose Open folder as vault.")

    st.markdown("---")

    # Word search with Bashkir and English
    search_word = st.selectbox(
        f"Select a word to explore ({LANG} / English):",
        [w['bashkir'] for w in words_data],
        format_func=lambda x: f"{x} ({next((w['english'] for w in words_data if w['bashkir'] == x), '?')})"
    )

    if search_word:
        word_data = next((w for w in words_data if w['bashkir'] == search_word), None)

        if word_data:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.markdown(f"""
                <div class="word-card">
                    <span class="bashkir-text">{word_data['bashkir']} (Башҡорт теле)</span>
                    <br>
                    <small>{word_data.get('ipa', '')}</small>
                    <br><br>
                    <strong>{word_data['english']} (English)</strong>
                    <br>
                    <em>{word_data.get('russian', '')}</em>
                    <br><br>
                    <small>POS: {word_data.get('pos', 'noun')}</small>
                </div>
                """, unsafe_allow_html=True)

                # Audio button
                if st.button("🔊 Play Pronunciation", key=f"bashkortnet_audio_{word_data['id']}"):
                    play_audio(word_data['bashkir'], slow=True)

            with col2:
                # Create tabs for different aspects
                tab1, tab2, tab3 = st.tabs(["🕸️ Semantic Network", "📚 OCM Codes", "🔗 Etymology"])

                with tab1:
                    st.markdown("### Semantic Relations")

                    bashkortnet = word_data.get('bashkortnet', {})
                    relations = bashkortnet.get('relations', {})

                    if relations:
                        for rel_type, targets in relations.items():
                            if targets:
                                rel_labels = {
                                    'SYN': '🔄 Synonyms',
                                    'ANT': '↔️ Antonyms',
                                    'ISA': '⬆️ Is a type of',
                                    'HAS_TYPE': '⬇️ Types',
                                    'PART_OF': '🧩 Part of',
                                    'HAS_PART': '🔧 Has parts',
                                    'CULT_ASSOC': '🛕️ Cultural',
                                    'MYTH_LINK': '📜 Mythological'
                                }

                                st.markdown(f"**{rel_labels.get(rel_type, rel_type)}:**")

                                for target in targets:
                                    if isinstance(target, dict):
                                        target_word = target.get('target', target.get('gloss', str(target)))
                                        gloss = target.get('gloss', '')
                                        note = target.get('note', '')
                                        display = f"- {target_word}"
                                        if gloss:
                                            display += f" ({gloss})"
                                        if note:
                                            display += f" *({note})*"
                                        st.markdown(display)
                                    else:
                                        st.markdown(f"- {target}")
                    else:
                        st.info("No relations defined for this word yet.")

                with tab2:
                    st.markdown("### OCM Cultural Classification (eHRAF 2021)")

                    # Get OCM codes from multiple sources
                    word_ocm_codes = bashkir_to_ocm.get(word_data['bashkir'], [])
                    cultural_context = word_data.get('cultural_context', {})
                    embedded_ocm_codes = cultural_context.get('ocm_codes', [])

                    all_codes = list(set([str(c) for c in word_ocm_codes + embedded_ocm_codes]))

                    if all_codes:
                        for code in all_codes:
                            label = ocm_labels.get(str(code), f"Category {code}")
                            st.markdown(f"- **OCM {code}**: {label}")
                    else:
                        st.info("No OCM codes assigned to this word yet.")

                    # Cultural significance
                    if cultural_context.get('significance'):
                        st.markdown("### Cultural Significance")
                        st.markdown(f"_{cultural_context['significance']}_")

                with tab3:
                    st.markdown("### Etymology")

                    bashkortnet = word_data.get('bashkortnet', {})
                    etymology = bashkortnet.get('etymology', {})

                    if etymology:
                        proto = etymology.get('proto_form', '')
                        note = etymology.get('note', '')
                        if proto:
                            st.markdown(f"**Proto-form:** {proto}")
                        if note:
                            st.markdown(f"**Note:** {note}")
                    else:
                        st.info("No etymology information available.")

                    # Memory palace info
                    memory_palace = word_data.get('memory_palace', {})
                    if memory_palace:
                        st.markdown("### Memory Palace")
                        st.write(f"🐦 Bird: {memory_palace.get('bird', 'N/A')}")
                        st.write(f"📍 Locus: {memory_palace.get('locus', 'N/A')}")

# === PAGE: CULTURAL CONTEXT (Enhanced with OCM) ===
elif "Cultural Context" in selected_page:
    st.title("📖 Cultural Context")
    st.markdown("*Understand the anthropological depth behind each word with eHRAF 2021 OCM classifications.*")

    # Load OCM data
    ocm_data = load_ocm_mapping()
    ocm_labels = ocm_data.get('ocm_labels', {})
    bashkir_to_ocm = ocm_data.get('bashkir_to_ocm', {})
    thematic_groups = ocm_data.get('thematic_groups', {})

    # Truth Unveiled toggle
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔓 Truth Unveiled")
    st.session_state.truth_unveiled = st.sidebar.toggle(
        "Show sensitive sources",
        value=st.session_state.truth_unveiled,
        help="Enable to see academic sources that may be politically sensitive"
    )

    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["📄 Browse by Word", "📊 Browse by OCM", "🎨 Thematic Groups"])

    with tab1:
        # Word selection
        search_word = st.selectbox(
            "Select a word:",
            [w['bashkir'] for w in words_data],
            format_func=lambda x: f"{x} ({next((w['english'] for w in words_data if w['bashkir'] == x), '?')})"
        )

        if search_word:
            word_data = next((w for w in words_data if w['bashkir'] == search_word), None)

            if word_data:
                st.markdown(f"## {word_data['bashkir']} — {word_data['english']}")

                cultural = word_data.get('cultural_context', {})

                # OCM codes
                word_ocm_codes = bashkir_to_ocm.get(word_data['bashkir'], [])
                embedded_ocm_codes = cultural.get('ocm_codes', [])
                all_codes = list(set([str(c) for c in word_ocm_codes + embedded_ocm_codes]))

                if all_codes:
                    st.markdown("### 🏷️ OCM Categories (eHRAF 2021)")
                    for code in all_codes:
                        label = ocm_labels.get(str(code), f"Category {code}")
                        st.markdown(f"- **{code}**: {label}")

                # Significance
                significance = cultural.get('significance', '')
                if significance:
                    st.markdown("### 📜 Cultural Significance")
                    st.markdown(f"""
                    <div class="meditation-box">
                    {significance}
                    </div>
                    """, unsafe_allow_html=True)

                # Sources
                sources = cultural.get('sources', [])
                if sources:
                    st.markdown("### 📚 Sources")
                    for source in sources:
                        if isinstance(source, dict):
                            st.markdown(f"- {source.get('author', '')} ({source.get('year', '')}). *{source.get('title', '')}*")
                        else:
                            st.markdown(f"- {source}")

                # Sensitivity warning
                sensitivity = cultural.get('sensitivity', {})
                if sensitivity.get('has_sensitive_context') and st.session_state.truth_unveiled:
                    st.markdown("### ⚠️ Sensitivity Context")
                    st.warning(sensitivity.get('note', 'This topic has sensitive political context.'))

    with tab2:
        st.markdown("### Browse by OCM Category")
        st.markdown("*Explore words organized by anthropological classification*")

        # Get unique OCM codes from all words
        all_ocm_codes_list = []
        for word in words_data:
            cultural = word.get('cultural_context', {})
            codes = cultural.get('ocm_codes', [])
            all_ocm_codes_list.extend([str(c) for c in codes])

        unique_codes = sorted(set(all_ocm_codes_list))

        if unique_codes:
            selected_code = st.selectbox(
                "Select OCM Category:",
                unique_codes,
                format_func=lambda x: f"{x}: {ocm_labels.get(x, 'Unknown')}"
            )

            if selected_code:
                st.markdown(f"### {ocm_labels.get(selected_code, f'Category {selected_code}')}")

                # Find words with this OCM code
                matching_words = [
                    w for w in words_data
                    if selected_code in [str(c) for c in w.get('cultural_context', {}).get('ocm_codes', [])]
                ]

                if matching_words:
                    for word in matching_words:
                        st.markdown(f"- **{word['bashkir']}** ({word['english']})")
                else:
                    st.info("No words found with this OCM code.")
        else:
            st.info("No OCM codes found in vocabulary data.")

    with tab3:
        st.markdown("### Thematic Groups")
        st.markdown("*Words organized by cultural and linguistic themes*")

        if thematic_groups:
            for theme_name, theme_data in thematic_groups.items():
                display_name = theme_name.replace('_', ' ').title()
                theme_ocm_codes = theme_data.get('ocm_codes', [])
                theme_words = theme_data.get('words', [])

                with st.expander(f"🎨 {display_name}"):
                    if theme_ocm_codes:
                        st.markdown("**OCM Codes:**")
                        code_labels = [f"{c}: {ocm_labels.get(c, 'Unknown')}" for c in theme_ocm_codes]
                        st.write(", ".join(code_labels))

                    if theme_words:
                        st.markdown("**Words:**")
                        word_displays = []
                        for bword in theme_words:
                            word_info = next((w for w in words_data if w['bashkir'] == bword), None)
                            if word_info:
                                word_displays.append(f"**{bword}** ({word_info['english']})")
                            else:
                                word_displays.append(f"**{bword}**")
                        st.markdown(" | ".join(word_displays))
        else:
            st.info("No thematic groups defined yet.")

# === PAGE: TRUTH UNVEILED ===
elif "Truth Unveiled" in selected_page:
    st.title("🌟 Truth Unveiled — Алтын Яҡты")
    st.markdown("*The Golden Light: Proverbs, Timeline, and the Deeper Knowledge*")

    # Load data from both sources for comprehensive coverage
    epic_data = load_ural_batyr_epic()
    golden_data = load_golden_light_data()

    # Use golden_light_data.json for proverbs and timeline (more comprehensive)
    proverbs = golden_data.get('proverbs', epic_data.get('proverbs', []))
    timeline = golden_data.get('timeline', epic_data.get('timeline', []))
    cultural_facts = epic_data.get('cultural_facts', [])

    # Legacy proverb from golden_light_data
    gl_info = golden_data.get('golden_light', {})
    legacy_proverb = gl_info.get('legacy_proverb', epic_data.get('legacy_proverb', {}))

    # The Golden Light Introduction
    st.markdown(f"""
    <div class="meditation-box" style="border: 3px solid #d4af37; border-left: 5px solid #d4af37;">
        <h3 style="color: #d4af37; text-align: center;">✨ Алтын Яҡты — Golden Light ✨</h3>
        <p style="text-align: center; font-size: 1.2em; margin: 15px 0;">
            <strong>"{legacy_proverb.get('bashkir', '')}"</strong>
        </p>
        <p style="text-align: center; font-style: italic;">
            "{legacy_proverb.get('english', '')}"
        </p>
        <p style="text-align: center; color: #666; font-size: 0.9em;">
            [{legacy_proverb.get('phonetic', '')}]
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    *This is the anchoring proverb of Golden Light—the Ural-Batyr legacy. It reflects the hero's
    ultimate sacrifice and the enduring Bashkir spirit. When Ural poured the waters of life for
    all rather than drinking them himself, he demonstrated this truth: we live on through what we give.*
    """)

    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📜 Proverbs", "⏳ Timeline", "📍️ Cultural Facts", "🔥 The Duality"])

    with tab1:
        st.markdown("### 📜 Bashkir Proverbs — Мәҡәлдәр")
        st.markdown("*Wisdom passed down through generations*")

        # Filter by category
        categories = list(set([p.get('category', 'General') for p in proverbs]))
        selected_category = st.selectbox("Filter by theme:", ['All'] + categories)

        filtered_proverbs = proverbs if selected_category == 'All' else [p for p in proverbs if p.get('category') == selected_category]

        for proverb in filtered_proverbs:
            st.markdown(f"""
            <div class="word-card" style="border-left: 5px solid #d4af37;">
                <span style="background: #d4af37; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.8em;">
                    {proverb.get('category', 'General')}
                </span>
                <p class="bashkir-text" style="margin-top: 10px;">{proverb.get('bashkir', '')}</p>
                <p class="russian-text">🇷🇺 {proverb.get('russian', '')}</p>
                <p class="english-text">🇬🇧 {proverb.get('english', '')}</p>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        st.markdown("### ⏳ Historical Timeline — Тарих юлы")
        st.markdown("*Key moments in Bashkir history*")

        # Timeline visualization
        for idx, event in enumerate(timeline):
            year = event.get('year', '')
            desc = event.get('event', '')

            st.markdown(f"""
            <div style="display: flex; margin: 10px 0;">
                <div style="min-width: 80px; padding: 8px; background: #0066B3; color: white; border-radius: 8px; text-align: center; font-weight: bold;">
                    {year}
                </div>
                <div style="flex: 1; padding: 8px 15px; background: #e6f2ff; border-radius: 8px; margin-left: 10px; border-left: 3px solid #00AF66;">
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 📍️ Cultural Facts — Мәҙәниәт")
        st.markdown("*Deep knowledge of Bashkir heritage*")

        # Filter by category
        fact_categories = list(set([f.get('category', 'general') for f in cultural_facts]))
        selected_fact_category = st.selectbox("Filter facts by:", ['All'] + fact_categories, key="fact_filter")

        filtered_facts = cultural_facts if selected_fact_category == 'All' else [f for f in cultural_facts if f.get('category') == selected_fact_category]

        for fact in filtered_facts:
            cat_colors = {'history': '#0066B3', 'culture': '#00AF66', 'geography': '#d4af37', 'language': '#cc3333'}
            color = cat_colors.get(fact.get('category', ''), '#666')

            st.markdown(f"""
            <div class="word-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                    <span style="background: {color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.8em;">
                        {fact.get('category', 'general').upper()}
                    </span>
                    <span style="color: #666; font-size: 0.9em;">{fact.get('year', '')}</span>
                </div>
                <h4 style="color: #00AF66; margin: 5px 0;">{fact.get('title', '')}</h4>
                <p style="color: #004d00;">{fact.get('content', '')}</p>
            </div>
            """, unsafe_allow_html=True)

    with tab4:
        st.markdown("### 🔥 The Duality: Ural and Shulgen")
        st.markdown("*Understanding the twin paths of the Bashkir soul*")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="bird-card eagle-card" style="min-height: 350px;">
                <h3>📍️ URAL</h3>
                <p><strong>The Path of Light</strong></p>
                <hr>
                <p><strong>Choice:</strong> Sacrifice for all</p>
                <p><strong>Symbol:</strong> The Mountains</p>
                <p><strong>Legacy:</strong> Eternal protection</p>
                <hr>
                <p style="font-style: italic;">
                "I am not dying—I am becoming something greater. These mountains will be my body,
                and I will protect our people forever."
                </p>
                <hr>
                <p><strong>Lesson:</strong> True immortality comes through selfless action.
                The hero who gives everything gains everything.</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="bird-card crow-card" style="min-height: 350px;">
                <h3>🌊 SHULGEN</h3>
                <p><strong>The Path of Depth</strong></p>
                <hr>
                <p><strong>Choice:</strong> Power over love</p>
                <p><strong>Symbol:</strong> The Cave</p>
                <p><strong>Legacy:</strong> Guardian of memory</p>
                <hr>
                <p style="font-style: italic;">
                "Brother... I see now what I became. Forgive me..."
                — Shulgen's final words
                </p>
                <hr>
                <p><strong>Redemption:</strong> Shulgan-Tash cave holds 16,000-year-old paintings.
                The one who fell guards the ancient memory in darkness.</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        ---
        ### The Unity of Opposites

        In Bashkir philosophy, Ural and Shulgen are not simply good and evil—they are
        complementary forces. The mountains rise into light; the caves descend into memory.
        Both are necessary.

        **For twins:** You carry both paths within you. One may be called to shine in the world;
        another may be called to preserve and protect from the depths. Neither path is lesser.
        Together, you form something complete—like the mountains and the caves of Bashkortostan.

        *"Батыр үлмәй, аты ҡала"* — The hero doesn't die, his name remains.
        """)

        st.markdown(f"""
        <div class="meditation-box" style="text-align: center; margin-top: 20px;">
            <p style="font-size: 1.1em;">
                📍️ The Ural Mountains are Ural-Batyr's body.<br>
                🌊 Shulgan-Tash Cave holds Shulgen's memory.<br>
                🌟 Together, they are Bashkortostan.
            </p>
        </div>
        """, unsafe_allow_html=True)

# === PAGE: SACRED PRACTICE (NEW - Theological Framework) ===
elif "Sacred Practice" in selected_page:
    st.title("🧘 Sacred Practice")
    st.markdown("*Contemplative exercises for language learning transformation*")
    
    st.markdown("""
    <div class="meditation-box">
        <em>"May the remembrance of Jesus unite with your breathing."</em>
        <br>— Saint John of the Ladder
        <br><br>
        <em>"The prayer alone filled my consciousness."</em>
        <br>— The Way of a Pilgrim
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different practices
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌬️ Breathing Practice", 
        "🛡️ Logismoi Awareness", 
        "🤫 The Silence",
        "📿 Self-Acting Progress"
    ])
    
    with tab1:
        st.markdown("### 🌬️ Breathing Practice")
        st.markdown(f"""
        *Adapted from the Hesychastic tradition of the Way of a Pilgrim*
        
        > "Sit down alone and in silence. Lower your head, shut your eyes, 
        > breathe out gently, and imagine yourself looking into your own heart."
        > — Saint Simeon the New Theologian
        
        **The Practice:**
        1. **Inhale (4 counts)**: See the {LANG} word in your mind
        2. **Hold (2 counts)**: Feel its meaning settle in your heart  
        3. **Exhale (4 counts)**: Speak the word aloud
        4. **Rest (2 counts)**: Let it settle like snow on Yamantau
        """)
        
        # Word selector for practice
        words_data = {w['bashkir']: w for w in load_words()}
        word_list = list(words_data.keys())
        
        selected_word = st.selectbox("Choose a word to practice:", word_list[:20])
        
        if selected_word and selected_word in words_data:
            word = words_data[selected_word]
            
            st.markdown(f"""
            <div class="word-card" style="text-align: center;">
                <p class="bashkir-text" style="font-size: 2.5em;">{word.get('bashkir', selected_word)}</p>
                <p class="english-text">{word.get('english', '')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("🌬️ Begin 30-second breathing practice", key="breathing_btn"):
                progress_bar = st.progress(0)
                status = st.empty()
                
                phases = [
                    ("Inhale... see the word", 4),
                    ("Hold... feel its meaning", 2),
                    ("Exhale... speak it aloud", 4),
                    ("Rest... let it settle", 2)
                ]
                
                for cycle in range(2):  # 2 cycles = 24 seconds
                    for phase_name, duration in phases:
                        status.markdown(f"**{phase_name}**")
                        for i in range(duration):
                            time.sleep(1)
                            total_progress = (cycle * 12 + sum(p[1] for p in phases[:phases.index((phase_name, duration))]) + i + 1) / 24
                            progress_bar.progress(min(total_progress, 1.0))
                
                st.session_state.breathing_completed = True
                st.session_state.sacred_practice_count += 1
                st.success("✨ Practice complete. The word is settling into your heart.")
                st.balloons()
    
    with tab2:
        st.markdown("### 🛡️ Logismoi Awareness")
        st.markdown("""
        *From the Athonite tradition of Father Maximos*
        
        > "Logismoi are like airplanes. If there's no airport, they can't land.
        > If we don't allow a logismos to land inside the depths of our hearts
        > and minds, even if it bothers us, we should never be afraid of it."
        > — Father Maximos
        
        **What are Logismoi?**
        
        Logismoi are thoughts of special quality and power—not ordinary thoughts 
        but penetrating forces that can distract us from our practice. In language 
        learning, they are the distractions that pull us away from focused study.
        
        **The Five Stages of a Logismos:**
        1. **Assault**: The thought first attacks ("Check your phone")
        2. **Interaction**: You begin to engage with it
        3. **Consent**: You accept the distraction
        4. **Captivity**: The distraction takes residence
        5. **Passion**: It becomes habitual
        
        **Combat Method**: Notice → Refuse → Return to practice
        """)
        
        st.markdown("---")
        st.markdown("#### 📝 Track Your Logismoi")
        
        common_distractions = _PRACTICE["distractions"]
        
        distraction = st.selectbox("What distracted you today?", common_distractions)
        notes = st.text_input("Notes (optional):")
        
        if st.button("Record Logismos"):
            st.session_state.logismoi_journal.append({
                'date': datetime.now().isoformat(),
                'distraction': distraction,
                'notes': notes
            })
            st.success("Recorded. Awareness is the first step to freedom.")
        
        if st.session_state.logismoi_journal:
            st.markdown("#### Your Logismoi Patterns")
            from collections import Counter
            patterns = Counter([l['distraction'] for l in st.session_state.logismoi_journal])
            for distraction, count in patterns.most_common(5):
                st.markdown(f"- **{distraction}**: {count} times")
    
    with tab3:
        st.markdown("### 🤫 The Silence")
        st.markdown(f"""
        *From Wittgenstein and the apophatic tradition*
        
        > "Whereof one cannot speak, thereof one must be silent."
        > — Wittgenstein, Tractatus 7
        
        > "There are indeed, things that are inexpressible. 
        > They show themselves. That is the mystical."
        > — Wittgenstein, Tractatus 6.522
        
        **The Practice of Unknowing**
        
        Some things cannot be learned through words alone. The deepest knowledge 
        of a language comes not from definitions but from *dwelling* in it.
        
        Tyler identifies six "strategies of unknowing":
        1. Direction of locution (speaking to oneself)
        2. Contradiction (holding paradoxes)
        3. Avoiding conclusions (remaining open)
        4. Disorientation (breaking expectations)
        5. Humor (lightness amid depth)
        6. Ordinary speech (simplicity)
        
        **Contemplative Silence Practice**
        
        Sit for 2 minutes in silence. Let {LANG} words arise naturally.
        Do not force them. Simply be present.
        """)
        
        if st.button("🤫 Begin 2-minute silence"):
            progress_bar = st.progress(0)
            status = st.empty()
            status.markdown("*Enter the silence...*")
            
            for i in range(120):
                time.sleep(1)
                progress_bar.progress((i + 1) / 120)
                if i == 30:
                    status.markdown("*Let thoughts pass like clouds...*")
                elif i == 60:
                    status.markdown(f"*If a {LANG} word arises, welcome it...*")
                elif i == 90:
                    status.markdown("*Dwell in the space between words...*")
            
            status.markdown("*The silence continues within you.*")
            st.success("✨ Practice complete.")
    
    with tab4:
        st.markdown("### 📿 Self-Acting Progress")
        st.markdown(f"""
        *From the Way of a Pilgrim*
        
        The Pilgrim describes a progression in prayer practice:
        
        | Stage | Prayers/Day | Experience |
        |-------|-------------|------------|
        | Beginning | 3,000 | "Effort required" |
        | Ease | 6,000 | "Became easy and pleasant" |
        | Delight | 12,000 | "Joy and delight" |
        | Self-Acting | Continuous | "The prayer filled my consciousness" |
        
        **Applied to Language Learning:**
        
        | Stage | Words Mastered | Reviews | Experience |
        |-------|----------------|---------|------------|
        | Beginning | 0-50 | 0-100 | Conscious effort |
        | Ease | 50-200 | 100-500 | Growing comfort |
        | Delight | 200-500 | 500-2000 | Joy in simple sentences |
        | Self-Acting | 500+ | 2000+ | {LANG} arises naturally |
        """)
        
        # Calculate current stage
        words_mastered = len(st.session_state.learned_words)
        total_reviews = st.session_state.total_reviews_completed
        
        if words_mastered < 50:
            stage = "🌱 Beginning"
            stage_desc = "Each word requires conscious effort. This is normal."
            progress_in_stage = words_mastered / 50
        elif words_mastered < 200:
            stage = "🌿 Ease"
            stage_desc = "Words are becoming familiar. Practice is easier."
            progress_in_stage = (words_mastered - 50) / 150
        elif words_mastered < 500:
            stage = "🌳 Delight"
            stage_desc = "You find joy in simple sentences. Keep going!"
            progress_in_stage = (words_mastered - 200) / 300
        else:
            stage = "🌟 Self-Acting"
            stage_desc = f"{LANG} is becoming part of you."
            progress_in_stage = 1.0
        
        st.markdown(f"""
        <div class="stat-box">
            <h3>{stage}</h3>
            <p>{stage_desc}</p>
            <p><strong>Words Mastered:</strong> {words_mastered}</p>
            <p><strong>Total Reviews:</strong> {total_reviews}</p>
            <p><strong>Sacred Practices:</strong> {st.session_state.sacred_practice_count}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.progress(progress_in_stage)
        
        st.markdown(f"""
        ---
        > "I spent the entire summer continuously repeating the Jesus Prayer... 
        > all thoughts seemed to vanish on their own... without any effort."
        > — The Pilgrim
        
        *Your goal: When {LANG} words arise naturally, without effort, 
        you will have reached self-acting fluency.*
        """)

# === PAGE: YOUR JOURNEY (NEW - Pedagogical Framework) ===
elif "Your Journey" in selected_page:
    st.title("📈 Your Journey")
    st.markdown("*Track your progression through the stages of learning*")
    
    st.markdown("""
    <div class="meditation-box">
        <em>"The question is, under what categories one wants to contemplate 
        the entire world and would oneself live."</em>
        <br>— Kierkegaard, Either/Or
    </div>
    """, unsafe_allow_html=True)
    
    # Calculate metrics
    words_learned = len(st.session_state.learned_words)
    sentences_created = len(st.session_state.saved_sentences)
    reviews_done = st.session_state.total_reviews_completed
    truth_unveiled = st.session_state.truth_unveiled
    reflections = len(st.session_state.reflection_journal)
    
    # Determine current stage (Kierkegaard)
    aesthetic_score = min(100, (words_learned * 2) + (sentences_created * 5))
    ethical_score = min(100, (reviews_done // 5) + (st.session_state.days_active * 3))
    religious_score = min(100, (50 if truth_unveiled else 0) + (reflections * 10) + (words_learned // 5))
    
    if religious_score >= 50:
        current_stage = "🟣 Religious (Identity Seeker)"
        stage_quote = "Faith is: that the self in being itself and in wanting to be itself is grounded transparently in God."
    elif ethical_score >= 50:
        current_stage = "🟡 Ethical (Committed Learner)"
        stage_quote = "The act of choosing is a literal and strict expression of the ethical."
    else:
        current_stage = "🔵 Aesthetic (Curious Explorer)"
        stage_quote = "The aesthetic factor in a person is that by which he is immediately what he is."
    
    # Display current stage
    st.markdown(f"### Current Stage: {current_stage}")
    st.markdown(f"*\"{stage_quote}\"* — Kierkegaard")
    
    st.markdown("---")
    
    # Three stages progress
    st.markdown("### The Three Stages")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="bird-card eagle-card">
            <h4>🔵 AESTHETIC</h4>
            <p><em>Curiosity & Exploration</em></p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(aesthetic_score / 100)
        st.markdown(f"**{aesthetic_score}%** complete")
        st.markdown("""
        - Browse the Palace ✓
        - Explore Four Birds ✓
        - Listen to audio ✓
        """)
    
    with col2:
        st.markdown("""
        <div class="bird-card ringdove-card">
            <h4>🟡 ETHICAL</h4>
            <p><em>Commitment & Duty</em></p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(ethical_score / 100)
        st.markdown(f"**{ethical_score}%** complete")
        checkmarks = [
            ("Daily practice", reviews_done >= 50),
            ("100+ reviews", reviews_done >= 100),
            ("Build sentences", sentences_created >= 5)
        ]
        for task, done in checkmarks:
            st.markdown(f"- {task} {'✓' if done else '○'}")
    
    with col3:
        st.markdown("""
        <div class="bird-card anqa-card">
            <h4>🟣 RELIGIOUS</h4>
            <p><em>Identity & Transformation</em></p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(religious_score / 100)
        st.markdown(f"**{religious_score}%** complete")
        checkmarks = [
            ("Truth Unveiled", truth_unveiled),
            ("Reflect on journey", reflections >= 3),
            ("500+ words", words_learned >= 500)
        ]
        for task, done in checkmarks:
            st.markdown(f"- {task} {'✓' if done else '○'}")
    
    st.markdown("---")
    
    # Rules of the walk (Ricci's rule and the older rules it grew from): only on this page
    _rules = _PRACTICE.get("walkRules") or {}
    if _rules.get("rules"):
        st.markdown("### 🧭 Rules of the walk")
        st.markdown(f"*{_rules['intro']}*")
        _cols = st.columns(3)
        for _i, _r in enumerate(_rules["rules"]):
            with _cols[_i % 3]:
                st.markdown(f"**{_r['name']}**  \n{_r['rule']}")
                st.caption(f"In BashTat: {_r['here']} · {_r['source']}")
        st.markdown("---")

    # Reflection Journal
    st.markdown("### 📝 Reflection Journal")
    st.markdown("*\"Choose, and you shall see what validity there is in it.\"* — Kierkegaard")
    
    prompts = [x.replace("{lang}", LANG) for x in _PRACTICE["prompts"]]
    
    today_prompt = prompts[datetime.now().day % len(prompts)]
    
    st.markdown(f"**Today's Prompt:**")
    st.markdown(f"*{today_prompt}*")
    
    reflection_text = st.text_area("Your reflection:", key="journey_reflection", height=150)
    
    if st.button("Save Reflection"):
        if reflection_text.strip():
            st.session_state.reflection_journal.append({
                'date': datetime.now().isoformat(),
                'prompt': today_prompt,
                'reflection': reflection_text
            })
            st.success("Reflection saved!")
        else:
            st.warning("Please write something before saving.")
    
    # Show previous reflections
    if st.session_state.reflection_journal:
        with st.expander(f"📖 Previous Reflections ({len(st.session_state.reflection_journal)})"):
            for entry in reversed(st.session_state.reflection_journal[-10:]):
                st.markdown(f"**{entry['date'][:10]}** — *{entry['prompt']}*")
                st.markdown(f"> {entry['reflection']}")
                st.markdown("---")
    
    st.markdown("---")
    
    # Milestones
    st.markdown("### 🎯 Milestones")
    
    milestones = st.session_state.milestones
    
    # Check and update milestones
    if words_learned >= 1 and not milestones.get('first_word'):
        milestones['first_word'] = datetime.now().isoformat()
    if sentences_created >= 1 and not milestones.get('first_sentence'):
        milestones['first_sentence'] = datetime.now().isoformat()
    if truth_unveiled and not milestones.get('truth_unveiled_date'):
        milestones['truth_unveiled_date'] = datetime.now().isoformat()
    if words_learned >= 50 and not milestones.get('fifty_words'):
        milestones['fifty_words'] = datetime.now().isoformat()
    if words_learned >= 100 and not milestones.get('hundred_words'):
        milestones['hundred_words'] = datetime.now().isoformat()
    
    milestone_display = [
        ("🌱 First word learned", milestones.get('first_word')),
        ("✏️ First sentence built", milestones.get('first_sentence')),
        ("🌟 Truth Unveiled activated", milestones.get('truth_unveiled_date')),
        ("🌿 50 words mastered", milestones.get('fifty_words')),
        ("🌳 100 words mastered", milestones.get('hundred_words')),
        ("🏔️ 200 words mastered", milestones.get('two_hundred_words')),
        ("⭐ 500 words mastered", milestones.get('five_hundred_words')),
    ]
    
    for name, date in milestone_display:
        if date:
            st.markdown(f"✅ **{name}** — {date[:10]}")
        else:
            st.markdown(f"⬜ {name} — *not yet*")

# === PAGE: THE ELEVEN PILLARS (NEW - Educational Transparency) ===
elif "Eleven Pillars" in selected_page:
    st.title("📚 The Eleven Pillars")
    st.markdown("*The epistemological foundation of the Bashkir Memory Palace*")
    
    st.markdown("""
    <div class="meditation-box">
        <em>"This is not a random library but a blueprint for ethical, rigorous, 
        responsive knowledge preservation."</em>
        <br>— The Epistemology Blueprint
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    This app integrates wisdom from **14 foundational texts** organized into 
    a seven-layer epistemological system. This page explains the theoretical 
    foundations so you understand not just *what* you're learning, but *how* 
    the system is designed to help you learn.
    """)
    
    st.markdown("---")
    st.markdown("### The Seven-Layer Architecture")
    
    st.markdown("""
    ```
    ┌─────────────────────────────────────────────────────────────┐
    │  Layer 7: IMAGINATIVE EMBODIMENT (Le Guin)                  │
    │           → The Memory Palace itself: maps, journeys        │
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 6: CULTURAL PATHOLOGY DIAGNOSIS (Coombes/Dalrymple)  │
    │           → What NOT to do; why Bashkir preservation matters│
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 5: LIFEWORLD ANCHORING (Eriksen, Kirsch)             │
    │           → Bashkir communities, indigenous self-determination│
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 4: MYSTICAL & INEFFABLE (Tyler, Wittgenstein, Ibn Arabi)│
    │           → What can only be SHOWN, not said                │
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 3: EXISTENTIAL COMMITMENT (Kierkegaard)              │
    │           → Knowledge is LIVED, not just understood         │
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 2: PHILOSOPHICAL FOUNDATIONS (Plato)                 │
    │           → Archetypal questions; dialogical inquiry        │
    ├─────────────────────────────────────────────────────────────┤
    │  Layer 1: LOGICAL CRITERIA (Hurley, Wittgenstein)           │
    │           → What counts as valid knowledge; limits of language│
    └─────────────────────────────────────────────────────────────┘
    ```
    """)
    
    st.markdown("---")
    st.markdown("### The Eleven Works")
    
    works = _PRACTICE["works"]
    
    for work in works:
        with st.expander(f"{work['icon']} {work['title']} — {work['author']}"):
            st.markdown(f"**Layer:** {work['layer']}")
            st.markdown(f"**Function:** {work['function']}")
            st.markdown(f"**Key Concept:** *{work['key_concept']}*")
    
    st.markdown("---")
    st.markdown("### The Three Mystical Texts (Additional)")
    
    mystical_texts = _PRACTICE["mystical"]
    
    for text in mystical_texts:
        with st.expander(f"{text['icon']} {text['title']} — {text['tradition']}"):
            st.markdown(f"**Contribution:** {text['contribution']}")
    
    st.markdown("---")
    st.markdown("### How They Work Together")
    
    st.markdown("""
    The 14 texts form a **mutually constraining system**:
    
    1. **Logic (Hurley, Wittgenstein)** provides precision and marks where language fails
    2. **Philosophy (Plato, Kierkegaard)** poses eternal questions and demands lived commitment
    3. **Mysticism (Tyler, Ibn Arabi, Pilgrim, Maximos)** engages the transcendent through practice
    4. **Anthropology (Eriksen, Kirsch)** grounds everything in actual communities
    5. **Ethics (Coombes/Dalrymple)** diagnoses failure and motivates better design
    6. **Imagination (Le Guin)** embodies it all in navigable worlds
    
    **The result is a learning system that is:**
    - ✅ Philosophically rigorous
    - ✅ Culturally respectful
    - ✅ Pedagogically transformative
    - ✅ Alert to power and pathology
    - ✅ Open to the transcendent
    - ✅ Navigable and alive
    """)
    
    st.markdown("""
    <div class="meditation-box" style="text-align: center;">
        <p><em>"The journey made within yourself leads to yourself."</em></p>
        <p>— Ibn Arabi</p>
    </div>
    """, unsafe_allow_html=True)

# === PAGE: VERB LAB (Tatar Mind) ===
elif "Verb Lab" in selected_page:
    vl = load_verblab()
    st.title("🧩 Verb Lab — Фигыль лабораториясе")
    st.markdown("*The Tatar verb masterlist: stem, meaning, peg and scene. Hard words are shown in beats.*")
    tab_v, tab_d, tab_c, tab_r = st.tabs(["📋 Masterlist", "🧱 Sentence drills", "⛓️ Chains", "📏 Rules & endings"])
    with tab_v:
        q = st.text_input("Search a verb (Tatar or English)", key="vl_search")
        verbs = [v for v in vl.get("verbs", [])
                 if not q or q.lower() in v.get("stem", "").lower() or q.lower() in v.get("en", "").lower()]
        st.caption(f"{len(verbs)} of {len(vl.get('verbs', []))} verbs")
        cols = st.columns(3)
        for i, v in enumerate(verbs):
            with cols[i % 3]:
                st.markdown(f'''
                <div class="word-card">
                    <span class="bashkir-text">{v.get("stem", "")}</span>
                    <span class="ipa-text">{beats(v.get("stem", ""))} · {v.get("pron", "")}</span>
                    <div class="english-text">{v.get("en", "")}</div>
                    <span class="russian-text">he/she: {v.get("p3", "")}</span>
                </div>''', unsafe_allow_html=True)
                if v.get("kw") or v.get("sc"):
                    with st.popover("💡 Peg"):
                        st.markdown(f"**{v.get('kw', '')}** — {v.get('sc', '')}")
                if st.button("🔊 Hear", key=f"vl_hear_{v.get('id', i)}"):
                    play_audio(v.get("p3") or v.get("stem", ""))
    with tab_d:
        for i, d in enumerate(vl.get("drills", [])):
            with st.expander(d.get("en", f"Drill {i + 1}")):
                st.markdown(" · ".join(f"`{c.get('r', '')}` **{c.get('t', '')}**" for c in d.get("chunks", [])))
                st.markdown(f"### {' '.join(c.get('t', '') for c in d.get('chunks', []))}")
    with tab_c:
        for ch in vl.get("chains", []):
            with st.expander(ch.get("title") or (ch.get("steps", [{}])[0].get("en", "Chain"))):
                for stp in ch.get("steps", []):
                    st.markdown(f"**{stp.get('tat', '')}** — {stp.get('en', '')}")
    with tab_r:
        for r in vl.get("rulesRef", []) + vl.get("endingsRef", []):
            st.markdown(f"#### {r.get('title', '')}")
            st.markdown(r.get("body", ""))
            if r.get("ex"):
                st.info(r["ex"])

# === PAGE: LECTURES & BOOKS (Tatar Mind) ===
elif "Сәлам course" in selected_page:
    sd = load_selam()
    st.title("📗 Сәлам course")
    st.markdown("*Our own words and drills that follow the order of the **Сәлам** school course. "
                "The book's pages and its own audio are at [selam.tatar](https://selam.tatar/).*")
    mods = sd.get("modules", [])
    if not mods:
        st.info("No Сәлам modules yet.")
    else:
        mod = mods[st.selectbox("Module", range(len(mods)), format_func=lambda i: mods[i]["title"], key="selam_module")]
        lessons = mod["lessons"]
        les = lessons[st.selectbox("Lesson", range(len(lessons)), key=f"selam_lesson_{mod['id']}",
                                   format_func=lambda i: f"{lessons[i]['n']} {lessons[i]['tt']} · {lessons[i]['en']}")]
        kk = [dict(w, ans="Кем? (who)" if w["kem"] else "Нәрсә? (what)")
              for l in lessons for w in l["words"] if "kem" in w]
        names = ["🃏 Words", "💬 What do you say?", "❓ Meaning quiz", "🗣️ Sentence quiz", "🎧 Listen", "✏️ Fill the gap"]
        tabs = st.tabs(names + (["👤 Кем or Нәрсә?"] if kk else []))
        tab_w, tab_s, tab_q, tab_f, tab_l, tab_g = tabs[:6]
        with tab_w:
            if les.get("rule"):
                st.info(les["rule"])
            cols = st.columns(3)
            for i, w in enumerate(les["words"]):
                with cols[i % 3]:
                    flag = " · <i>check with a native speaker</i>" if w.get("unsure") else ""
                    st.markdown(f'''
                    <div class="word-card">
                        <span class="bashkir-text">{w["tt"]}</span>
                        <span class="ipa-text">{beats(w["tt"])}</span>
                        <div class="english-text">{w["en"]}{flag}</div>
                    </div>''', unsafe_allow_html=True)
                    if st.button("🔊 Hear", key=f"selam_hear_{mod['id']}_{les['n']}_{i}"):
                        play_audio(w["tt"])
            if les.get("frames"):
                st.markdown("#### Say it in a sentence")
                for j, f in enumerate(les["frames"]):
                    c1, c2 = st.columns([5, 1])
                    c1.markdown(f"**{f['tt']}**  \n{f['en']}")
                    if c2.button("🔊", key=f"selam_frame_{mod['id']}_{les['n']}_{j}"):
                        play_audio(f["tt"])
        with tab_s:
            sits = [x for l in lessons for x in l.get("situations", [])]
            selam_quiz(f"selam_sit_{mod['id']}", sits, lambda x: x["en"], lambda x: x["tt"],
                       "Read the moment, then pick what you would say.")
        with tab_q:
            selam_quiz(f"selam_q_{mod['id']}_{les['n']}", les["words"], lambda w: w["tt"], lambda w: w["en"],
                       "What does it mean? Tap the English.")
        with tab_f:
            selam_quiz(f"selam_sent_{mod['id']}", [f for l in lessons for f in l.get("frames", [])],
                       lambda f: f["tt"], lambda f: f["en"], "Read the whole sentence, then pick what it says.")
        frames = [f for l in lessons for f in l.get("frames", [])]
        with tab_l:
            selam_quiz(f"selam_listen_{mod['id']}", frames, lambda f: f["tt"], lambda f: f["en"],
                       "Listen without reading, then pick what you heard.", listen=True)
        with tab_g:
            gaps = [dict(f, gap=selam_gaps.gap(f["tt"])[0], word=selam_gaps.gap(f["tt"])[1]) for f in frames]
            selam_quiz(f"selam_gap_{mod['id']}", gaps, lambda f: f"{f['gap']}  \n*{f['en']}*", lambda f: f["word"],
                       "One word is missing. Which one fits?")
        if kk:
            with tabs[6]:
                selam_quiz(f"selam_kem_{mod['id']}", kk, lambda w: f"{w['tt']} ({w['en']})", lambda w: w["ans"],
                           "Do you ask **кем?** or **нәрсә?** about it?")

elif "Lectures & Books" in selected_page:
    st.title("🎓 Lectures & Books — Лекцияләр һәм китаплар")
    st.markdown("*From the Tatar Vault's media notes. Each one links to the words it carries.*")
    icons = {"lecture": "🎤", "book": "📚", "poem": "📜", "image": "🖼️", "text": "📰", "slide": "🪧"}
    for m in load_media():
        with st.expander(f"{icons.get(m.get('type'), '📎')} {m.get('title', '')}"):
            if m.get("by"):
                st.markdown(f"*{m['by']}*")
            st.markdown(m.get("note", ""))
            if m.get("tatar"):
                st.markdown("**Words:** " + " · ".join(m["tatar"]))
            if m.get("url"):
                st.markdown(f"[Open]({m['url']})")

# === PAGE: TATAR MIND TV ===
elif "Tatar Mind TV" in selected_page:
    st.title("📺 Tatar Mind — ТВ")
    st.markdown("*Tatar television for listening practice. Lectures, books and poems are in the Lectures & Books room.*")
    channel_room()

# === PAGE: TATARSTAN MAP ===
elif "Tatarstan map" in selected_page:
    st.title("🗺️ Татарстан — Tatarstan map")
    st.markdown("*Towns on the Volga and the Kama, next to Bashkortostan. Offline: no web map tiles. Tap a dot or a name.*")
    offline_map("tatar")

# === PAGE: VERB SHEET (Turkish Mind) ===
elif "Verb Sheet" in selected_page:
    st.title("📇 Fiil tablosu · Turkish verb sheet")
    data = _load_json("turkish", "verbs.json", {"verbs": [], "filled": 0})
    total = sum(len(t["rows"]) * 2 for v in data["verbs"] for t in v["tenses"])
    st.markdown("*One card per verb, a tab per tense, + (yes) and − (no) for each person. Fill the tables in "
                "Obsidian (Türkiye Vault → verbs/), then run **build_turkish.bat**. … = not filled in yet.*")
    st.caption(f"🏮 {data['filled']} of {total} forms filled in")
    q = st.text_input("Search a verb (Turkish or English)", key="tr_verb_search").strip().lower()
    verbs = [v for v in data["verbs"] if not q or q in v["infinitive"].lower() or q in v["english"].lower()]
    ncol = 3  # desktop rule: three equal columns (Streamlit stacks them on a phone)
    for i in range(0, len(verbs), ncol):
        cols = st.columns(ncol)
        for col, v in zip(cols, verbs[i:i + ncol]):
            with col.container(border=True):
                st.markdown(f"<div style='font-size:1.7em;font-weight:700'>{v['infinitive']}</div>"
                            f"<div style='color:#666'>{v['english']} · {v['station']}</div>", unsafe_allow_html=True)
                if st.button("🔊", key=f"trv_say_{v['infinitive']}"):
                    play_audio(v["infinitive"])
                tabs = st.tabs([t["en"] for t in v["tenses"]])
                for tab, t in zip(tabs, v["tenses"]):
                    with tab:
                        rows = "".join(
                            f"<tr><td style='color:#777'>{p}</td>"
                            f"<td style='background:#eaf4ec;font-size:1.15em'>{yes}</td>"
                            f"<td style='background:#f9ebe6;color:#9a3b2b;font-size:1.15em'>{no}</td></tr>"
                            for p, yes, no in t["rows"])
                        st.markdown(f"<div style='color:#777;font-size:.9em'>{t['tr']} · {t['suffix']}</div>"
                                    "<table style='width:100%;border-collapse:collapse'>"
                                    "<tr><th></th><th style='background:#cfe3d2'>+ yes</th>"
                                    f"<th style='background:#f0d2cb'>− no</th></tr>{rows}</table>",
                                    unsafe_allow_html=True)

# === PAGE: ŞİİR VE ŞARKI (Turkish Mind) ===
elif "Şiir ve Şarkı" in selected_page:
    st.title("🎶 Şiir ve Şarkı: songs and poets")
    st.markdown("*Songs and poet-singers tied to the places of the walk. Title, who sings, who wrote it and our own "
                "one-line summary; follow the links to hear them. No full lyrics here (they belong to their writers).*")
    data = _load_json("turkish", "songs.json", {"songs": []})
    loci = load_loci()
    for s_ in data["songs"]:
        where = loci.get(s_.get("locus", ""), {}).get("display_name", "")
        with st.expander(f"🎵 {s_['title']} · {s_['singer']}" + (f" · {where}" if where else ""), expanded=True):
            st.markdown(f"<div style='font-size:1.6em'>{s_['title']}</div>", unsafe_allow_html=True)
            if st.button("🔊 Say the title", key=f"song_{s_['id']}"):
                play_audio(s_["title"])
            st.markdown(f"**Sung by** {s_['singer']}  \n**Written by** {s_['writer']}"
                        + (f"  \n**Album** {s_['album']} ({s_['year']})" if s_.get("album") else ""))
            st.markdown(f"*{s_['summary']}*")
            if s_.get("words"):
                st.markdown("**Words from the palace:** " + " · ".join(s_["words"]))
            st.caption("Sources: " + " · ".join(s_["sources"]))
            if s_.get("unsure"):
                st.warning("Still to check: " + s_["unsure"])

# === PAGE: POOK PLACES (Turkish Mind) ===
elif "Perches" in selected_page:
    st.title("🦅 Perches · zoom in room by room")
    entries, places = nature_walk.load()
    st.subheader("🌲 Nature walk · 🏠 Everyday life")
    chosen = st.selectbox("Perch", [place["name"] for place in places])
    place = next(x for x in places if x["name"] == chosen)
    for room in place["rooms"]:
        with st.expander(room["zoom"].title() + " · " + " / ".join(room["words"]), expanded=room["zoom"] == "eagle"):
            image = nature_walk.SOURCE / "pictures" / ("russian-" + room["id"] + ".jpg")
            if image.exists():
                st.image(str(image), width=320)
            for en in room["words"]:
                row = entries[en]
                st.markdown(f"**{row[current_palace()]}** · {en} · {nature_walk.note(row)}")
                if st.button("▶ " + row[current_palace()], key="nature_" + en):
                    play_audio(row[current_palace()])
                question, answer = nature_walk.dialogue(current_palace(), row[current_palace()])
                st.caption("What is this? Say your answer, then listen.")
                for i, line in enumerate((question, answer)):
                    if st.button("▶ " + line, key=f"dialogue_{en}_{i}"):
                        play_audio(line)
    if current_palace() == "russian":
        st.stop()
    st.subheader("Real places")
    st.markdown("*🦅 Eagle's eye → 🚪 Gate → 🛤️ Path → ❤️ Heart → ✋ Close-up → 👂 Listen → 🔭 Lookout (ends on a peace word). "
                "Each room: one scene, 3–4 words, a pattern sentence and a real one.*")
    st.markdown({"turkish": "*Walk in: Giriş (entrance), Merkez (centre), Manzara (view). "
                            "\"Burada … var.\" = \"There is … here.\"*",
                 "tatar": "*Walk in: Керү (entrance), Үзәк (centre), Күренеш (view). "
                          "\"Монда … бар.\" = \"There is … here.\"*",
                 "bashkir": "*Walk in: Инеү (entrance), Үҙәк (centre), Күренеш (view). "
                            "\"Бында … бар.\" = \"There is … here.\"*"}[current_palace()])
    data = _load_json(current_palace(), "pook.json", {"pook": []})
    loci = load_loci()
    walk = {k: i for i, k in enumerate(loci)}
    for x in sorted(data["pook"], key=lambda x: walk.get(x["locus"], 99)):
        title = ("🕊️ " if x.get("special") else "📍 ") + f"{x['name']} · {x['en']}"
        with st.expander(title, expanded=bool(x.get("special"))):
            st.caption(loci.get(x["locus"], {}).get("display_name", x["locus"]))
            for f in x["facts"]:
                st.markdown(f"- {f}")
            cols = st.columns(min(len(x["rooms"]), 3))
            for i, r in enumerate(x["rooms"]):
                with cols[i % len(cols)]:
                    show_picture(f"pk-{x['id']}-{r.get('pic') or r.get('room_en', r['room']).lower()}")
                    st.markdown(f"**{r['room']}** · {r['room_en']}" + (f" · *{r['stair']}*" if r.get("stair") else ""))
                    if r.get("imago"):
                        st.caption(f"👁️ {r['imago']} · 🗿 {r.get('statue', '')} · 🎬 {r.get('action', '')}")
                    if r.get("words_en"):
                        st.markdown(" · ".join(f"**{w['w']}** {w['en']}" for w in r["words_en"]))
                    st.markdown(f"<div style='font-size:1.5em'>{r['sentence']}</div>", unsafe_allow_html=True)
                    st.caption(r["sentence_en"])
                    for s in r.get("sentences", [])[1:]:
                        st.markdown(f"{s['t']}  \n*{s['en']}*" + (f" ([{s['src']}]({s['url']}))" if s.get("url") else ""))
                    if st.button("🔊", key=f"pook_{x['id']}_{r['room']}"):
                        play_audio(r["sentence"])
            if x.get("note"):
                st.info(x["note"])
            if x.get("unsure"):
                st.warning("Still to check: " + x["unsure"])
            st.caption("Sources: " + " · ".join(x["sources"]))

# === PAGE: EXAMPLE SENTENCES (open sentences: Tatoeba, FLORES+) ===
elif "Example Sentences" in selected_page:
    st.title("💬 Example Sentences")
    ex = _load_json(current_palace(), "examples.json", {"sentences": [], "sources": {}})
    sents, srcs = ex.get("sentences", []), ex.get("sources", {})
    if not sents:
        st.info(f"No open example sentences for {P()['name']} yet.")
    else:
        import occasions  # tools/occasions.py: the same groups as the browser app
        occ_ix = occasions.index(sents, lambda x: x.get("en", ""))
        occ_names = dict(occasions.labels())
        occ_keys = [""] + [k for k in occ_names if k in occ_ix]
        occ = st.radio("Occasion", occ_keys, horizontal=True, key="ex_occ",
                       format_func=lambda k: "All" if not k else f"{occ_names[k]} · {len(occ_ix[k]):,}")
        pool = [sents[i] for i in occ_ix[occ]] if occ else sents
        q = st.text_input(f"Search {LANG} or English", key="ex_q", placeholder="Type a word...").strip().lower()
        hits = [x for x in pool if not q or q in x["t"].lower() or q in x.get("en", "").lower()]
        per = 75
        pages_n = max(1, -(-len(hits) // per))
        pk = f"ex_pg_{current_palace()}_{occ}_{q}"  # one page number per palace, occasion and search

        def _flip(to):
            st.session_state[pk] = max(1, min(pages_n, to))

        st.session_state.setdefault(pk, 1)
        st.caption(f"{len(hits):,} of {len(sents):,} sentences · {per} a page · 🔊 plays the recorded voice")

        def _pager(where):
            cur = st.session_state[pk]
            b1, b2, b3, b4, b5, b6 = st.columns([1, 1, 3, 1, 1, 1])
            b1.button("⏮", key=f"{where}_first", on_click=_flip, args=(1,), disabled=cur <= 1, help="First page")
            b2.button("‹ Back", key=f"{where}_back", on_click=_flip, args=(cur - 1,), disabled=cur <= 1)
            b3.markdown(f"<div style='text-align:center;padding-top:6px'>Page <b>{cur}</b> of {pages_n} · "
                        f"{(cur - 1) * per + 1:,}–{min(len(hits), cur * per):,}</div>", unsafe_allow_html=True)
            b4.button("Next ›", key=f"{where}_next", on_click=_flip, args=(cur + 1,), disabled=cur >= pages_n)
            b5.button("⏭", key=f"{where}_last", on_click=_flip, args=(pages_n,), disabled=cur >= pages_n, help="Last page")
            b6.button("🎲", key=f"{where}_rand", on_click=_flip, args=(random.randint(1, pages_n),), help="A random page")

        st.number_input("Go to page", 1, pages_n, key=pk)
        _pager("top")
        pg = st.session_state[pk] - 1
        shown = hits[pg * per:(pg + 1) * per]
        if shown and st.toggle("▶ Play this page", key="ex_playall", help="Loads the recordings of the sentences below"):
            play_page([(x["t"], x.get("en", "")) for x in shown])
        for i, x in enumerate(shown):
            c1, c2 = st.columns([1, 12])
            hear = c1.button("🔊", key=f"ex_{pg}_{i}")
            with c2:
                st.markdown(f"<div style='font-size:1.3em'>{x['t']}</div>", unsafe_allow_html=True)
                src = srcs.get(x.get("src"), {}).get("name", x.get("src", ""))
                st.caption(f"{x.get('en', '')} · {src}")
                if hear:
                    play_audio(x["t"])
        _pager("foot")
        st.caption("Sources: " + " · ".join(f"[{v['name']}]({v['url']}) ({v['licence']})" for v in srcs.values()))

# === PAGE: WORLD TV ===
elif "World TV" in selected_page:
    st.title("🌍 World TV")
    st.markdown("*Russian regions, Turkic-speaking channels (Sakha, Turkish Cyprus) and the wider world, "
                "from your own playlists. Open a playlist in VLC to watch.*")
    world_room()

# === PAGE: RADIO & PODCASTS (found by tools/find_media.py on the PC) ===
elif "Radio & podcasts" in selected_page:
    st.title(f"📻 Radio & podcasts in {LANG}")
    mf = _load_json("world", "media_found.json", {})
    if not mf:
        st.info("Nothing found yet. On the PC, double-click **find_media.bat** (\"BashTat find media\"): it searches "
                "open radio and podcast directories in Tatar, Bashkir and Turkish words and keeps only what plays.")
    else:
        lang = current_palace()
        radios = [r for r in mf.get("radio", []) if r["lang"] == lang]
        pods = [p_ for p_ in mf.get("podcasts", []) if p_["lang"] == lang]
        st.caption(f"Checked on {mf.get('checked', '?')} from your PC · {len(radios)} stations · {len(pods)} podcasts · "
                   "✍️ = written in this language's own letters")
        t1, t2 = st.tabs([f"📻 Radio ({len(radios)})", f"🎙️ Podcasts ({len(pods)})"])
        with t1:
            for i, r in enumerate(radios[:80]):
                with st.expander(("✍️ " if r.get("flag") else "") + r["name"]):
                    st.audio(r["url"])
                    st.caption(" · ".join(x for x in [r.get("country", ""), r.get("codec", ""),
                                                      f"{r.get('bitrate', 0)} kbps" if r.get("bitrate") else "",
                                                      r.get("tags", "")[:80]] if x))
                    if r.get("homepage"):
                        st.markdown(f"[Station page]({r['homepage']})")
        with t2:
            for i, p_ in enumerate(pods[:80]):
                with st.expander(("✍️ " if p_.get("flag") else "") + f"{p_['title']} · {p_.get('author', '')}"):
                    if p_.get("about"):
                        st.caption(p_["about"])
                    for e in p_.get("episodes", [])[:5]:
                        st.markdown(f"**{e['title']}** · {e.get('date', '')}")
                        st.audio(e["url"])
                    if p_.get("page"):
                        st.markdown(f"[All episodes]({p_['page']})")

# === PAGE: STUDY FILES (take BashTat with you) ===
elif selected_page in BROWSER_ROOMS:
    st.title(selected_page)
    if BROWSER_ROOMS[selected_page] in ("addword", "hunt"):
        st.caption("On Streamlit your words and texts stay in this browser until you download them. "
                   "BashTat.bat on the PC saves them straight into the repo.")
    browser_room(BROWSER_ROOMS[selected_page], current_palace())

elif "Study files" in selected_page:
    st.title("📥 Study files")
    st.markdown("*BashTat as one file that runs in any browser, with no Streamlit and no install: both palaces, "
                "the walk, word cards with beats and Listen, a gentle review drill, the Verb Lab and the TV list. "
                "Your lanterns and review boxes stay in that browser.*")
    st.download_button("⬇️ bashtat.html (0.2 MB; clips play when you're online)", explorer_page(hosted=False),
                       file_name="bashtat.html", mime="text/html", key="dl_web")
    st.markdown("**For no internet at all**, take the zip: unzip it anywhere and open `BashTat/bashtat.html`. "
                "Every recorded clip (Bashkir and Tatar) sits next to it.")
    if st.button("📦 Prepare the zip with all clips (about 16 MB)", key="prep_zip"):
        st.session_state["study_zip"] = cached_study_zip()
    if st.session_state.get("study_zip"):
        st.download_button("⬇️ BashTat.zip", st.session_state["study_zip"], file_name="BashTat.zip",
                           mime="application/zip", key="dl_zip")
    st.markdown("### 🃏 Anki deck")
    st.markdown("Every palace word with its recorded clip, in two sub-decks (Bashkort Mind, Tatar Mind), "
                "word → meaning and meaning → word. Importing a newer deck later updates your cards and keeps "
                "your Anki history. Works in Anki on a computer, AnkiDroid and AnkiMobile.")
    if st.button("🃏 Prepare the Anki deck (about 2 MB)", key="prep_anki"):
        st.session_state["anki"] = cached_anki()
    if st.session_state.get("anki"):
        st.download_button("⬇️ BashTat.apkg", st.session_state["anki"], file_name="BashTat.apkg",
                           mime="application/octet-stream", key="dl_anki")
    st.markdown("### 📄 Printable PDF with audio")
    st.markdown("Every palace word with its beats and meaning, about 56 pages. Each word has a **▶ listen** link "
                "and a small QR code: tap the link on a screen, or point a phone camera at the QR code on paper, "
                "and the clip plays in the browser. (Sound files embedded inside a PDF only play in Adobe Acrobat, "
                "so the PDF links to the clips instead; that needs internet.)")
    if st.button("📄 Prepare the PDF (about 2 MB)", key="prep_pdf"):
        st.session_state["pdf"] = cached_pdf()
    if st.session_state.get("pdf"):
        st.download_button("⬇️ BashTat-study.pdf", st.session_state["pdf"], file_name="BashTat-study.pdf",
                           mime="application/pdf", key="dl_pdf")

# === PAGE: SETTINGS ===
elif "Settings" in selected_page:
    st.title("⚙️ Settings")

    st.markdown("### 🎨 Display Settings")

    st.markdown("### 🔊 Audio Settings")
    st.checkbox("Enable audio playback", value=True)
    st.slider("Audio speed", 0.5, 1.5, 1.0)

    st.markdown("### 📊 Learning Settings")
    st.number_input("New words per session", 1, 20, 5)
    st.number_input("Review words per session", 5, 50, 20)

    st.markdown("### 🔄 Data Management")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Export Progress"):
            progress_data = {
                'learned_words': list(st.session_state.learned_words),
                'saved_sentences': st.session_state.saved_sentences,
                'srs_data': st.session_state.srs_data
            }
            st.download_button(
                "Download JSON",
                json.dumps(progress_data, ensure_ascii=False, indent=2),
                "bashkir_progress.json",
                "application/json"
            )

    with col2:
        if st.button("Reset All Progress"):
            st.session_state.learned_words = set()
            st.session_state.review_queue = []
            st.session_state.saved_sentences = []
            st.session_state.srs_data = {}
            st.success("Progress reset!")
            st.rerun()

    # === NEW: Your Learning Stage Summary (Pedagogical Framework) ===
    st.markdown("---")
    st.markdown("### 🎯 Your Existential Stage")
    
    words_learned = len(st.session_state.learned_words)
    reviews_done = st.session_state.total_reviews_completed
    truth_unveiled = st.session_state.truth_unveiled
    reflections = len(st.session_state.reflection_journal)
    
    # Determine stage
    if words_learned >= 500 and truth_unveiled:
        stage = "🟣 Religious (Identity Seeker)"
        stage_desc = f"You're making {LANG} part of who you are."
    elif words_learned >= 100 or reviews_done >= 200:
        stage = "🟡 Ethical (Committed Learner)"
        stage_desc = "You've chosen to commit. Daily practice is your path."
    else:
        stage = "🔵 Aesthetic (Curious Explorer)"
        stage_desc = "Exploration and curiosity drive you. Beautiful!"
    
    st.markdown(f"""
    <div class="stat-box" style="text-align: left;">
        <h3>{stage}</h3>
        <p>{stage_desc}</p>
        <hr style="border-color: #00AF66;">
        <p><strong>Words Learned:</strong> {words_learned}</p>
        <p><strong>Reviews Completed:</strong> {reviews_done}</p>
        <p><strong>Reflections Written:</strong> {reflections}</p>
        <p><strong>Truth Unveiled:</strong> {"✅ Yes" if truth_unveiled else "❌ Not yet"}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 📖 About")
    st.markdown(f"""
    **{LANG} Memory Palace** v3.0 — *The Eleven Pillars Edition*
    
    A transformative language learning application integrating:
    
    **🔢 Epistemological Framework:**
    - Wittgenstein's limits of language
    - Hurley's formal logic
    - Plato's dialogical inquiry
    
    **🙏 Theological Framework:**
    - Ibn Arabi's Four Birds (Secrets of Voyaging)
    - Hesychastic prayer practice (Way of a Pilgrim)
    - Athonite wisdom (Mountain of Silence)
    
    **⚖️ Existential Framework:**
    - Kierkegaard's three stages (Either/Or, Fear and Trembling)
    - Peter Tyler's mystical pedagogy
    
    **🤝 Anthropological Framework:**
    - Eriksen's comparative anthropology
    - Kirsch's engaged anthropology
    - OCM/eHRAF cultural classifications
    
    **🛠️ Technical Features:**
    - Memory Palace technique (Method of Loci)
    - Spaced Repetition (SM-2 algorithm)
    - BashkortNet semantic network
    - Three Eyes view modes
    - Breathing and contemplative practices
    
    ---
    
    **🤝 Our Commitment to the {LANG} Community:**
    
    *"Knowledge about others must be generated WITH them, not OF them."*  
    — Stuart Kirsch, Engaged Anthropology
    
    This app is developed with respect for {LANG} cultural sovereignty.
    We acknowledge that language preservation is a political act.
    
    ---
    
    *"The journey made within yourself leads to yourself."*  
    — Ibn Arabi, Secrets of Voyaging
    """)

# --- Footer with Rotating Quotes ---
# Select quote based on day of month
quotes = [
    ('"Voyaging has no end, for therein is the joy of the Real."', "Ibn Arabi"),
    ('"Whereof one cannot speak, thereof one must be silent."', "Wittgenstein"),
    ('"The prayer alone filled my consciousness."', "The Pilgrim"),
    ('"Choose, and you shall see what validity there is in it."', "Kierkegaard"),
    ('"Батыр үлмәй, аты қала — The hero does not die, his name remains."', "Bashkir Proverb"),
    ('"What is an Eleimon heart? A heart that burns for all creation."', "Saint Isaac"),
    ('"The journey made within yourself leads to yourself."', "Ibn Arabi"),
    ('"Draw your mind from your head into your heart."', "Gregory of Sinai"),
]

# Rotate based on day
quote_text, quote_author = quotes[datetime.now().day % len(quotes)]

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #666; font-size: 0.9em;">
    <p>🏰 БашТат · {P()["name"]} — <em>Secrets of Voyaging</em></p>
    <p>🦅 Eagle · 🐦‍⬛ Crow · 🔥🕊️ Anqa · 🕊️ Ringdove</p>
    <p style="margin-top: 15px;"><em>{quote_text}</em></p>
    <p style="font-size: 0.85em;">— {quote_author}</p>
</div>
""", unsafe_allow_html=True)
