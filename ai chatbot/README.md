# 🤖 AI Chatbot

A simple ChatGPT-style chatbot with a Python (FastAPI) backend and a
vanilla HTML/CSS/JS frontend. Dark mode, streaming responses, markdown +
code highlighting, local chat history, and an OpenAI-compatible API
layer (so you can switch providers just by editing `.env`).

## Features
- Modern dark-mode ChatGPT-style UI
- Streaming AI responses (token-by-token)
- Typing/loading indicator
- Chat history saved in browser localStorage
- Clear chat button
- Enter to send, Shift+Enter for new line
- Copy button on AI responses
- Markdown rendering + code syntax highlighting
- Auto-scroll
- Basic error handling
- Responsive (desktop + mobile)

## Folder Structure
```
ai-chatbot/
├── backend/
│   ├── main.py
│   ├── config.py
│   └── models.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── requirements.txt
├── .env.example
└── README.md
```

## Step-by-Step Installation

### 1. Clone / copy the project
Place the `ai-chatbot` folder anywhere on your machine.

### 2. Create a virtual environment (recommended)
```bash
cd ai-chatbot
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
```
Open `.env` and add your API key:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
```
(To use a different provider, just change `OPENAI_BASE_URL` and
`OPENAI_MODEL` too — e.g. for Ollama running locally:
`OPENAI_BASE_URL=http://localhost:11434/v1`, no key needed.)

### 5. Run the backend
```bash
cd backend
python main.py
```
Server starts at **http://localhost:8000**

### 6. Open the app
Go to `http://localhost:8000` in your browser — the frontend is served
automatically by the backend. Start chatting!

## Notes
- Chat history is stored in your browser's `localStorage`, not on the
  server — clearing browser data will clear chat history.
- To deploy, run the backend behind a process manager (e.g. `gunicorn`
  + `uvicorn` workers) and set real environment variables instead of a
  `.env` file.
