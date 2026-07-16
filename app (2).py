"""
Nurse-Buddy — A futuristic, glassmorphic wellness dashboard for nurses.
Author: Senior Full-Stack AI Engineer (Claude)

Run with:  streamlit run app.py
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import random
import time

# ──────────────────────────────────────────────────────────────────────────
# PAGE CONFIG (must be first Streamlit call)
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Nurse-Buddy | Shift Wellness Companion",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

SAST = ZoneInfo("Africa/Johannesburg")

# ──────────────────────────────────────────────────────────────────────────
# LOAD CSS
# ──────────────────────────────────────────────────────────────────────────
def load_css(path: str = "style.css"):
    try:
        with open(path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("style.css not found — running with default Streamlit theme.")

load_css()

# ──────────────────────────────────────────────────────────────────────────
# SESSION STATE INITIALISATION
# ──────────────────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "mood_history": [],          # [{"date": date, "emoji": str, "score": int}]
        "gratitude_entries": [],     # [{"date": date, "text": str}]
        "chat_history": [],          # [{"role": "user"/"assistant", "content": str}]
        "shift_mode": "Pre-Shift",
        "wisdom_cache": None,
        "wisdom_generated_at": None,
        "calc_expanded": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_state()

# ──────────────────────────────────────────────────────────────────────────
# CONSTANTS / CONTENT
# ──────────────────────────────────────────────────────────────────────────
NIGHTINGALE_QUOTES = [
    "I attribute my success to this: I never gave or took any excuse. — Florence Nightingale",
    "Nursing is an art; and if it is to be made an art, it requires as exclusive a devotion as any painter's or sculptor's work. — Florence Nightingale",
    "Live your life while you have it. Life is a splendid gift. — Florence Nightingale",
    "How very little can be done under the spirit of fear. — Florence Nightingale",
    "Were there none who were discontented with what they have, the world would never reach anything better. — Florence Nightingale",
    "Apprehension, uncertainty, waiting, expectation, fear of surprise, do a patient more harm than any exertion. — Florence Nightingale",
    "For the sick, it is important to have the best. — Florence Nightingale",
    "Every nurse ought to be careful to wash her hands very frequently. — Florence Nightingale",
    "Lekker work today, boet — even Florence had days that felt like a marathon in mud boots.",
    "Eish, the wards are heavy sometimes — but so is your heart, and that's the whole point.",
]

FALLBACK_WISDOM = [
    "Eish, shift life is tough — but you showed up, and that counts for everything. Drink your water, mfwethu.",
    "You can't pour from an empty cup, my bru. Take five, breathe, and remember why you started.",
    "Lekker effort today! Even small wins on the ward are still wins. Go treat yourself to a koeksister.",
    "Ag shame, tough one today hey. Tomorrow's a new shift and a clean slate — you've got this.",
    "Sharp sharp, you handled that like a pro. Rest up, hydrate, and let your body reset.",
]

CALC_MODES = ["Hours Worked", "Overtime Pay", "Shift Gap"]

# ──────────────────────────────────────────────────────────────────────────
# AI HELPERS (Anthropic API via st.secrets)
# ──────────────────────────────────────────────────────────────────────────
def get_api_key():
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return None

SYSTEM_PROMPT = """You are Nurse-Buddy, a witty, warm, deeply empathetic AI companion for
South African nurses. You genuinely care about the person's wellbeing after tough shifts.
You speak in a friendly, natural tone and sprinkle in local South African slang where it fits
naturally — words like 'lekker', 'eish', 'ag shame', 'sharp sharp', 'boet', 'mfwethu', 'howzit' —
but never overdo it or sound like a caricature. You understand the realities of shift work,
burnout, compassion fatigue, and the emotional weight of nursing. You are encouraging without
being dismissive of hard feelings. Keep responses concise (2-5 sentences) unless asked for more.
You are not a medical diagnostic tool and you don't give clinical advice — you're a peer-support,
wellness-focused companion."""

def call_claude(messages, system=SYSTEM_PROMPT, max_tokens=400):
    """Call the Anthropic API. Returns text or None on failure."""
    api_key = get_api_key()
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        return "".join(
            block.text for block in response.content if getattr(block, "type", None) == "text"
        )
    except Exception as e:
        st.session_state["_ai_error"] = str(e)
        return None

def generate_wisdom():
    mood_ctx = st.session_state["mood_history"][-1] if st.session_state["mood_history"] else None
    grat_ctx = st.session_state["gratitude_entries"][-1] if st.session_state["gratitude_entries"] else None
    prompt = "Give me one short, uplifting insight for a nurse right now."
    if mood_ctx:
        prompt += f" Their most recent logged mood was '{mood_ctx['emoji']}' (score {mood_ctx['score']}/5)."
    if grat_ctx:
        prompt += f" They recently wrote this gratitude note: \"{grat_ctx['text'][:150]}\"."
    prompt += f" Current shift mode: {st.session_state['shift_mode']}."

    result = call_claude([{"role": "user", "content": prompt}], max_tokens=150)
    if result:
        return result.strip()
    return random.choice(FALLBACK_WISDOM)

# ──────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="glass-card sidebar-block">', unsafe_allow_html=True)
    st.markdown("### 🕐 SAST Clock")
    clock_placeholder = st.empty()
    now = datetime.now(SAST)
    clock_placeholder.markdown(
        f"<div class='neon-clock'>{now.strftime('%H:%M:%S')}</div>"
        f"<div class='neon-clock-date'>{now.strftime('%A, %d %B %Y')}</div>",
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card sidebar-block">', unsafe_allow_html=True)
    st.markdown("### 🌤️ Rustenburg Weather")
    components.iframe(
        "https://www.accuweather.com/en/za/rustenburg/299765/weather-forecast/299765",
        height=260,
        scrolling=True,
    )
    st.caption("If the widget doesn't load, some sites block embedding — [open it directly](https://www.accuweather.com/en/za/rustenburg/299765/weather-forecast/299765).")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card sidebar-block">', unsafe_allow_html=True)
    with st.expander("🧮 Quick Calculator (Shift Math)", expanded=st.session_state["calc_expanded"]):
        calc_mode = st.selectbox("Calculate", CALC_MODES)

        if calc_mode == "Hours Worked":
            c1, c2 = st.columns(2)
            start_t = c1.time_input("Shift start", value=datetime.strptime("07:00", "%H:%M").time())
            end_t = c2.time_input("Shift end", value=datetime.strptime("19:00", "%H:%M").time())
            start_dt = datetime.combine(date.today(), start_t)
            end_dt = datetime.combine(date.today(), end_t)
            if end_dt <= start_dt:
                end_dt += timedelta(days=1)
            hours = (end_dt - start_dt).total_seconds() / 3600
            st.success(f"⏱️ Total hours: **{hours:.2f} h**")

        elif calc_mode == "Overtime Pay":
            rate = st.number_input("Hourly rate (R)", min_value=0.0, value=180.0, step=5.0)
            ot_hours = st.number_input("Overtime hours", min_value=0.0, value=2.0, step=0.5)
            multiplier = st.selectbox("Overtime multiplier", [1.5, 2.0], index=0)
            pay = rate * ot_hours * multiplier
            st.success(f"💰 Overtime pay: **R{pay:,.2f}**")

        else:  # Shift Gap
            c1, c2 = st.columns(2)
            last_end = c1.time_input("Last shift ended", value=datetime.strptime("19:00", "%H:%M").time())
            next_start = c2.time_input("Next shift starts", value=datetime.strptime("07:00", "%H:%M").time())
            e_dt = datetime.combine(date.today(), last_end)
            n_dt = datetime.combine(date.today() + timedelta(days=1), next_start)
            gap = (n_dt - e_dt).total_seconds() / 3600
            st.info(f"😴 Rest gap: **{gap:.1f} h**")
            if gap < 11:
                st.warning("Eish, that's a short turnaround — try to prioritise sleep.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card sidebar-block">', unsafe_allow_html=True)
    st.markdown("### 🔄 Shift Mode")
    st.session_state["shift_mode"] = st.radio(
        "Select mode",
        options=["Pre-Shift", "Post-Shift"],
        index=0 if st.session_state["shift_mode"] == "Pre-Shift" else 1,
        horizontal=True,
        label_visibility="collapsed",
    )
    mode_msg = (
        "🌅 Gear up — hydrate, breathe, you've trained for this."
        if st.session_state["shift_mode"] == "Pre-Shift"
        else "🌙 Shift's done. Time to decompress and let it go."
    )
    st.caption(mode_msg)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card sidebar-block">', unsafe_allow_html=True)
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state["mood_history"] = []
        st.session_state["gratitude_entries"] = []
        st.session_state["chat_history"] = []
        st.session_state["wisdom_cache"] = None
        st.toast("History cleared — fresh start! ✨")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────
# HEADER — FLORENCE NIGHTINGALE LEGACY
# ──────────────────────────────────────────────────────────────────────────
day_index = date.today().timetuple().tm_yday % len(NIGHTINGALE_QUOTES)
daily_quote = NIGHTINGALE_QUOTES[day_index]

st.markdown(
    f"""
    <div class="glass-card header-card">
        <div class="header-flex">
            <div class="lamp-icon">🏮</div>
            <div>
                <div class="header-title">Nurse-Buddy</div>
                <div class="header-subtitle">The Florence Nightingale Legacy · Shift Wellness Companion</div>
            </div>
        </div>
        <div class="quote-box">"{daily_quote}"</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────
# MAIN DASHBOARD GRID
# ──────────────────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1.1, 1], gap="large")

# ---- MOOD TRACKER -----------------------------------------------------
with col_left:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 💓 Mood Pulse-Check")

    mood_options = [("😞", 1), ("😕", 2), ("😐", 3), ("🙂", 4), ("😄", 5)]
    cols = st.columns(5)
    for i, (emoji, score) in enumerate(mood_options):
        if cols[i].button(emoji, key=f"mood_{score}", use_container_width=True):
            today = date.today()
            st.session_state["mood_history"] = [
                m for m in st.session_state["mood_history"] if m["date"] != today
            ]
            st.session_state["mood_history"].append(
                {"date": today, "emoji": emoji, "score": score}
            )
            st.session_state["wisdom_cache"] = None
            st.toast(f"Mood logged: {emoji}")

    if st.session_state["mood_history"]:
        df = pd.DataFrame(st.session_state["mood_history"])
        df["date"] = pd.to_datetime(df["date"])
        cutoff = pd.Timestamp(date.today() - timedelta(days=6))
        trend = df[df["date"] >= cutoff].sort_values("date")
        if not trend.empty:
            chart_df = trend.set_index("date")[["score"]]
            st.line_chart(chart_df, height=180)
        st.caption(f"Today's mood: {st.session_state['mood_history'][-1]['emoji']}")
    else:
        st.caption("No mood logged yet today — tap an emoji above.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 🙏 Gratitude Log")
    grat_text = st.text_area(
        "What's one good thing from today?",
        key="gratitude_input",
        height=100,
        placeholder="e.g. My patient in Bed 4 finally smiled today...",
        label_visibility="collapsed",
    )
    if st.button("Save Gratitude Entry"):
        if grat_text.strip():
            st.session_state["gratitude_entries"].append(
                {"date": date.today(), "text": grat_text.strip()}
            )
            st.session_state["wisdom_cache"] = None
            st.toast("Saved to your gratitude log 🙏")
        else:
            st.warning("Write something first, boet.")

    if st.session_state["gratitude_entries"]:
        with st.expander(f"View log ({len(st.session_state['gratitude_entries'])} entries)"):
            for entry in reversed(st.session_state["gratitude_entries"][-10:]):
                st.markdown(
                    f"<div class='log-entry'><b>{entry['date'].strftime('%d %b')}</b> — {entry['text']}</div>",
                    unsafe_allow_html=True,
                )
    st.markdown('</div>', unsafe_allow_html=True)

# ---- NURSE-BUDDY WISDOM -------------------------------------------------
with col_right:
    st.markdown('<div class="glass-card wisdom-card">', unsafe_allow_html=True)
    st.markdown("### ✨ Nurse-Buddy Wisdom")

    if st.session_state["wisdom_cache"] is None:
        with st.spinner("Nurse-Buddy is thinking..."):
            st.session_state["wisdom_cache"] = generate_wisdom()
            st.session_state["wisdom_generated_at"] = datetime.now(SAST)

    st.markdown(
        f"<div class='wisdom-text'>{st.session_state['wisdom_cache']}</div>",
        unsafe_allow_html=True,
    )
    if st.session_state["wisdom_generated_at"]:
        st.caption(f"Generated {st.session_state['wisdom_generated_at'].strftime('%H:%M SAST')}")
    if st.button("🔄 New Insight"):
        st.session_state["wisdom_cache"] = None
        st.rerun()

    if not get_api_key():
        st.caption("ℹ️ Running on offline wisdom — add ANTHROPIC_API_KEY to secrets.toml for live AI insights.")
    st.markdown('</div>', unsafe_allow_html=True)

    # ---- AI CHAT PARTNER --------------------------------------------
    st.markdown('<div class="glass-card chat-card">', unsafe_allow_html=True)
    st.markdown("### 💬 Chat with Nurse-Buddy")

    chat_container = st.container(height=280)
    with chat_container:
        for msg in st.session_state["chat_history"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Howzit! What's on your mind?")
    if user_input:
        st.session_state["chat_history"].append({"role": "user", "content": user_input})
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["chat_history"]
        ]
        reply = call_claude(api_messages)
        if reply is None:
            reply = (
                "Eish, I can't reach my AI brain right now (check your ANTHROPIC_API_KEY "
                "in secrets.toml) — but I'm still here for you, boet. Tell me more."
            )
        st.session_state["chat_history"].append({"role": "assistant", "content": reply})
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────
# MEDIA HUB
# ──────────────────────────────────────────────────────────────────────────
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.markdown("### 📡 Media Hub")

tab_news, tab_advocacy, tab_life = st.tabs(["🌍 News (Al Jazeera Africa)", "⚖️ Professional Advocacy", "🎬 Nurse Life"])

with tab_news:
    components.iframe("https://www.aljazeera.com/africa/", height=500, scrolling=True)
    st.caption("If blank, the source blocks embedding — [open Al Jazeera Africa directly](https://www.aljazeera.com/africa/).")

with tab_advocacy:
    st.markdown(
        """
        <div class="advocacy-grid">
            <div class="advocacy-item">
                <b>🇿🇦 SANC — South African Nursing Council</b>
                <p>Scope of practice, registration, and regulatory guidance.</p>
                <a href="https://www.sanc.co.za" target="_blank">Visit SANC →</a>
            </div>
            <div class="advocacy-item">
                <b>🤝 DENOSA</b>
                <p>Democratic Nursing Organisation of South Africa — labour rights & advocacy.</p>
                <a href="https://www.denosa.org.za" target="_blank">Visit DENOSA →</a>
            </div>
            <div class="advocacy-item">
                <b>📘 ICN — International Council of Nurses</b>
                <p>Global standards, policy briefs, and clinical leadership resources.</p>
                <a href="https://www.icn.ch" target="_blank">Visit ICN →</a>
            </div>
            <div class="advocacy-item">
                <b>🧠 Burnout & Compassion Fatigue Toolkit</b>
                <p>Peer-reviewed self-care and clinical management frameworks for shift workers.</p>
                <a href="https://www.who.int/teams/mental-health-and-substance-use" target="_blank">WHO Mental Health →</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_life:
    st.caption("A few nurse-life hacks to brighten the break room. (Embeds depend on each platform allowing iframes.)")
    life_col1, life_col2 = st.columns(2)
    with life_col1:
        st.markdown("**YouTube — Shift Survival Hacks**")
        components.iframe("https://www.youtube.com/embed/videoseries?list=PLrAy8bMtb1KzY0amuTOo3zk7Hc06Vnc3S", height=280)
    with life_col2:
        st.markdown("**More Nurse-Life Content**")
        st.info(
            "TikTok clips generally can't be embedded directly in Streamlit due to platform "
            "restrictions. Search **#nurselife** or **#nursetok** on TikTok for a lekker laugh "
            "between shifts."
        )
st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────
# FOOTER
# ──────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="footer-note">
        Nurse-Buddy 🩺 · Built with care for South Africa's nurses · Not a substitute for
        professional mental health support.
    </div>
    """,
    unsafe_allow_html=True,
)
