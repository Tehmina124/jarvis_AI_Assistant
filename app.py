
"""
JARVIS AI Assistant - Tehmina Anwar
Streamlit Application
"""

import ast
import base64
import json
import operator
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from ddgs import DDGS
from pypdf import PdfReader
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder


# ==================== CONFIGURATION ====================

st.set_page_config(
    page_title="JARVIS AI Assistant",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

MEMORY_FILE = DATA_DIR / "memory.json"
NOTES_FILE = DATA_DIR / "notes.json"
TASKS_FILE = DATA_DIR / "tasks.json"

def get_setting(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)

API_KEY = get_setting("GROQ_API_KEY").strip()
MODEL = get_setting("GROQ_MODEL", "openai/gpt-oss-120b")
VISION_MODEL = get_setting(
    "GROQ_VISION_MODEL",
    "qwen/qwen3.8-27b"
)

USERNAME = get_setting("JARVIS_USERNAME", "Tehmina")
PASSWORD = get_setting("JARVIS_PASSWORD", "12345")

client = Groq(api_key=API_KEY) if API_KEY else None


# ==================== DESIGN ====================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg, #081226, #101b35, #07101f
    );
}
[data-testid="stSidebar"] {
    background: #0b1529;
}
h1, h2, h3, p, label {
    color: #e8f3ff;
}
.hero {
    padding: 22px;
    border: 1px solid #24466b;
    border-radius: 18px;
    background: linear-gradient(110deg, #102746, #101a32);
}
.hero p {
    color: #9fb9d5;
}
div.stButton > button {
    border-radius: 10px;
    border: 1px solid #2874a6;
}
</style>
""", unsafe_allow_html=True)


# ==================== JSON STORAGE ====================

def read_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (OSError, json.JSONDecodeError):
        pass
    return default


def write_json(path, value):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def load_memory():
    value = read_json(MEMORY_FILE, [])
    return value if isinstance(value, list) else []


def save_memory(role, content):
    memory = load_memory()

    memory.append({
        "role": role,
        "content": str(content)[:3000],
        "time": datetime.now().isoformat(timespec="seconds")
    })

    write_json(MEMORY_FILE, memory[-200:])


def recent_history(limit=10):
    history = []

    for item in load_memory()[-limit:]:
        role = item.get("role")
        content = item.get("content", "")

        if role in {"user", "assistant"} and content:
            history.append({
                "role": role,
                "content": content
            })

    return history


# ==================== AI ASSISTANT ====================

def ask_ai(prompt, system=None, history=None):

    if not client:
        return "Groq API key missing. Add GROQ_API_KEY to your Secrets."

    messages = [{
        "role": "system",
        "content": system or (
            "You are JARVIS, a helpful AI assistant created for Tehmina. "
            "Answer clearly and use simple explanations."
        )
    }]

    if history:
        messages.extend(history[-10:])

    messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.4,
            max_tokens=1600
        )

        return (
            response.choices[0].message.content
            or "No response received."
        ).strip()

    except Exception as exc:
        return f"AI request error: {exc}"


# ==================== CAMERA IMAGE ANALYSIS ====================

def analyze_image(image_bytes, question):

    if not client:
        return "Groq API key missing."

    encoded_image = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    image_url = f"data:image/jpeg;base64,{encoded_image}"

    try:
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": question
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }],
            temperature=0.3,
            max_tokens=1200
        )

        return (
            response.choices[0].message.content
            or "No response received."
        ).strip()

    except Exception as exc:
        return f"Image analysis error: {exc}"


# ==================== VOICE ASSISTANT ====================

def transcribe_audio(audio_bytes):

    if not client:
        return "Groq API key missing."

    try:
        response = client.audio.transcriptions.create(
            file=("voice.wav", audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="text"
        )

        return str(response).strip()

    except Exception as exc:
        return f"Voice transcription error: {exc}"


def speak_text(text):

    try:
        audio_path = DATA_DIR / "jarvis_response.mp3"

        gTTS(
            text=text[:4500],
            lang="en"
        ).save(str(audio_path))

        st.audio(
            str(audio_path),
            format="audio/mp3"
        )

    except Exception as exc:
        st.error(f"Voice playback error: {exc}")


# ==================== SAFE CALCULATOR ====================

def calculate(expression):

    binary_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow
    }

    unary_ops = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg
    }

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

        if isinstance(node, ast.BinOp):
            if type(node.op) in binary_ops:

                right = evaluate(node.right)

                if isinstance(node.op, ast.Pow) and abs(right) > 100:
                    raise ValueError("Exponent too large.")

                result = binary_ops[type(node.op)](
                    evaluate(node.left),
                    right
                )

                if isinstance(result, (int, float)):
                    if abs(result) > 1e100:
                        raise ValueError("Result too large.")

                return result

        if isinstance(node, ast.UnaryOp):
            if type(node.op) in unary_ops:
                return unary_ops[type(node.op)](
                    evaluate(node.operand)
                )

        raise ValueError("Invalid mathematical expression.")

    return evaluate(ast.parse(expression, mode="eval"))


# ==================== WEB SEARCH ====================

def web_search(query):

    results = []

    try:
        with DDGS() as search_client:

            for item in search_client.text(
                query,
                max_results=6
            ):

                results.append({
                    "title": item.get("title", ""),
                    "body": item.get("body", ""),
                    "href": item.get("href", "")
                })

    except Exception as exc:
        st.error(f"Search error: {exc}")

    return results


def show_search_results(results, query):

    st.subheader(f"Search Results: {query}")

    if not results:
        st.info("No results found.")

    for index, item in enumerate(results, 1):

        st.markdown(
            f"**{index}. [{item['title']}]({item['href']})**"
        )

        st.write(item["body"])

    st.markdown(
        f"[Open Google Search](https://www.google.com/search?q={quote_plus(query)})"
    )


# ==================== PDF FUNCTIONS ====================

def extract_pdf(uploaded_file):

    try:
        reader = PdfReader(uploaded_file)

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        return text, len(reader.pages)

    except Exception:
        return "", 0


# ==================== SESSION STATE ====================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""


# ==================== LOGIN ====================

if not st.session_state.logged_in:

    st.markdown("""
    <div class="hero">
        <h1>🤖 JARVIS AI ASSISTANT</h1>
        <p>Created by Tehmina Anwar</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.subheader("🔐 Login")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:

            if username == USERNAME and password == PASSWORD:

                st.session_state.logged_in = True
                st.rerun()

            else:
                st.error("Invalid username or password.")

    st.stop()


# ==================== SIDEBAR ====================

with st.sidebar:

    st.markdown("## 🤖 JARVIS")

    st.caption("AI Assistant | Tehmina Anwar")

    page = st.radio(
        "Navigation",
        [
            "AI Chat",
            "Voice Assistant",
            "Camera Assistant",
            "Calculator",
            "Date & Time",
            "Web Search",
            "Study Assistant",
            "Coding Assistant",
            "Notes Manager",
            "Task Manager",
            "PDF Assistant",
            "Conversation Memory",
            "Email & Message Writer",
            "Help"
        ]
    )

    st.divider()

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.rerun()


# ==================== MAIN HEADER ====================

st.markdown("""
<div class="hero">
    <h1>🤖 JARVIS AI ASSISTANT</h1>
    <p>Your Personal AI Assistant</p>
</div>
""", unsafe_allow_html=True)


# ==================== 1. AI CHAT ====================

if page == "AI Chat":

    st.subheader("💬 AI Chat")

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Message JARVIS...")

    if prompt:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt
        })

        save_memory("user", prompt)

        with st.chat_message("user"):
            st.markdown(prompt)

        search_match = re.match(
            r"^(?:search(?: the web)?(?: for)?|google(?: search)?|look up)\s+(.+)$",
            prompt.strip(),
            flags=re.I
        )

        if search_match:

            query = search_match.group(1)

            results = web_search(query)

            show_search_results(results, query)

            answer = f"Web search performed for: {query}"

        else:

            with st.spinner("JARVIS is thinking..."):

                answer = ask_ai(
                    prompt,
                    history=recent_history()
                )

            with st.chat_message("assistant"):
                st.markdown(answer)

        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": answer
        })

        save_memory("assistant", answer)

    if st.button("Clear Chat"):
        st.session_state.chat_messages = []
        st.rerun()


# ==================== 2. VOICE ASSISTANT ====================

elif page == "Voice Assistant":

    st.subheader("🎙️ Voice Assistant")

    st.write(
        "Speak to JARVIS using your microphone."
    )

    audio = mic_recorder(
        start_prompt="🎙️ Start Recording",
        stop_prompt="⏹️ Stop Recording",
        key="jarvis_mic"
    )

    if audio and audio.get("bytes"):

        st.success("Voice recording received.")

        if st.button("Process My Voice"):

            with st.spinner("JARVIS is listening..."):

                spoken_text = transcribe_audio(
                    audio["bytes"]
                )

            if (
                spoken_text
                and not spoken_text.startswith("Voice transcription error")
                and not spoken_text.startswith("Groq API")
            ):

                st.info(f"You said: {spoken_text}")

                save_memory("user", spoken_text)

                with st.spinner("JARVIS is thinking..."):

                    response = ask_ai(
                        spoken_text,
                        history=recent_history()
                    )

                st.markdown("### JARVIS")

                st.write(response)

                save_memory("assistant", response)

                speak_text(response)

            else:
                st.error(spoken_text)


# ==================== 3. CAMERA ASSISTANT ====================

elif page == "Camera Assistant":

    st.subheader("📷 Camera Assistant")

    st.write(
        "Capture an image and ask JARVIS to analyze it."
    )

    photo = st.camera_input("Take a picture")

    if photo:

        st.image(
            photo,
            caption="Captured Image",
            use_container_width=True
        )

        question = st.text_area(
            "Ask something about this image",
            value="Describe this image and explain its important details."
        )

        if st.button("Analyze Image"):

            with st.spinner("JARVIS is analyzing the image..."):

                answer = analyze_image(
                    photo.getvalue(),
                    question
                )

            st.markdown("### JARVIS Analysis")

            st.write(answer)


# ==================== 4. CALCULATOR ====================

elif page == "Calculator":

    st.subheader("🧮 Calculator")

    expression = st.text_input(
        "Enter calculation",
        placeholder="25 * 50"
    )

    if st.button("Calculate"):

        try:
            st.success(
                f"Answer: {calculate(expression)}"
            )

        except Exception as exc:
            st.error(str(exc))


# ==================== 5. DATE AND TIME ====================

elif page == "Date & Time":

    st.subheader("🕒 Date and Time")

    st.metric(
        "Current Time",
        datetime.now().strftime("%I:%M:%S %p")
    )

    st.write(
        datetime.now().strftime("%A, %d %B %Y")
    )


# ==================== 6. WEB SEARCH ====================

elif page == "Web Search":

    st.subheader("🌐 Web Search")

    query = st.text_input("Search anything")

    if st.button("Search") and query.strip():

        with st.spinner("Searching..."):
            results = web_search(query)

        show_search_results(results, query)


# ==================== 7. STUDY ASSISTANT ====================

elif page == "Study Assistant":

    st.subheader("📚 Study Assistant")

    topic = st.text_area("Enter topic or question")

    if st.button("Explain Topic") and topic.strip():

        with st.spinner("Preparing explanation..."):

            answer = ask_ai(
                "Teach this topic to a beginner using simple language, "
                "headings, examples, and a short quiz:\n\n" + topic,
                system="You are a patient beginner-friendly study tutor."
            )

        st.markdown(answer)


# ==================== 8. CODING ASSISTANT ====================

elif page == "Coding Assistant":

    st.subheader("💻 Coding Assistant")

    question = st.text_area(
        "Enter your coding problem"
    )

    if st.button("Get Coding Help") and question.strip():

        with st.spinner("JARVIS is working..."):

            answer = ask_ai(
                "Help with this programming task. Give correct code "
                "when needed and explain how to run it:\n\n" + question,
                system="You are a practical Python and software development mentor."
            )

        st.markdown(answer)


# ==================== 9. NOTES MANAGER ====================

elif page == "Notes Manager":

    st.subheader("📝 Notes Manager")

    notes = read_json(NOTES_FILE, [])

    if not isinstance(notes, list):
        notes = []

    tab1, tab2 = st.tabs([
        "Add Note",
        "View Notes"
    ])

    with tab1:

        with st.form("note_form"):

            title = st.text_input("Note Title")

            content = st.text_area("Note Content")

            save_note = st.form_submit_button("Save Note")

        if save_note and content.strip():

            notes.append({
                "title": title or "Untitled",
                "content": content,
                "created": datetime.now().isoformat()
            })

            write_json(NOTES_FILE, notes)

            st.success("Note saved.")

            st.rerun()

    with tab2:

        if not notes:
            st.info("No notes saved.")

        for index, note in enumerate(notes):

            with st.expander(note.get("title", "Untitled")):

                st.write(note.get("content", ""))

                if st.button(
                    "Delete",
                    key=f"note_{index}"
                ):

                    notes.pop(index)

                    write_json(NOTES_FILE, notes)

                    st.rerun()


# ==================== 10. TASK MANAGER ====================

elif page == "Task Manager":

    st.subheader("✅ Task Manager")

    tasks = read_json(TASKS_FILE, [])

    if not isinstance(tasks, list):
        tasks = []

    with st.form("task_form"):

        task_text = st.text_input("New Task")

        add_task = st.form_submit_button("Add Task")

    if add_task and task_text.strip():

        tasks.append({
            "task": task_text,
            "done": False,
            "created": datetime.now().isoformat()
        })

        write_json(TASKS_FILE, tasks)

        st.rerun()

    if not tasks:
        st.info("No tasks available.")

    for index, task in enumerate(tasks):

        col1, col2 = st.columns([5, 1])

        with col1:

            completed = st.checkbox(
                task.get("task", ""),
                value=task.get("done", False),
                key=f"task_{index}"
            )

            if completed != task.get("done", False):

                tasks[index]["done"] = completed

                write_json(TASKS_FILE, tasks)

                st.rerun()

        with col2:

            if st.button("Delete", key=f"del_task_{index}"):

                tasks.pop(index)

                write_json(TASKS_FILE, tasks)

                st.rerun()


# ==================== 11. PDF ASSISTANT ====================

elif page == "PDF Assistant":

    st.subheader("📄 PDF Assistant")

    uploaded_pdf = st.file_uploader(
        "Upload PDF",
        type=["pdf"]
    )

    if uploaded_pdf and st.button("Load PDF"):

        text, pages = extract_pdf(uploaded_pdf)

        if text.strip():

            st.session_state.pdf_text = text

            st.success(
                f"PDF loaded successfully. Pages: {pages}"
            )

        else:
            st.error("No selectable text found in this PDF.")

    if st.session_state.pdf_text:

        st.success("PDF is ready.")

        tab1, tab2 = st.tabs([
            "Ask Questions",
            "Summarize PDF"
        ])

        with tab1:

            question = st.text_input(
                "Ask a question about PDF"
            )

            if st.button("Ask JARVIS") and question.strip():

                answer = ask_ai(
                    "Answer using this PDF content. If the answer is "
                    "not present, say so.\n\n"
                    + st.session_state.pdf_text[:18000]
                    + "\n\nQuestion: "
                    + question
                )

                st.markdown(answer)

                save_memory("user", question)
                save_memory("assistant", answer)

        with tab2:

            if st.button("Summarize PDF"):

                summary = ask_ai(
                    "Summarize this PDF using headings, key points "
                    "and conclusion:\n\n"
                    + st.session_state.pdf_text[:18000]
                )

                st.markdown(summary)

        if st.button("Clear PDF"):
            st.session_state.pdf_text = ""
            st.rerun()


# ==================== 12. CONVERSATION MEMORY ====================

elif page == "Conversation Memory":

    st.subheader("🧠 Conversation Memory")

    memory = load_memory()

    st.metric(
        "Saved Conversation Entries",
        len(memory)
    )

    for item in memory[-30:][::-1]:

        with st.expander(
            f"{item.get('role')} - {item.get('time')}"
        ):

            st.write(item.get("content", ""))

    if st.button("Clear All Memory"):

        write_json(MEMORY_FILE, [])

        st.success("Memory cleared.")

        st.rerun()


# ==================== 13. EMAIL WRITER ====================

elif page == "Email & Message Writer":

    st.subheader("✉️ Email and Message Writer")

    purpose = st.text_area(
        "What is your email or message about?"
    )

    tone = st.selectbox(
        "Select Tone",
        ["Professional", "Friendly", "Formal"]
    )

    if st.button("Write Message") and purpose.strip():

        answer = ask_ai(
            f"Write a ready-to-send email or message.\n"
            f"Purpose: {purpose}\nTone: {tone}\n"
            "Include a subject if it is an email. Do not invent facts.",
            system="You are a professional writing assistant."
        )

        st.markdown(answer)


# ==================== 14. HELP ====================

elif page == "Help":

    st.subheader("❓ JARVIS Help")

    st.markdown("""
    ### AI Chat
    - Ask any question.
    - Search for information.
    - Ask for explanations.

    ### Voice Assistant
    1. Allow microphone permission.
    2. Start recording.
    3. Speak to JARVIS.
    4. Stop recording and process your voice.
    5. Listen to JARVIS's response.

    ### Camera Assistant
    1. Open Camera Assistant.
    2. Allow camera permission.
    3. Capture a picture.
    4. Ask a question about the image.
    5. Click Analyze Image.

    ### PDF Assistant
    - Upload a PDF.
    - Ask questions.
    - Generate PDF summaries.

    ### Other Features
    - Calculator
    - Date and Time
    - Web Search
    - Study Assistant
    - Coding Assistant
    - Notes Manager
    - Task Manager
    - Conversation Memory
    - Email Writer
    """)

    st.caption("JARVIS AI Assistant | Created by Tehmina Anwar")


st.sidebar.divider()
st.sidebar.caption("JARVIS AI Assistant © Tehmina Anwar")
