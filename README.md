# 🤖 JARVIS AI ASSISTANT

<p align="center">
  <img src="./JARVIS%20AI%20Assistant.png" width="100%" alt="JARVIS AI Assistant Banner">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Streamlit-Framework-red?style=for-the-badge&logo=streamlit&logoColor=white">
  <img src="https://img.shields.io/badge/Groq-AI%20API-orange?style=for-the-badge">
  <img src="https://img.shields.io/badge/LLM-AI%20Powered-purple?style=for-the-badge">
  <img src="https://img.shields.io/badge/DuckDuckGo-Web%20Search-yellow?style=for-the-badge">
  <img src="https://img.shields.io/badge/Generative%20AI-Assistant-green?style=for-the-badge">
</p>

<p align="center">
  **An Intelligent AI-Powered Personal Assistant Built with Python, Streamlit and Groq API.**
</p>

<p align="center">
  Your intelligent companion for conversations, voice interaction, visual understanding, web search and everyday productivity.
</p>

---

## 🌐 Live Demo

<p align="center">
  🚀 <a href="https://jarvisaiassistant-cjwgnfobuhezcfsagvdsbi.streamlit.app/">
    <b>Launch JARVIS AI Assistant</b>
  </a>
</p>

Experience JARVIS online and explore its AI-powered features through an interactive Streamlit application.

---

# 🤖 About JARVIS AI Assistant

**JARVIS AI Assistant** is an intelligent AI-powered personal assistant designed to make everyday tasks easier through Generative AI and automation.

The application integrates **Large Language Models (LLMs), voice interaction, computer vision, web search and productivity tools** into one interactive platform.

Powered by the **Groq API**, JARVIS can answer questions, assist with programming, support learning, understand camera images, process PDF documents and help users manage their daily activities.

Built with Python and Streamlit, the application provides a user-friendly interface where multiple AI-powered capabilities are accessible in one place.

---

## ✨ Key Features

### 💬 1. AI Chat Assistant

- Interactive AI-powered conversations.
- Intelligent responses using Groq API.
- Natural language interaction.
- Conversation memory.
- Context-aware assistance.

### 🎙️ 2. Voice Assistant

- Microphone-based voice input.
- Speech recognition.
- AI-powered responses.
- Text-to-speech functionality.
- Hands-free interaction.

### 📷 3. Camera Assistant

- Camera-based image input.
- Image understanding using a vision model.
- Visual question answering.
- AI-powered image analysis.
- Natural language interaction with visual content.

### 🔍 4. Web Search

- Search information from the internet.
- DuckDuckGo integration.
- Retrieve relevant online information.
- Display search results.

### 🧮 5. Smart Calculator

- Perform mathematical calculations.
- Evaluate supported expressions.
- Quick calculation assistance.

### 📅 6. Date & Time

- Display current date.
- Display current time.
- Quick date and time information.

### 📚 7. Study Assistant

- Educational question answering.
- Explain difficult concepts.
- Learning and study support.
- Help with academic topics.

### 💻 8. Coding Assistant

- Programming assistance.
- Code explanations.
- Debugging support.
- Python and programming guidance.

### 📝 9. Notes Manager

- Create notes.
- Save useful information.
- Manage personal notes.

### ✅ 10. Task Manager

- Add and manage tasks.
- Organize daily activities.
- Track task completion.

### 📄 11. PDF Assistant

- Upload PDF documents.
- Extract PDF text.
- Ask questions about document content.
- AI-assisted document explanations.

### 🧠 12. Conversation Memory

- Maintain conversation-related context.
- Support continuous interactions.
- Provide a more personalized chat experience.

### 📧 13. Email Writer

- Generate professional email drafts.
- Improve email wording.
- Assist with everyday email writing.

### ❓ 14. Help & Guidance

- Explore available assistant features.
- Understand how to use JARVIS.
- Access feature-related guidance.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| 🐍 Python | Core application development |
| 🎈 Streamlit | Interactive web application |
| 🤖 Groq API | AI-powered responses |
| 🧠 Large Language Models | Natural language understanding and generation |
| 👁️ Vision Model | Camera image understanding |
| 🎙️ Speech Recognition | Voice input |
| 🔊 gTTS | Text-to-speech |
| 🔍 DuckDuckGo | Web search |
| 📄 PyPDF | PDF text extraction |
| 🔢 Python Libraries | Calculations and utilities |
| 🐙 GitHub | Version control |
| ☁️ Streamlit Cloud | Application deployment |

---

## 🔄 How JARVIS Works

```text
                    👤 USER
                       |
                       ↓
              🤖 JARVIS AI ASSISTANT
                       |
           ┌───────────┼───────────┐
           |           |           |
         💬 Chat     🎙️ Voice    📷 Camera
           |           |           |
           └───────────┼───────────┘
                       ↓
                 AI PROCESSING
                       |
                   GROQ API
                       |
           ┌───────────┼───────────┐
           |           |           |
         🤖 LLM     👁️ Vision   🔍 Search
           |           |           |
           └───────────┼───────────┘
                       ↓
              INTELLIGENT OUTPUT
                       |
           ┌───────────┼───────────┐
           |           |           |
         🔊 Voice     💬 Text    📊 Results
           |           |           |
           └───────────┼───────────┘
                       ↓
                    👤 USER
```

---

## 📂 Project Structure

```text
jarvis_AI_Assistant/
│
├── app.py
├── index.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── memory.json
├── tasks.json
│
├── AI_Basics.pdf
├── JARVIS AI Assistant.png
│
└── .env
```

**Note:** The `.env` file is used locally for API credentials and must not be uploaded to GitHub. Actual project files may vary depending on the latest repository version.

---

## 🚀 Getting Started

Follow these steps to run JARVIS AI Assistant locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Tehmina124/jarvis_AI_Assistant.git
```

### 2. Open the Project Folder

```bash
cd jarvis_AI_Assistant
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Groq API Key

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace `your_groq_api_key` with your own Groq API key.

**Important:** Never share your API key or upload your `.env` file to GitHub.

### 7. Run the Application

```bash
python -m streamlit run app.py
```

### 8. Open in Browser

```text
http://localhost:8501
```

---

## 🔐 Security

JARVIS uses environment variables to protect private API credentials.

- API keys are stored in `.env`.
- `.env` is excluded through `.gitignore`.
- Private credentials should never be committed to GitHub.
- Users should configure their own API key before running the application.
- Streamlit Cloud secrets can be used for deployment credentials.

---

## 🎯 Project Objectives

The main objectives of this project are:

- Build an intelligent personal AI assistant.
- Integrate Generative AI into a practical application.
- Work with Large Language Models.
- Implement voice-based interaction.
- Explore vision-based AI capabilities.
- Integrate web search functionality.
- Build useful productivity tools.
- Develop an interactive Streamlit dashboard.
- Improve Python application development skills.
- Explore real-world AI integration.

---

## 💡 What I Learned

Through this project, I gained practical experience in:

- Python development.
- Generative AI integration.
- Groq API integration.
- Large Language Models (LLMs).
- Prompt engineering.
- Voice-based AI interaction.
- Speech recognition.
- Text-to-speech.
- Computer vision integration.
- Image understanding.
- PDF processing.
- Web search integration.
- Streamlit application development.
- Environment variable management.
- Git and GitHub.
- Cloud application deployment.

---

## 🔮 Future Improvements

Potential future enhancements include:

- 🌍 Multilingual voice conversations.
- 🧠 Advanced long-term memory.
- 🤖 AI agents and tool calling.
- 📱 Mobile-friendly interface.
- 🎙️ Real-time voice conversations.
- 👁️ Advanced visual understanding.
- 📚 RAG-based document intelligence.
- 🔐 User authentication.
- ☁️ Improved cloud deployment.
- 📊 Personalized user dashboard.
- 🧠 Advanced context management.
- 🔊 More natural voice interaction.

---

## ⚠️ Responsible AI

JARVIS is designed as a general-purpose AI assistant for learning, productivity and experimentation.

AI-generated responses may sometimes contain inaccurate information. Users should verify important information before relying on it.

The application is intended for:

- 🎓 Educational purposes.
- 💻 Programming assistance.
- 🤖 Generative AI experimentation.
- 📄 Document assistance.
- 🔬 AI application development.
- 📚 Learning and productivity.

JARVIS should not replace professional judgment in medical, legal, financial or other high-stakes decisions.

---

## 👩‍💻 About Me

### Tehmina Anwar

<p align="center">
  **Generative AI | BS Artificial Intelligence Student**
</p>

I am a Bachelor of Science in Artificial Intelligence student passionate about building practical AI applications and exploring Generative AI technologies.

I am currently gaining practical experience through a Generative AI internship and continuously improving my skills in AI application development.

My interests include:

- 🤖 Generative AI
- 🧠 Large Language Models (LLMs)
- 📚 Retrieval-Augmented Generation (RAG)
- ✍️ Prompt Engineering
- 🐍 Python
- 🗣️ Natural Language Processing
- 👁️ Computer Vision
- 🤖 AI Agents
- 💻 AI Application Development

I enjoy transforming AI concepts into practical applications that solve real-world problems.

---

## 🔗 Connect With Me

### 💻 GitHub

[Tehmina124](https://github.com/Tehmina124)

### 🔗 LinkedIn

[Connect on LinkedIn](https://www.linkedin.com/in/tehmina-anwar-77b8a8414/)

### 🌐 Portfolio

[Visit My Portfolio](https://tehmina-portfolio-five.vercel.app/)

---

## 🌐 Try JARVIS Online

<p align="center">
  🚀 <a href="https://jarvisaiassistant-cjwgnfobuhezcfsagvdsbi.streamlit.app/">
    <b>LAUNCH JARVIS AI ASSISTANT</b>
  </a>
</p>

Experience an intelligent assistant that brings AI chat, voice interaction, camera understanding and productivity tools together in one application.

---

## ⭐ Support

If you find this project useful or interesting, please consider giving this repository a ⭐ **Star** on GitHub.

Your support and feedback are always appreciated!

---

<p align="center">
  **Built with ❤️ using Python, Generative AI and Streamlit**
</p>

<p align="center">
  © 2026 Tehmina Anwar | JARVIS AI Assistant
</p>
