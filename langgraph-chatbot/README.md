# LangGraph Gemini Chatbot

A simple, beginner-friendly AI chatbot built with **Python**, **LangGraph**, **Google Gemini Flash**, and **Streamlit**.

## Features

- Conversational chat powered by Google Gemini Flash (`gemini-3.8-flash`)
- Short-term conversation memory using LangGraph `InMemorySaver` and `thread_id`
- Clean Streamlit web interface with user/AI chat bubbles and loading spinner
- **Clear Chat** button that resets the UI and starts a fresh memory thread
- Graceful error handling for missing API keys and API errors

## Workflow

```text
START -> chatbot node (Gemini) -> END
```

## Project Structure

```text
langgraph-chatbot/
├── app.py             # Streamlit web UI
├── chatbot.py         # LangGraph workflow and Gemini integration
├── .env               # Your local environment variables (gitignored)
├── .env.example       # Template for environment variables
├── requirements.txt   # Python dependencies
├── .gitignore         # Ignores .env, venv, and cache files
└── README.md          # Setup and usage instructions
```

## Prerequisites

- Python 3.11 or higher
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

## Setup & Execution

Open a terminal inside the `langgraph-chatbot` folder and run the following commands:

### 1. Create a virtual environment

```bash
python3 -m venv .venv
```

### 2. Activate the virtual environment

On **Linux / macOS**:

```bash
source .venv/bin/activate
```

On **Windows (Command Prompt)**:

```cmd
.venv\Scripts\activate
```

On **Windows (PowerShell)**:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Open the `.env` file (or copy `.env.example` to `.env`) and add your key:

```env
GOOGLE_API_KEY=your_actual_gemini_api_key
```

> Never commit your `.env` file to Git. It is already listed in `.gitignore`.

### 5. Start the Streamlit application

```bash
streamlit run app.py
```

Your browser will open automatically (usually at `http://localhost:8501`).

## How LangGraph Concepts Are Used (`chatbot.py`)

- **`StateGraph`**: Defines the structure (nodes and edges) of the chatbot workflow.
- **`MessagesState`**: A built-in state schema holding a `messages` list that automatically appends new messages.
- **`chatbot_node`**: Receives the conversation history, invokes Gemini, and returns the AI response.
- **`START` / `END`**: Special markers defining where the workflow begins and finishes.
- **`InMemorySaver`**: Saves conversation history in RAM, separated by `thread_id`.
- **`compile(checkpointer=memory)`**: Compiles the graph with memory enabled so every turn remembers previous messages.

> Note: Because `InMemorySaver` stores memory in RAM, conversation history clears when you stop or restart the app. Clicking **Clear Chat** creates a new `thread_id` so the bot starts fresh immediately.
