import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import PyPDF2
import speech_recognition as sr
from audio_recorder_streamlit import audio_recorder
import tempfile
from gtts import gTTS
import requests
from bs4 import BeautifulSoup
from PIL import Image

# ================= API SETUP =================
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ================= SESSION STATE =================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "website_text" not in st.session_state:
    st.session_state.website_text = ""

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

# ================= CSS =================
def apply_css(theme):
    if theme == "Dark":
        bg = "#0B0F19"
        card = "#111827"
        input_bg = "#1F2937"
        text = "#F8FAFC"
        subtext = "#CBD5E1"
        border = "#334155"
        accent = "#3B82F6"
        assistant_bg = "#111827"
    else:
        bg = "#F3F8FF"
        card = "#FFFFFF"
        input_bg = "#FFFFFF"
        text = "#0F172A"
        subtext = "#475569"
        border = "#93C5FD"
        accent = "#2563EB"
        assistant_bg = "#EAF3FF"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg} !important;
            color: {text} !important;
        }}

        header {{
            background: {bg} !important;
        }}

        section[data-testid="stSidebar"] {{
            background: {card} !important;
        }}

        h1, h2, h3, h4, h5, h6, p, label, span, div {{
            color: {text} !important;
        }}

        .main-title {{
            text-align: center;
            font-size: 34px;
            font-weight: 800;
            margin-top: 10px;
            margin-bottom: 5px;
        }}

        .subtitle {{
            text-align: center;
            color: {subtext} !important;
            margin-bottom: 25px;
        }}

        .chat-area {{
            max-width: 850px;
            margin: auto;
            padding-bottom: 20px;
        }}

        .assistant-panel {{
            background: {assistant_bg};
            border: 1px solid {border};
            border-radius: 18px;
            padding: 16px;
            margin-top: 80px;
        }}

        .tool-panel {{
            max-width: 850px;
            margin: auto;
            background: {card};
            border: 1px solid {border};
            border-radius: 22px;
            padding: 14px;
            margin-bottom: 12px;
        }}

        .active-box {{
            background: {input_bg};
            border: 1px solid {border};
            border-radius: 12px;
            padding: 10px;
            margin-bottom: 8px;
            font-size: 14px;
        }}

        div[data-testid="stChatInput"] {{
            max-width: 850px;
            margin: auto;
        }}

        div[data-testid="stChatInput"] textarea {{
            background: {input_bg} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 28px !important;
            padding-left: 18px !important;
        }}

        input, textarea {{
            background: {input_bg} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 12px !important;
        }}

        div[data-testid="stFileUploader"] {{
            background: {input_bg} !important;
            border: 1px dashed {accent} !important;
            border-radius: 14px !important;
            padding: 10px !important;
        }}

        div[data-testid="stFileUploader"] * {{
            color: {text} !important;
        }}

        .stButton > button {{
            background: {accent} !important;
            color: white !important;
            border-radius: 14px !important;
            border: none !important;
            width: 100%;
            font-weight: 600;
        }}

        .stDownloadButton > button {{
            background: {accent} !important;
            color: white !important;
            border-radius: 14px !important;
            border: none !important;
            width: 100%;
            font-weight: 600;
        }}

        div[data-testid="stRadio"] label {{
            background: {input_bg} !important;
            border: 1px solid {border} !important;
            border-radius: 14px !important;
            padding: 8px 12px !important;
            margin-bottom: 8px !important;
        }}

        div[data-testid="stExpander"] {{
            background: {card} !important;
            border: 1px solid {border} !important;
            border-radius: 18px !important;
        }}

        div[data-testid="stExpander"] details {{
            background: {card} !important;
        }}

        .block-container {{
            padding-top: 20px !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ================= FUNCTIONS =================
def extract_pdf_text(uploaded_file):
    text = ""
    reader = PyPDF2.PdfReader(uploaded_file)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def scrape_website(url):
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        for item in soup(["script", "style"]):
            item.extract()

        text = soup.get_text(separator=" ")
        return " ".join(text.split())
    except:
        return ""


def speech_to_text(audio_bytes):
    recognizer = sr.Recognizer()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(audio_bytes)
        path = temp_audio.name

    with sr.AudioFile(path) as source:
        audio = recognizer.record(source)

    try:
        return recognizer.recognize_google(audio)
    except:
        return None


def text_to_speech(text):
    tts = gTTS(text=text, lang="en")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
        tts.save(temp_audio.name)
        return temp_audio.name


def export_chat():
    chat = ""
    for message in st.session_state.messages:
        chat += f"{message['role'].upper()}: {message['content']}\n\n"
    return chat


# ================= SIDEBAR =================
with st.sidebar:
    st.header("⚙️ Settings")

    theme = st.radio("Theme", ["Dark", "Light"])
    st.session_state.theme = theme

    speak_reply = st.checkbox("🔊 Voice Reply")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    if st.button("Clear Uploaded Data"):
        st.session_state.pdf_text = ""
        st.session_state.website_text = ""
        st.session_state.uploaded_image = None
        st.rerun()

    st.download_button(
        "Download Chat",
        data=export_chat(),
        file_name="chat_history.txt",
        mime="text/plain"
    )

apply_css(st.session_state.theme)

# ================= LAYOUT =================
left_gap, main_col, right_col = st.columns([0.25, 2.7, 0.9])

# ================= RIGHT ASSISTANT BAR =================
with right_col:
    st.markdown("<div class='assistant-panel'>", unsafe_allow_html=True)

    st.subheader("🧠 Assistant Mode")

    personality = st.radio(
        "Select one",
        [
            "Normal Assistant",
            "AI Teacher",
            "Coding Expert",
            "Motivational Coach",
            "Interview Trainer"
        ]
    )

    st.subheader("📌 Active")

    if st.session_state.pdf_text:
        st.markdown("<div class='active-box'>✅ PDF added</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='active-box'>➕ No PDF</div>", unsafe_allow_html=True)

    if st.session_state.uploaded_image:
        st.markdown("<div class='active-box'>✅ Image added</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='active-box'>➕ No Image</div>", unsafe_allow_html=True)

    if st.session_state.website_text:
        st.markdown("<div class='active-box'>✅ Website added</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='active-box'>➕ No Website</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ================= MAIN CHAT =================
with main_col:
    st.markdown("<div class='main-title'>🤖 AI Super Chatbot</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='subtitle'>ChatGPT-style assistant with PDF, image, website and voice support</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div class='chat-area'>", unsafe_allow_html=True)

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    st.markdown("</div>", unsafe_allow_html=True)

    # PLUS SECTION NEAR INPUT
    with st.expander("➕", expanded=False):
        st.markdown("<div class='tool-panel'>", unsafe_allow_html=True)

        tab1, tab2, tab3, tab4 = st.tabs(["📄 PDF", "🖼️ Image", "🌐 Website", "🎤 Voice"])

        with tab1:
            uploaded_pdf = st.file_uploader("Upload PDF", type=["pdf"])
            if uploaded_pdf is not None:
                st.session_state.pdf_text = extract_pdf_text(uploaded_pdf)
                st.success("PDF uploaded successfully")

        with tab2:
            uploaded_image = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
            if uploaded_image is not None:
                st.session_state.uploaded_image = uploaded_image
                st.image(uploaded_image, caption="Uploaded image", use_container_width=True)
                st.success("Image uploaded successfully")

        with tab3:
            website_url = st.text_input("Paste website URL")
            if st.button("Read Website"):
                if website_url:
                    st.session_state.website_text = scrape_website(website_url)

                    if st.session_state.website_text:
                        st.success("Website loaded successfully")
                    else:
                        st.error("Could not read website")

        with tab4:
            audio_bytes = audio_recorder()
            voice_text = None

            if audio_bytes:
                st.audio(audio_bytes, format="audio/wav")
                voice_text = speech_to_text(audio_bytes)

                if voice_text:
                    st.success(f"You said: {voice_text}")
                else:
                    st.warning("Could not understand audio")

        st.markdown("</div>", unsafe_allow_html=True)

    user_input = st.chat_input("Message AI Super Chatbot...")

    try:
        if voice_text:
            user_input = voice_text
    except NameError:
        pass

# ================= PROCESS CHAT =================
if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    context = ""

    if st.session_state.pdf_text:
        context += f"\nPDF Content:\n{st.session_state.pdf_text[:8000]}"

    if st.session_state.website_text:
        context += f"\nWebsite Content:\n{st.session_state.website_text[:8000]}"

    try:
        if st.session_state.uploaded_image:
            image = Image.open(st.session_state.uploaded_image)

            response = model.generate_content(
                [
                    f"""
You are acting as: {personality}

User Question:
{user_input}

Use the uploaded image if needed.
Use the PDF or website context if needed.

Context:
{context}
""",
                    image
                ]
            )
        else:
            prompt = f"""
You are acting as: {personality}

Context:
{context}

User Question:
{user_input}

Instructions:
- Answer normally if there is no PDF, website, or image question.
- If PDF is uploaded and the question is about PDF, answer from PDF.
- If website is loaded and the question is about website, answer from website.
- Keep the answer clear and professional.
"""
            response = model.generate_content(prompt)

        bot_reply = response.text

    except Exception:
        bot_reply = "Sorry, something went wrong. Please check your API key, quota, file, or internet connection."

    st.session_state.messages.append({
        "role": "assistant",
        "content": bot_reply
    })

    if speak_reply:
        audio_file = text_to_speech(bot_reply)
        st.audio(audio_file, format="audio/mp3")

    st.rerun()