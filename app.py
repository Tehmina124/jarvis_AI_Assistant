import os
import re
import ast
import json
import base64
import operator
from pathlib import Path
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from ddgs import DDGS
from pypdf import PdfReader
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

# ---------------- CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="JARVIS AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = "openai/gpt-oss-120b"
VISION_MODEL = os.getenv(
    "GROQ_VISION_MODEL",
    "qwen/qwen3.8-27b"
)

client = Groq(api_key=API_KEY) if API_KEY else None

# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "notes" not in st.session_state:
    st.session_state.notes = []

if "tasks" not in st.session_state:
    st.session_state.tasks = []


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #06152e, #0b2850, #071a36);
    color: white;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 0.5rem;
    max-width: 1250px;
}

.jarvis-banner {
    background: linear-gradient(135deg, #020617, #0b1f46, #123b75);
    border: 1px solid #60a5fa;
    border-radius: 22px;
    padding: 30px 15px;
    margin: 0 0 22px 0;
    text-align: center;
    box-shadow: 0 8px 35px rgba(37, 99, 235, 0.35);
}

.jarvis-banner h1 {
    color: white;
    font-size: clamp(32px, 5vw, 65px);
    font-weight: 950;
    letter-spacing: 5px;
    margin: 0;
    text-shadow: 0 0 18px #60a5fa;
}

.login-card-title {
    color: white;
    text-align: center;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 5px;
}

.login-card-subtitle {
    color: #bfdbfe;
    text-align: center;
    margin-bottom: 20px;
    font-size: 14px;
}

div[data-testid="stForm"] {
    background: rgba(12, 38, 75, 0.97);
    border: 1px solid #3b82f6;
    border-radius: 20px;
    padding: 25px;
    box-shadow: 0 10px 35px rgba(0,0,0,0.3);
}

div[data-testid="stTextInput"] label {
    color: white !important;
    font-weight: 700;
}

div[data-testid="stTextInput"] input {
    background: #f8fbff !important;
    color: #10213c !important;
    border: 2px solid #60a5fa !important;
    border-radius: 10px !important;
    min-height: 44px;
}

div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg, #2563eb, #0284c7);
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 45px;
    font-weight: 800;
    width: 100%;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #1d4ed8;
    color: white;
}

.stButton > button {
    background: #1765c1;
    color: white;
    border: 1px solid #3b82f6;
    border-radius: 10px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #0878ca;
    color: white;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #06152e, #10345f);
}

section[data-testid="stSidebar"] * {
    color: white;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(37, 99, 235, 0.12);
    padding: 8px;
    border-radius: 8px;
    margin-bottom: 5px;
}

.feature-card {
    background: #102b50;
    border: 1px solid #2563a8;
    border-radius: 15px;
    padding: 20px;
    min-height: 125px;
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #93c5fd;
}

.feature-card p {
    color: #e2e8f0;
}

h1, h2, h3 {
    color: #ffffff;
}

@media (max-height: 750px) {
    .block-container { padding-top: 0.3rem; }
    .jarvis-banner { padding: 18px 10px; margin-bottom: 14px; }
    div[data-testid="stForm"] { padding: 16px; }
}

/* JARVIS vertical sidebar navigation */
div[data-testid="stSidebar"] {
    background: #020617 !important;
}
div[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    flex-direction: column !important;
    gap: 8px !important;
}
div[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #ffffff !important;
    padding: 8px 10px !important;
    border-radius: 8px !important;
}

</style>
""", unsafe_allow_html=True)



# ---------------- LOGIN ----------------

def login_page():

    st.markdown("""
        <div class="jarvis-banner">
            <h1>JARVIS AI ASSISTANT</h1>
        </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1.4, 1, 1.4])

    with center:

        st.markdown("""
            <div class="login-card-title">WELCOME BACK</div>
            <div class="login-card-subtitle">Sign in to continue</div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "LOGIN",
                use_container_width=True
            )

            if submitted:
                if username == "Tehmina" and password == "12345":
                    st.session_state.logged_in = True
                    st.session_state.page = "Dashboard"
                    st.rerun()
                else:
                    st.error("Incorrect username or password!")



# ---------------- DASHBOARD ----------------

FEATURES = [
    ("💬", "AI Chat", "Chat with your intelligent AI assistant."),
    ("🎙️", "Voice Assistant", "Talk to JARVIS using your microphone."),
    ("📷", "Camera Assistant", "Capture and analyze images."),
    ("🧮", "Calculator", "Perform mathematical calculations."),
    ("🕒", "Date & Time", "Get current date and time."),
    ("🌐", "Web Search", "Search information from the web."),
    ("📚", "Study Assistant", "Get help with your studies."),
    ("💻", "Coding Assistant", "Understand and generate code."),
    ("📝", "Notes Manager", "Save and view your notes."),
    ("✅", "Task Manager", "Manage your daily tasks."),
    ("📄", "PDF Assistant", "Upload and ask questions about PDFs."),
    ("🧠", "Conversation Memory", "View your chat history."),
    ("✉️", "Email Writer", "Write emails and messages."),
    ("❓", "Help", "Learn how to use JARVIS.")
]


def dashboard():

    st.markdown("""
        <div class="jarvis-banner">
            <h1>JARVIS AI ASSISTANT</h1>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<h3 style='text-align:center;color:#dbeafe;'>Welcome to Your AI Workspace</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#94a3b8;'>Select any feature from the left sidebar to get started.</p>",
        unsafe_allow_html=True
    )


def ai_chat():

    st.title("💬 AI Chat Assistant")
    st.caption("Chat with your intelligent JARVIS assistant.")

    if not client:
        st.error("GROQ_API_KEY .env file mein set nahi hai.")
        return

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask JARVIS anything...")

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("JARVIS is thinking..."):

                try:
                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are JARVIS, a helpful and intelligent "
                                    "AI assistant. Give clear and useful answers."
                                )
                            },
                            *st.session_state.messages
                        ]
                    )

                    answer = response.choices[0].message.content

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"AI Error: {e}")


# ---------------- VOICE ASSISTANT ----------------

def voice_assistant():

    st.title("🎙️ Voice Assistant")
    st.write("Speak with JARVIS and receive a voice response.")

    if not client:
        st.error("Please configure GROQ_API_KEY in your .env file.")
        return

    st.info("Click the microphone button and speak.")

    audio = mic_recorder(
        start_prompt="🎙️ Start Recording",
        stop_prompt="⏹️ Stop Recording",
        key="voice_recorder"
    )

    if audio:

        st.audio(audio["bytes"], format="audio/wav")

        if st.button("🚀 Send Voice to JARVIS"):

            with st.spinner("Converting your voice to text..."):

                try:
                    transcription = client.audio.transcriptions.create(
                        file=(
                            "recording.wav",
                            audio["bytes"],
                            "audio/wav"
                        ),
                        model="whisper-large-v3-turbo"
                    )

                    user_text = transcription.text

                    st.success("You said:")
                    st.write(user_text)

                    with st.spinner("JARVIS is thinking..."):

                        response = client.chat.completions.create(
                            model=MODEL,
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "You are JARVIS, a friendly voice "
                                        "assistant. Give short and clear answers."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": user_text
                                }
                            ]
                        )

                        answer = response.choices[0].message.content

                    st.subheader("🤖 JARVIS Response")
                    st.write(answer)

                    with st.spinner("Generating voice response..."):

                        speech = gTTS(text=answer, lang="en")

                        speech_file = BASE_DIR / "jarvis_response.mp3"
                        speech.save(str(speech_file))

                        st.audio(
                            str(speech_file),
                            format="audio/mp3",
                            autoplay=True
                        )

                except Exception as e:
                    st.error(f"Voice Assistant Error: {e}")


# ---------------- CAMERA ASSISTANT ----------------

def camera_assistant():

    st.title("📷 Camera Assistant")
    st.write("Capture an image and ask JARVIS to analyze it.")

    if not client:
        st.error("Please configure GROQ_API_KEY in your .env file.")
        return

    image = st.camera_input("📸 Capture an Image")

    if image:

        st.image(
            image,
            caption="Captured Image",
            use_container_width=True
        )

        question = st.text_input(
            "Ask JARVIS about this image:",
            placeholder="What is in this picture?"
        )

        if st.button("🔍 Analyze Image"):

            if not question.strip():
                question = "Describe this image in detail."

            with st.spinner("JARVIS is analyzing the image..."):

                try:

                    image_bytes = image.getvalue()

                    encoded_image = base64.b64encode(
                        image_bytes
                    ).decode("utf-8")

                    image_url = (
                        f"data:image/jpeg;base64,{encoded_image}"
                    )

                    response = client.chat.completions.create(
                        model=VISION_MODEL,
                        max_tokens=400,
                        messages=[
                            {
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
                            }
                        ]
                    )

                    answer = response.choices[0].message.content

                    st.subheader("🤖 JARVIS Image Analysis")
                    st.write(answer)

                except Exception as e:
                    st.error(
                        f"Camera Analysis Error: {e}"
                    )
                    st.caption(
                        "Check whether your Groq vision model is available."
                    )
                    # ---------------- CALCULATOR ----------------

def calculator():

    st.title("🧮 Smart Calculator")
    st.write("Perform mathematical calculations.")

    expression = st.text_input(
        "Enter mathematical expression:",
        placeholder="Example: (25 + 15) * 2"
    )

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def safe_calculate(node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid value")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            left = safe_calculate(node.left)
            right = safe_calculate(node.right)

            return allowed_operators[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            return allowed_operators[op_type](
                safe_calculate(node.operand)
            )

        raise ValueError("Invalid expression")

    if st.button("Calculate"):

        try:

            if not expression.strip():
                st.warning("Please enter an expression.")
            else:
                tree = ast.parse(expression, mode="eval")

                result = safe_calculate(tree.body)

                st.success(f"Result: {result}")

        except Exception:
            st.error("Invalid mathematical expression.")


# ---------------- DATE AND TIME ----------------

def date_time():

    st.title("🕒 Date & Time")

    now = datetime.now()

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Current Date",
            now.strftime("%d %B %Y")
        )

    with col2:
        st.metric(
            "Current Time",
            now.strftime("%I:%M:%S %p")
        )

    st.write("📅 Day:", now.strftime("%A"))
    st.write("📆 Month:", now.strftime("%B"))
    st.write("🗓️ Year:", now.year)


# ---------------- WEB SEARCH ----------------

def web_search():

    st.title("🌐 Web Search")
    st.write("Search the internet using DuckDuckGo.")

    query = st.text_input(
        "What do you want to search?",
        placeholder="Search anything..."
    )

    if st.button("Search Web"):

        if query.strip():

            try:

                with st.spinner("Searching the web..."):

                    with DDGS() as ddgs:
                        results = list(
                            ddgs.text(query, max_results=5)
                        )

                if results:

                    for index, result in enumerate(
                        results,
                        start=1
                    ):

                        st.subheader(
                            f"{index}. {result.get('title', 'No Title')}"
                        )

                        st.write(
                            result.get('body', 'No description available.')
                        )

                        if result.get("href"):
                            st.markdown(
                                f"[Open Website]({result['href']})"
                            )

                        st.divider()

                else:
                    st.warning("No results found.")

            except Exception as e:
                st.error(f"Search Error: {e}")

        else:
            st.warning("Please enter something to search.")
            # ---------------- STUDY ASSISTANT ----------------

def study_assistant():

    st.title("📚 Study Assistant")
    st.write("Your personal AI study partner.")

    if not client:
        st.error("GROQ_API_KEY is missing.")
        return

    topic = st.text_input(
        "Enter your study topic:",
        placeholder="Example: Machine Learning"
    )

    level = st.selectbox(
        "Select your learning level:",
        ["Beginner", "Intermediate", "Advanced"]
    )

    if st.button("Explain Topic"):

        if topic.strip():

            with st.spinner("Preparing your explanation..."):

                try:
                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are a friendly study teacher. "
                                    "Explain topics in simple language "
                                    "with examples."
                                )
                            },
                            {
                                "role": "user",
                                "content": (
                                    f"Explain {topic} for a {level} student. "
                                    "Include definition, important points "
                                    "and a practical example."
                                )
                            }
                        ]
                    )

                    st.markdown(
                        response.choices[0].message.content
                    )

                except Exception as e:
                    st.error(f"Study Assistant Error: {e}")

        else:
            st.warning("Please enter a topic.")


# ---------------- CODING ASSISTANT ----------------

def coding_assistant():

    st.title("💻 Coding Assistant")
    st.write("Generate, explain and debug programming code.")

    if not client:
        st.error("GROQ_API_KEY is missing.")
        return

    task = st.selectbox(
        "Choose an option:",
        [
            "Generate Code",
            "Explain Code",
            "Debug Code"
        ]
    )

    language = st.selectbox(
        "Programming Language:",
        [
            "Python",
            "Java",
            "C++",
            "JavaScript",
            "C",
            "HTML/CSS"
        ]
    )

    if task == "Generate Code":

        prompt = st.text_area(
            "Describe what code you want:"
        )

    else:

        prompt = st.text_area(
            "Paste your code here:"
        )

    if st.button("Submit Coding Task"):

        if prompt.strip():

            with st.spinner("JARVIS is working..."):

                try:

                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are an expert programming assistant. "
                                    "Provide correct code and clear explanations."
                                )
                            },
                            {
                                "role": "user",
                                "content": (
                                    f"Task: {task}\n"
                                    f"Language: {language}\n"
                                    f"Input:\n{prompt}"
                                )
                            }
                        ]
                    )

                    st.markdown(
                        response.choices[0].message.content
                    )

                except Exception as e:
                    st.error(f"Coding Error: {e}")

        else:
            st.warning("Please enter your task or code.")


# ---------------- NOTES MANAGER ----------------

def notes_manager():

    st.title("📝 Notes Manager")
    st.write("Create and manage your personal notes.")

    notes_file = BASE_DIR / "jarvis_notes.json"

    if notes_file.exists():
        try:
            saved_notes = json.loads(
                notes_file.read_text(encoding="utf-8")
            )
            st.session_state.notes = saved_notes
        except Exception:
            st.session_state.notes = []

    with st.form("notes_form"):

        title = st.text_input("Note Title")

        content = st.text_area(
            "Write Your Note",
            height=150
        )

        save_note = st.form_submit_button("💾 Save Note")

        if save_note:

            if title.strip() and content.strip():

                st.session_state.notes.append({
                    "title": title,
                    "content": content,
                    "date": datetime.now().strftime(
                        "%d-%m-%Y %I:%M %p"
                    )
                })

                notes_file.write_text(
                    json.dumps(
                        st.session_state.notes,
                        indent=4,
                        ensure_ascii=False
                    ),
                    encoding="utf-8"
                )

                st.success("Note saved successfully!")
                st.rerun()

            else:
                st.warning("Please enter title and content.")

    st.divider()
    st.subheader("📚 Your Saved Notes")

    if st.session_state.notes:

        for index, note in enumerate(
            st.session_state.notes
        ):

            with st.expander(note["title"]):

                st.write(note["content"])

                st.caption(note.get("date", ""))

                if st.button(
                    "🗑️ Delete Note",
                    key=f"delete_note_{index}"
                ):

                    st.session_state.notes.pop(index)

                    notes_file.write_text(
                        json.dumps(
                            st.session_state.notes,
                            indent=4,
                            ensure_ascii=False
                        ),
                        encoding="utf-8"
                    )

                    st.rerun()

    else:
        st.info("No notes saved yet.")


# ---------------- TASK MANAGER ----------------

def task_manager():

    st.title("✅ Task Manager")
    st.write("Organize your daily tasks.")

    tasks_file = BASE_DIR / "jarvis_tasks.json"

    if tasks_file.exists():

        try:
            saved_tasks = json.loads(
                tasks_file.read_text(encoding="utf-8")
            )
            st.session_state.tasks = saved_tasks

        except Exception:
            st.session_state.tasks = []

    with st.form("task_form"):

        task_name = st.text_input(
            "Enter your task:"
        )

        priority = st.selectbox(
            "Priority:",
            ["Low", "Medium", "High"]
        )

        add_task = st.form_submit_button("➕ Add Task")

        if add_task:

            if task_name.strip():

                st.session_state.tasks.append({
                    "task": task_name,
                    "priority": priority,
                    "completed": False
                })

                tasks_file.write_text(
                    json.dumps(
                        st.session_state.tasks,
                        indent=4
                    ),
                    encoding="utf-8"
                )

                st.success("Task added!")
                st.rerun()

            else:
                st.warning("Please enter a task.")

    st.divider()
    st.subheader("📋 Your Tasks")

    if st.session_state.tasks:

        for index, task in enumerate(
            st.session_state.tasks
        ):

            col1, col2, col3 = st.columns(
                [3, 1, 1]
            )

            with col1:

                st.write(
                    f"**{task['task']}**"
                )

                st.caption(
                    f"Priority: {task['priority']}"
                )

            with col2:

                completed = st.checkbox(
                    "Done",
                    value=task["completed"],
                    key=f"task_done_{index}"
                )

                if completed != task["completed"]:

                    st.session_state.tasks[index][
                        "completed"
                    ] = completed

                    tasks_file.write_text(
                        json.dumps(
                            st.session_state.tasks,
                            indent=4
                        ),
                        encoding="utf-8"
                    )

                    st.rerun()

            with col3:

                if st.button(
                    "🗑️",
                    key=f"delete_task_{index}"
                ):

                    st.session_state.tasks.pop(index)

                    tasks_file.write_text(
                        json.dumps(
                            st.session_state.tasks,
                            indent=4
                        ),
                        encoding="utf-8"
                    )

                    st.rerun()

    else:
        st.info("No tasks added yet.")
        # ---------------- PDF ASSISTANT ----------------

def pdf_assistant():

    st.title("📄 PDF Assistant")
    st.write("Upload a PDF and ask questions about its content.")

    if not client:
        st.error("GROQ_API_KEY is missing.")
        return

    uploaded_file = st.file_uploader(
        "Upload PDF File",
        type=["pdf"]
    )

    if uploaded_file:

        try:

            reader = PdfReader(uploaded_file)

            pdf_text = ""

            for page in reader.pages:
                pdf_text += page.extract_text() or ""

            st.success("PDF uploaded successfully!")

            st.write(
                f"Total Pages: {len(reader.pages)}"
            )

            with st.expander("Preview PDF Text"):
                st.write(pdf_text[:5000])

            question = st.text_input(
                "Ask a question about this PDF:"
            )

            if st.button("Ask JARVIS"):

                if question.strip():

                    with st.spinner("Reading PDF..."):

                        response = client.chat.completions.create(
                            model=MODEL,
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "Answer questions using the supplied "
                                        "PDF text. If the answer is not "
                                        "available, say so clearly."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": (
                                        f"PDF CONTENT:\n"
                                        f"{pdf_text[:15000]}\n\n"
                                        f"QUESTION:\n{question}"
                                    )
                                }
                            ]
                        )

                        st.subheader("🤖 JARVIS Answer")

                        st.write(
                            response.choices[0].message.content
                        )

                else:
                    st.warning("Please enter a question.")

        except Exception as e:
            st.error(f"PDF Error: {e}")


# ---------------- CONVERSATION MEMORY ----------------

def conversation_memory():

    st.title("🧠 Conversation Memory")

    st.write(
        "View your current conversation history."
    )

    if st.session_state.messages:

        for index, message in enumerate(
            st.session_state.messages,
            start=1
        ):

            role = (
                "👤 You"
                if message["role"] == "user"
                else "🤖 JARVIS"
            )

            with st.expander(
                f"{index}. {role}"
            ):

                st.write(message["content"])

        if st.button("🗑️ Clear Conversation History"):

            st.session_state.messages = []

            st.success("Conversation history cleared!")
            st.rerun()

    else:
        st.info("No conversation history available yet.")
        # ---------------- EMAIL AND MESSAGE WRITER ----------------

def email_writer():

    st.title("✉️ Email & Message Writer")

    if not client:
        st.error("GROQ_API_KEY is missing.")
        return

    recipient = st.text_input("Recipient / Receiver")
    purpose = st.text_input("Email Subject / Purpose")

    tone = st.selectbox(
        "Select Writing Tone:",
        ["Professional", "Friendly", "Formal", "Casual"]
    )

    details = st.text_area(
        "What do you want to write?",
        height=150
    )

    if st.button("Generate Email"):

        if details.strip():

            with st.spinner("Writing your email..."):

                try:

                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a professional email writer."
                            },
                            {
                                "role": "user",
                                "content": (
                                    f"Write an email.\n"
                                    f"Recipient: {recipient}\n"
                                    f"Purpose: {purpose}\n"
                                    f"Tone: {tone}\n"
                                    f"Details: {details}"
                                )
                            }
                        ]
                    )

                    result = response.choices[0].message.content

                    st.subheader("Generated Email")
                    st.write(result)

                    st.download_button(
                        "📥 Download Email",
                        data=result,
                        file_name="jarvis_email.txt",
                        mime="text/plain"
                    )

                except Exception as e:
                    st.error(f"Email Writer Error: {e}")

        else:
            st.warning("Please enter email details.")


# ---------------- HELP ----------------

def help_page():

    st.title("❓ JARVIS Help Center")

    st.write(
        "Welcome to JARVIS AI Assistant! "
        "Here is a guide to using its features."
    )

    help_items = {
        "💬 AI Chat": "Ask questions and chat with JARVIS.",
        "🎙️ Voice Assistant": "Speak using your microphone and hear responses.",
        "📷 Camera Assistant": "Capture an image and ask JARVIS to analyze it.",
        "🧮 Calculator": "Perform mathematical calculations.",
        "🕒 Date & Time": "View the current date and time.",
        "🌐 Web Search": "Search the internet.",
        "📚 Study Assistant": "Learn topics with simple explanations.",
        "💻 Coding Assistant": "Generate, explain and debug code.",
        "📝 Notes Manager": "Create and save personal notes.",
        "✅ Task Manager": "Add, complete and delete tasks.",
        "📄 PDF Assistant": "Upload PDFs and ask questions.",
        "🧠 Conversation Memory": "View your current chat history.",
        "✉️ Email Writer": "Generate professional emails and messages."
    }

    for feature, description in help_items.items():

        with st.expander(feature):
            st.write(description)

    st.divider()


# ---------------- SIDEBAR NAVIGATION ----------------

def sidebar():

    with st.sidebar:

        st.markdown(
            """
            <h1 style='text-align:center;color:#123b75;'>
            🤖 J.A.R.V.I.S
            </h1>
            <p style='text-align:center;color:#a5f3fc;'>
            PERSONAL AI ASSISTANT
            </p>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        pages = [
            "Dashboard",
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
            "Email Writer",
            "Help"
        ]

        if st.session_state.page not in pages:
            st.session_state.page = "Dashboard"

        selected_page = st.radio(
            "Navigation",
            pages,
            index=pages.index(st.session_state.page)
        )

        if selected_page != st.session_state.page:
            st.session_state.page = selected_page
            st.rerun()

        st.divider()

        st.caption("Developed by Tehmina Anwar")

        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.page = "Dashboard"
            st.session_state.messages = []
            st.rerun()


# ---------------- MAIN APPLICATION ----------------

def main():

    if not st.session_state.logged_in:
        login_page()
        return

    sidebar()

    current_page = st.session_state.page

    if current_page == "Dashboard":
        dashboard()

    elif current_page == "AI Chat":
        ai_chat()

    elif current_page == "Voice Assistant":
        voice_assistant()

    elif current_page == "Camera Assistant":
        camera_assistant()

    elif current_page == "Calculator":
        calculator()

    elif current_page == "Date & Time":
        date_time()

    elif current_page == "Web Search":
        web_search()

    elif current_page == "Study Assistant":
        study_assistant()

    elif current_page == "Coding Assistant":
        coding_assistant()

    elif current_page == "Notes Manager":
        notes_manager()

    elif current_page == "Task Manager":
        task_manager()

    elif current_page == "PDF Assistant":
        pdf_assistant()

    elif current_page == "Conversation Memory":
        conversation_memory()

    elif current_page == "Email Writer":
        email_writer()

    elif current_page == "Help":
        help_page()


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    main()
