import streamlit as st
import os
import io
from groq import Groq
from dotenv import load_dotenv
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

# 1. SETUP
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Bhashini Guardian Pro", page_icon="🛡️", layout="wide")

# --- INITIALIZE STATE ---
if "agent_histories" not in st.session_state:
    st.session_state.agent_histories = {
        "🛡️ Rakshak (Safety)": [],
        "🏥 Vaidya (Health)": [],
        "🎓 Shikshak (Learn)": []
    }
if "audio_to_play" not in st.session_state:
    st.session_state.audio_to_play = None

# --- CORE LOGIC FUNCTION ---
def process_interaction(text_input):
    """Handles AI logic and prepares audio ONCE with pronunciation fixes."""
    if text_input and text_input.strip():
        # 1. Add User Message
        st.session_state.agent_histories[page].append({"role": "user", "content": text_input})
        
        # 2. Get AI Response
        messages = [{"role": "system", "content": sys_msg}] + st.session_state.agent_histories[page][-5:]
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant", 
            messages=messages
        ).choices[0].message.content
        st.session_state.agent_histories[page].append({"role": "assistant", "content": response})
        
        # 3. TTS Generation - FIXING PRONUNCIATION & REPETITION
        lang = 'ta' if any('\u0b80' <= c <= '\u0bff' for c in response) else 'hi' if any('\u0900' <= c <= '\u097f' for c in response) else 'en'
        
        # Text cleaning to prevent spelling out (e.g., Finance -> finance)
        clean_speech = response
        replacements = {
            "WHO": "World Health Organization",
            "W.H.O.": "World Health Organization",
            "FINANCE": "finance",
            "Finance": "finance",
            "ALARM!": "Warning!",
            "OTP": "O T P", # Adding spaces makes gTTS say letters clearly but naturally
            "KYC": "K Y C"
        }
        
        for word, replacement in replacements.items():
            clean_speech = clean_speech.replace(word, replacement)
        
        try:
            tts = gTTS(text=clean_speech, lang=lang)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            # Store audio bytes in state
            st.session_state.audio_to_play = fp.read()
        except Exception:
            pass

# --- CALLBACK: FIXES THE StreamlitAPIException ---
def handle_text_submission():
    """Triggered by Enter key; clears the input box safely."""
    user_text = st.session_state[f"input_box_{page}"]
    process_interaction(user_text)
    # Clear state so it doesn't re-process on next run
    st.session_state[f"input_box_{page}"] = ""

# --- UI ASSETS (KEEPING YOUR EXACT DESIGN) ---
def get_sidebar_logo():
    return """
    <div style="display: flex; flex-direction: column; align-items: center; padding: 10px 0 20px 0;">
        <div style="background: linear-gradient(135deg, #60a5fa 0%, #a855f7 100%); padding: 20px; border-radius: 50%; box-shadow: 0 0 25px rgba(96, 165, 250, 0.4); margin-bottom: 15px;">
            <svg width="45" height="45" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
            </svg>
        </div>
        <h2 style="color: white; font-family: 'Inter', sans-serif; letter-spacing: 2px; font-weight: 800; margin: 0; font-size: 1.4rem;">NAVIGATOR</h2>
        <p style="color: #94a3b8; font-size: 0.75rem; margin-top: -2px; font-weight: 500;">BHASHINI-GUARDIAN</p>
    </div>
    """

st.markdown("""
    <style>
    .stApp { background: radial-gradient(circle at top left, #020617 0%, #0f172a 100%); color: white; }
    [data-testid="stSidebar"] { background: rgba(15, 23, 42, 0.98) !important; border-right: 1px solid rgba(255, 255, 255, 0.1); }
    div[data-testid="stRadio"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 12px 18px; border-radius: 14px; margin-bottom: 10px; width: 100% !important; display: flex !important; align-items: center; min-height: 50px;
    }
    .bubble { padding: 20px; border-radius: 24px; margin-bottom: 20px; max-width: 80%; font-family: 'Inter', sans-serif; backdrop-filter: blur(10px); }
    .user-bubble { background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(37, 99, 235, 0.1) 100%); margin-left: auto; border: 1px solid rgba(59, 130, 246, 0.3); }
    .guardian-bubble { background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(16, 185, 129, 0.2); border-left: 6px solid #10b981; }
    .alarm-bubble { background: rgba(239, 68, 68, 0.1); border: 2px solid #ef4444; color: #fca5a5; font-weight: 600; animation: pulse-red 2s infinite; }
    .animated-title { background: linear-gradient(to right, #60a5fa, #a855f7, #ec4899, #60a5fa); background-size: 200% auto; -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: gradient-move 3s linear infinite; font-weight: 800; font-size: 3rem; margin-bottom: 0; }
    @keyframes gradient-move { to { background-position: 200% center; } }
    @keyframes pulse-red { 0% { box-shadow: 0 0 0px rgba(239, 68, 68, 0.4); } 50% { box-shadow: 0 0 20px rgba(239, 68, 68, 0.6); } 100% { box-shadow: 0 0 0px rgba(239, 68, 68, 0.4); } }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(get_sidebar_logo(), unsafe_allow_html=True)
    page = st.radio(label="Module", options=["🛡️ Rakshak (Safety)", "🏥 Vaidya (Health)", "🎓 Shikshak (Learn)"], label_visibility="collapsed")
    if st.button("🗑️ Reset Context"):
        st.session_state.agent_histories[page] = []
        st.session_state.audio_to_play = None
        st.rerun()

# --- AGENT PROMPTS ---
if "🛡️ Rakshak" in page:
    sys_msg = "You are Rakshak, a Security Guardian. If OTP, PIN, or Bank details are mentioned, START with 'ALARM!'. Be urgent."
elif "🏥 Vaidya" in page:
    sys_msg = "You are Vaidya, a Health Guardian. Always pronounce WHO as World Health Organization."
else:
    sys_msg = "You are Shikshak, a Teacher. Explain tech simply."

# --- MAIN INTERFACE ---
st.markdown('<h1 class="animated-title">Bhashini-Guardian</h1>', unsafe_allow_html=True)

# THE FIX FOR REPETITION: Play audio AND immediately delete it from memory
if st.session_state.audio_to_play:
    st.audio(st.session_state.audio_to_play, format='audio/mp3', autoplay=True)
    st.session_state.audio_to_play = None 

# Render Chat History
for msg in st.session_state.agent_histories[page]:
    cls = "user-bubble" if msg["role"] == "user" else ("alarm-bubble" if "ALARM!" in msg["content"] else "guardian-bubble")
    label = "YOU" if msg["role"] == "user" else page.split(" ")[1].upper()
    st.markdown(f'<div class="bubble {cls}"><b>{label}:</b><br>{msg["content"]}</div>', unsafe_allow_html=True)

# --- INPUT AREA ---
st.write("---")
cols = st.columns([0.8, 5]) 
with cols[0]:
    st.markdown('<div style="margin-top: 28px;"></div>', unsafe_allow_html=True)
    audio_data = mic_recorder(start_prompt="Speak", stop_prompt="Done", key=f"v_{page}")
with cols[1]:
    st.text_input("Type your query and press Enter...", key=f"input_box_{page}", on_change=handle_text_submission)

# Handle Voice Interaction
if audio_data and audio_data.get('bytes'):
    audio_file = io.BytesIO(audio_data['bytes'])
    audio_file.name = "audio.wav"
    transcript = client.audio.transcriptions.create(file=audio_file, model="whisper-large-v3-turbo", response_format="text")
    process_interaction(transcript)
    st.rerun()