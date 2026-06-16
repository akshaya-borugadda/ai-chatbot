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
    page_title="AI Super Chatbot",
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
    st.session_state.theme = "Light"

# ================= CSS =================
def apply_css(theme):
    if theme == "Dark":
        bg = "#181416"
        card = "#201A1D"
        input_bg = "#2D2529"
        text = "#F9FAFB"
        subtext = "#9CA3AF"
        border = "#4C2A3C"
        accent = "#F472B6"
        accent_hover = "#EC4899"
        chat_user_bg = "#3A1F2D"
        chat_user_border = "#5C3146"
        chat_bot_bg = "#201A1D"
        chat_bot_border = "#4C2A3C"
        shadow = "0 10px 25px -5px rgba(0, 0, 0, 0.3)"
        card_shadow = "0 4px 6px -1px rgba(0, 0, 0, 0.2)"
    else:
        bg = "#FFF7FA"
        card = "#FFFFFF"
        input_bg = "#FFFFFF"
        text = "#1F2937"
        subtext = "#6B7280"
        border = "#FBCFE8"
        accent = "#EC4899"
        accent_hover = "#DB2777"
        chat_user_bg = "#FDF2F8"
        chat_user_border = "#FBCFE8"
        chat_bot_bg = "#FFFFFF"
        chat_bot_border = "#E5E7EB"
        shadow = "0 10px 25px -5px rgba(244, 114, 182, 0.05)"
        card_shadow = "0 4px 6px -1px rgba(244, 114, 182, 0.05)"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

        /* App container styling */
        .stApp, [data-testid="stAppViewContainer"] {{
            background: {bg} !important;
            color: {text} !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }}

        header {{
            background: transparent !important;
        }}

        /* Sidebar styling */
        section[data-testid="stSidebar"] {{
            background: {card} !important;
            border-right: 1px solid {border} !important;
        }}

        section[data-testid="stSidebar"] h1, 
        section[data-testid="stSidebar"] h2, 
        section[data-testid="stSidebar"] h3, 
        section[data-testid="stSidebar"] p, 
        section[data-testid="stSidebar"] label, 
        section[data-testid="stSidebar"] span {{
            color: {text} !important;
        }}

        /* Global Typography overrides */
        h1, h2, h3, h4, h5, h6, p, label, li, ul, ol {{
            color: {text} !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }}

        .main-title, .subtitle, .feature-badge, .assistant-panel, .active-box, .inactive-box, div[data-testid="stChatMessageContent"] {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }}

        /* Hero Container */
        .hero-container {{
            text-align: center;
            padding: 2.5rem 1.5rem;
            background: {card};
            border-radius: 24px;
            border: 1px solid {border};
            margin-bottom: 2rem;
            box-shadow: {shadow};
        }}

        .main-title {{
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, {accent} 0%, #F472B6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
            letter-spacing: -0.025em;
        }}

        .subtitle {{
            font-size: 1.05rem;
            color: {subtext} !important;
            margin-bottom: 1.25rem;
            font-weight: 400;
        }}

        .features-container {{
            display: flex;
            justify-content: center;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin-top: 0.75rem;
        }}

        .feature-badge {{
            background: {bg};
            border: 1px solid {border};
            color: {accent} !important;
            padding: 0.35rem 0.85rem;
            border-radius: 9999px;
            font-size: 0.8rem;
            font-weight: 600;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02);
            transition: all 0.2s ease;
        }}

        .feature-badge:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(0,0,0,0.04);
        }}

        /* Chat area styling and message centering */
        div[data-testid="stChatMessage"] {{
            max-width: 850px !important;
            margin: 1rem auto !important;
            background-color: transparent !important;
            border: none !important;
            padding: 0.5rem 0 !important;
        }}

        /* User messages styles */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
        div[data-testid="stChatMessage"]:has(img[alt="user"]),
        div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {{
            flex-direction: row-reverse !important;
        }}

        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) div[data-testid="stChatMessageContent"],
        div[data-testid="stChatMessage"]:has(img[alt="user"]) div[data-testid="stChatMessageContent"],
        div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) div[data-testid="stChatMessageContent"] {{
            background-color: {chat_user_bg} !important;
            border: 1px solid {chat_user_border} !important;
            color: {text} !important;
            border-radius: 20px 20px 4px 20px !important;
            padding: 12px 16px !important;
            box-shadow: {card_shadow} !important;
            text-align: left !important;
        }}

        /* Assistant messages styles */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]),
        div[data-testid="stChatMessage"]:has(img[alt="assistant"]),
        div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {{
            flex-direction: row !important;
        }}

        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"],
        div[data-testid="stChatMessage"]:has(img[alt="assistant"]) div[data-testid="stChatMessageContent"],
        div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) div[data-testid="stChatMessageContent"] {{
            background-color: {chat_bot_bg} !important;
            border: 1px solid {chat_bot_border} !important;
            color: {text} !important;
            border-radius: 20px 20px 20px 4px !important;
            padding: 12px 16px !important;
            box-shadow: {card_shadow} !important;
            text-align: left !important;
        }}

        /* Chat input container and textarea styling */
        div[data-testid="stChatInput"] {{
            max-width: 850px !important;
            margin: auto !important;
            background: transparent !important;
        }}

        div[data-testid="stChatInput"] textarea {{
            background: {input_bg} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 24px !important;
            padding: 12px 18px !important;
            box-shadow: {card_shadow} !important;
            transition: all 0.2s ease !important;
        }}

        div[data-testid="stChatInput"] textarea:focus {{
            border-color: {accent} !important;
            box-shadow: 0 4px 16px rgba(236, 72, 153, 0.1) !important;
        }}

        div[data-testid="stChatInput"] button {{
            background: {accent} !important;
            color: white !important;
            border-radius: 50% !important;
            transition: all 0.2s ease !important;
        }}

        div[data-testid="stChatInput"] button:hover {{
            background: {accent_hover} !important;
        }}

        /* Assistant mode and active context panel (right column) */
        .assistant-panel {{
            background: {card};
            border: 1px solid {border};
            border-radius: 20px;
            padding: 1.5rem;
            box-shadow: {card_shadow};
            margin-top: 1rem;
        }}

        .active-box {{
            background: {chat_user_bg};
            border: 1px solid {chat_user_border};
            border-radius: 12px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.75rem;
            font-size: 0.85rem;
            font-weight: 600;
            color: {accent} !important;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}

        .inactive-box {{
            background: {bg};
            border: 1px solid {border};
            opacity: 0.6;
            border-radius: 12px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.75rem;
            font-size: 0.85rem;
            font-weight: 500;
            color: {subtext} !important;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}

        /* Expander (Upload tools) styling */
        div[data-testid="stExpander"] {{
            background: {card} !important;
            border: 1px solid {border} !important;
            border-radius: 16px !important;
            box-shadow: {card_shadow} !important;
            overflow: hidden !important;
            margin-bottom: 1.25rem !important;
            max-width: 850px !important;
            margin: auto !important;
        }}

        div[data-testid="stExpander"] details {{
            border: none !important;
        }}

        div[data-testid="stExpander"] summary {{
            background: {chat_user_bg} !important;
            padding: 0.75rem 1.25rem !important;
            color: {accent} !important;
            font-weight: 600 !important;
            border-radius: 16px !important;
        }}

        div[data-testid="stExpander"] summary:hover {{
            color: {accent_hover} !important;
        }}

        .tool-panel {{
            padding: 0.5rem 0.25rem;
        }}

        /* Tabs custom styling */
        button[data-baseweb="tab"] {{
            color: {subtext} !important;
            font-weight: 500 !important;
            border-bottom: 2px solid transparent !important;
            background: transparent !important;
        }}

        button[aria-selected="true"] {{
            color: {accent} !important;
            border-bottom: 2px solid {accent} !important;
            font-weight: 600 !important;
        }}

        /* Primary Action Buttons */
        .stButton > button {{
            background: {accent} !important;
            color: white !important;
            border-radius: 12px !important;
            border: 1px solid {accent} !important;
            padding: 0.5rem 1rem !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
            width: 100% !important;
            box-shadow: 0 2px 4px rgba(236, 72, 153, 0.1) !important;
        }}

        .stButton > button:hover {{
            background: {accent_hover} !important;
            border-color: {accent_hover} !important;
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 6px rgba(236, 72, 153, 0.15) !important;
        }}

        /* Secondary/Outline Buttons (like Download, Clear) */
        .stDownloadButton > button, 
        .sidebar-btn > div > button {{
            background: {card} !important;
            color: {accent} !important;
            border-radius: 12px !important;
            border: 1px solid {border} !important;
            padding: 0.5rem 1rem !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
            width: 100% !important;
        }}

        .stDownloadButton > button:hover,
        .sidebar-btn > div > button:hover {{
            background: {chat_user_bg} !important;
            border-color: {accent} !important;
            color: {accent} !important;
            transform: translateY(-1px) !important;
        }}

        /* File uploader custom */
        div[data-testid="stFileUploader"] {{
            background: {chat_user_bg} !important;
            border: 1px dashed {border} !important;
            border-radius: 12px !important;
            padding: 1rem !important;
        }}

        div[data-testid="stFileUploader"] section {{
            background: transparent !important;
        }}

        /* Radio Buttons */
        div[data-testid="stRadio"] label {{
            color: {text} !important;
        }}

        /* Inputs & Textareas */
        input, textarea, select {{
            background: {input_bg} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
        }}

        input:focus, textarea:focus {{
            border-color: {accent} !important;
            box-shadow: 0 0 0 1px {accent} !important;
        }}

        /* Success/Error/Warning Alert box customization */
        div[data-testid="element-container"] > div.stAlert {{
            border-radius: 12px !important;
            border: 1px solid {border} !important;
            background-color: {card} !important;
        }}

        .block-container {{
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
        }}

        /* Hide Streamlit default branding watermark */
        #MainMenu, footer, header {{
            visibility: hidden;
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
    st.markdown("<h2 style='font-size: 1.5rem; font-weight: 700; margin-bottom: 1.5rem;'>⚙️ Settings</h2>", unsafe_allow_html=True)

    theme = st.radio("Theme", ["Light", "Dark"])
    st.session_state.theme = theme

    personality = st.radio(
        "🧠 Assistant Mode",
        [
            "Normal Assistant",
            "AI Teacher",
            "Coding Expert",
            "Motivational Coach",
            "Interview Trainer"
        ]
    )

    speak_reply = st.checkbox("🔊 Voice Reply")

    st.markdown("<hr style='border: none; border-top: 1px solid #E5E7EB; margin: 1.5rem 0;' />", unsafe_allow_html=True)
    st.markdown("<h3 style='font-size: 1.1rem; font-weight: 600; margin-bottom: 0.75rem;'>📌 Context Status</h3>", unsafe_allow_html=True)

    if st.session_state.pdf_text:
        st.markdown("<div class='active-box'>📄 PDF Context Active</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='inactive-box'>📄 No PDF Uploaded</div>", unsafe_allow_html=True)

    if st.session_state.uploaded_image:
        st.markdown("<div class='active-box'>🖼️ Image Context Active</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='inactive-box'>🖼️ No Image Uploaded</div>", unsafe_allow_html=True)

    if st.session_state.website_text:
        st.markdown("<div class='active-box'>🌐 Website Context Active</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='inactive-box'>🌐 No Website Loaded</div>", unsafe_allow_html=True)

    st.markdown("<hr style='border: none; border-top: 1px solid #E5E7EB; margin: 1.5rem 0;' />", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-btn'>", unsafe_allow_html=True)
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    if st.button("Clear Uploaded Data"):
        st.session_state.pdf_text = ""
        st.session_state.website_text = ""
        st.session_state.uploaded_image = None
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.download_button(
        "Download Chat",
        data=export_chat(),
        file_name="chat_history.txt",
        mime="text/plain"
    )

apply_css(st.session_state.theme)

# ================= LAYOUT =================
main_col, right_col = st.columns([2.8, 1])

# Personality details for the right panel
personality_details = {
    "Normal Assistant": {"emoji": "🤖", "desc": "A helpful, friendly, and general-purpose AI assistant."},
    "AI Teacher": {"emoji": "👩‍🏫", "desc": "A patient educator who explains concepts simply and clearly."},
    "Coding Expert": {"emoji": "💻", "desc": "A software engineering specialist who helps with debugging and writing code."},
    "Motivational Coach": {"emoji": "🔥", "desc": "An inspiring coach who keeps you motivated and focused on goals."},
    "Interview Trainer": {"emoji": "💼", "desc": "A professional mock interviewer who helps you practice and prepare."}
}

# ================= RIGHT ASSISTANT BAR =================
with right_col:
    st.markdown("<div class='assistant-panel'>", unsafe_allow_html=True)

    details = personality_details[personality]
    st.markdown(
        f"""
        <div style="text-align: center; margin-bottom: 1.25rem;">
            <div style="font-size: 3.5rem; margin-bottom: 0.5rem;">{details['emoji']}</div>
            <h3 style="margin: 0; font-size: 1.25rem; font-weight: 700; color: { '#F9FAFB' if st.session_state.theme == 'Dark' else '#1F2937' };">{personality}</h3>
            <p style="font-size: 0.85rem; color: #6B7280; margin-top: 0.5rem; line-height: 1.4;">{details['desc']}</p>
        </div>
        <div style="margin-top: 1.5rem; padding: 0.75rem; background: {'#3A1F2D' if st.session_state.theme == 'Dark' else '#FFF7FA'}; border: 1px solid {'#5C3146' if st.session_state.theme == 'Dark' else '#FBCFE8'}; border-radius: 12px; text-align: center; font-size: 0.8rem; font-weight: 600; color: {'#F472B6' if st.session_state.theme == 'Dark' else '#EC4899'};">
            Active Mode
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

# ================= MAIN CHAT =================
with main_col:
    # Top hero section
    st.markdown(
        """
        <div class="hero-container">
            <div class="main-title">🤖 AI Super Chatbot</div>
            <div class="subtitle">Chat with AI using text, PDF, websites, images, and voice.</div>
            <div class="features-container">
                <span class="feature-badge">📄 PDF Chat</span>
                <span class="feature-badge">🌐 Website Chat</span>
                <span class="feature-badge">🖼️ Image Understanding</span>
                <span class="feature-badge">🎤 Voice Assistant</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<div class='chat-area'>", unsafe_allow_html=True)

    for idx, message in enumerate(st.session_state.messages):
        role = message["role"]
        with st.chat_message(role):
            st.write(message["content"])

    st.markdown("</div>", unsafe_allow_html=True)

    # UPLOAD TOOLS CARD (st.expander styled via custom CSS)
    with st.expander("➕ Attach files, links, or record voice", expanded=False):
        st.markdown("<div class='tool-panel'>", unsafe_allow_html=True)

        tab1, tab2, tab3, tab4 = st.tabs(["📄 PDF", "🖼️ Image", "🌐 Website", "🎤 Voice"])

        with tab1:
            uploaded_pdf = st.file_uploader("Upload PDF file", type=["pdf"])
            if uploaded_pdf is not None:
                st.session_state.pdf_text = extract_pdf_text(uploaded_pdf)
                st.success("PDF uploaded and parsed successfully!")

        with tab2:
            uploaded_image = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
            if uploaded_image is not None:
                st.session_state.uploaded_image = uploaded_image
                st.image(uploaded_image, caption="Uploaded Image Preview", use_container_width=True)
                st.success("Image uploaded successfully!")

        with tab3:
            website_url = st.text_input("Enter website URL")
            if st.button("Load and Parse Website"):
                if website_url:
                    st.session_state.website_text = scrape_website(website_url)
                    if st.session_state.website_text:
                        st.success("Website loaded and content parsed successfully!")
                    else:
                        st.error("Could not read website. Please check the URL.")

        with tab4:
            st.markdown("<div style='text-align: center; margin: 10px 0;'>", unsafe_allow_html=True)
            audio_bytes = audio_recorder(
                text="Click to record voice",
                recording_color="#EC4899",
                neutral_color="#6B7280"
            )
            st.markdown("</div>", unsafe_allow_html=True)
            voice_text = None

            if audio_bytes:
                st.audio(audio_bytes, format="audio/wav")
                voice_text = speech_to_text(audio_bytes)

                if voice_text:
                    st.success(f"Recognized Speech: {voice_text}")
                else:
                    st.warning("Could not recognize speech. Please try speaking clearly.")

        st.markdown("</div>", unsafe_allow_html=True)

    # Chat Input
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