import streamlit as st
import os
import io
from groq import Groq
from dotenv import load_dotenv
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

# 1. INITIAL SETUP
load_dotenv()
# FIXED: Using correct keyword 'api_key' to resolve the TypeError from your earlier logs
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Guardian OS", page_icon="🛡️", layout="wide")

# --- SESSION STATE ---
if "auth_status" not in st.session_state: st.session_state.auth_status = False
if "current_page" not in st.session_state: st.session_state.current_page = "Dashboard"
if "agent_histories" not in st.session_state:
    st.session_state.agent_histories = {"Rakshak": [], "Vaidya": [], "Shikshak": []}

# --- THE ULTIMATE UI OVERHAUL (CSS) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
    
    /* 1. Animated Mesh Gradient Background */
    .stApp {
        background: radial-gradient(at 0% 0%, rgba(76, 29, 149, 0.4) 0, transparent 50%), 
                    radial-gradient(at 50% 0%, rgba(15, 23, 42, 1) 0, transparent 50%), 
                    radial-gradient(at 100% 0%, rgba(88, 28, 135, 0.4) 0, transparent 50%),
                    #020617;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* 2. Frosted Header */
    .glass-nav {
        position: fixed; top: 0; left: 0; right: 0; height: 80px;
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        display: flex; align-items: center; justify-content: space-between;
        padding: 0 60px; z-index: 1000;
    }
    .brand-glow {
        font-weight: 800; font-size: 1.8rem; color: white;
        text-shadow: 0 0 15px rgba(168, 85, 247, 0.8);
    }

    /* 3. Perfected Bento Dashboard */
    .bento-wrapper {
        display: flex; justify-content: center; gap: 30px;
        padding-top: 150px; flex-wrap: wrap;
    }
    .module-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 40px; width: 320px; padding: 60px 20px;
        text-align: center; backdrop-filter: blur(15px);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .module-card:hover {
        background: rgba(255, 255, 255, 0.08);
        border-color: #a855f7; transform: translateY(-15px);
        box-shadow: 0 30px 60px rgba(0,0,0,0.5);
    }

    /* 4. Chat Lane Alignment */
    .chat-lane { max-width: 850px; margin: 120px auto 180px auto; }
    .glass-bubble {
        padding: 20px 25px; border-radius: 28px; margin-bottom: 20px;
        backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.08);
        font-size: 1.05rem; line-height: 1.6;
    }
    .user-style { background: rgba(168, 85, 247, 0.2); margin-left: auto; width: fit-content; max-width: 80%; border-right: 3px solid #a855f7; }
    .ai-style { background: rgba(255, 255, 255, 0.03); width: fit-content; max-width: 80%; border-left: 3px solid #a855f7; }

    /* 5. THE FLOATING NEON PILL (FIXED POSITIONING) */
    .pill-container {
        position: fixed; bottom: 40px; left: 50%; transform: translateX(-50%);
        width: 850px; z-index: 1001;
        background: linear-gradient(90deg, #a855f7, #6366f1, #a855f7);
        padding: 3px; border-radius: 100px;
        box-shadow: 0 20px 50px rgba(0,0,0,0.7);
    }
    .pill-content {
        background: #0f172a; border-radius: 100px; padding: 10px 25px;
        display: flex; align-items: center; gap: 15px;
    }

    /* Streamlit Widget Fixes */
    .stTextInput input { background: transparent !important; border: none !important; color: white !important; font-size: 1.1rem !important; }
    [data-testid="stHeader"], [data-testid="stToolbar"] { visibility: hidden; }
    </style>
""", unsafe_allow_html=True)

# --- NAV COMPONENT ---
def draw_nav():
    st.markdown("""
        <div class="glass-nav">
            <div class="brand-glow">GUARDIAN OS</div>
            <div style="font-size: 0.8rem; letter-spacing: 2px; opacity: 0.5;">SECURE ACCESS • v2.8</div>
        </div>
    """, unsafe_allow_html=True)

# --- PAGES ---
if not st.session_state.auth_status:
    st.markdown("<br><br><br><br><br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("<h1 style='text-align:center;'>System Unlock</h1>", unsafe_allow_html=True)
        st.text_input("Username")
        st.text_input("Passkey", type="password")
        if st.button("AUTHORIZE", use_container_width=True):
            st.session_state.auth_status = True
            st.rerun()

elif st.session_state.current_page == "Dashboard":
    draw_nav()
    st.markdown("<h1 style='text-align:center; margin-top:120px; font-weight:800; font-size:3.5rem;'>Core Protocols</h1>", unsafe_allow_html=True)
    
    st.markdown('<div class="bento-wrapper">', unsafe_allow_html=True)
    cols = st.columns(3)
    modules = [("🛡️", "RAKSHAK", "Security"), ("🏥", "VAIDYA", "Health"), ("🎓", "SHIKSHAK", "Learn")]
    
    for i, (icon, name, desc) in enumerate(modules):
        with cols[i]:
            st.markdown(f'<div class="module-card"><h1>{icon}</h1><h2 style="color:#a855f7;">{name}</h2><p>{desc} Module</p></div>', unsafe_allow_html=True)
            if st.button(f"Launch {name}", use_container_width=True):
                st.session_state.current_page = name.capitalize(); st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

else:
    draw_nav()
    active = st.session_state.current_page
    
    if st.button("⬅ EXIT TO DASHBOARD"): 
        st.session_state.current_page = "Dashboard"; st.rerun()

    # Chat Lane
    st.markdown('<div class="chat-lane">', unsafe_allow_html=True)
    for msg in st.session_state.agent_histories[active]:
        style = "user-style" if msg["role"] == "user" else "ai-style"
        st.markdown(f'<div class="glass-bubble {style}">{msg["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # FLOATING PILL BAR (The "Perfect Alignment")
    st.markdown('<div class="pill-container"><div class="pill-content">', unsafe_allow_html=True)
    p_in, p_mic = st.columns([7, 1])
    with p_in:
        query = st.text_input("cmd", placeholder=f"Speak to {active}...", label_visibility="collapsed")
    with p_mic:
        audio = mic_recorder(start_prompt="🎤", stop_prompt="✨", key="voice_rec")
    st.markdown('</div></div>', unsafe_allow_html=True)

    # Logic
    if query or audio:
        final_q = query
        if audio:
            audio_bio = io.BytesIO(audio['bytes']); audio_bio.name="v.wav"
            final_q = client.audio.transcriptions.create(file=audio_bio, model="whisper-large-v3-turbo", response_format="text")
        
        if final_q:
            st.session_state.agent_histories[active].append({"role": "user", "content": final_q})
            res = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "system", "content": f"You are {active} agent."}] + st.session_state.agent_histories[active]
            ).choices[0].message.content
            st.session_state.agent_histories[active].append({"role": "assistant", "content": res})
            
            # Voice response
            tts = gTTS(text=res, lang='en')
            f = io.BytesIO(); tts.write_to_fp(f); f.seek(0)
            st.audio(f.read(), format='audio/mp3', autoplay=True)
            st.rerun()