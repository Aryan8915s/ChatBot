# RocketBOT — AI Chatbot

A conversational AI chatbot built with **Streamlit**, **LangChain**, and **OpenRouter**. RocketBOT sends your questions to an OpenRouter-hosted chat model, keeps track of the conversation history during the session, and replies in a clean Streamlit interface.

> **Live demo:** https://chatbot-rocketbot.streamlit.app/

---

## Features

- Chat UI built with Streamlit (`st.text_input`, spinner, error handling)
- LCEL chain: `ChatPromptTemplate | ChatOpenAI | StrOutputParser`
- Model access through **OpenRouter** (OpenAI-compatible API, no local GPU needed)
- Uses a free chat model: `nvidia/nemotron-3.5-lightning:free`
- Conversation memory kept in `st.session_state`
- Friendly error message if the API call fails (network error, rate limit, invalid model, etc.)
- Optional **LangSmith** tracing for debugging and observability

## Tech Stack

| Layer | Tool |
|---|---|
| UI | [Streamlit](https://streamlit.io/) |
| Orchestration | [LangChain](https://www.langchain.com/) (`langchain-core`, `langchain-openai`) |
| Model provider | [OpenRouter](https://openrouter.ai/) |
| Chat model | `nvidia/nemotron-3.5-lightning:free` |
| Config / secrets | `python-dotenv` |
| Tracing (optional) | LangSmith |

## Project Structure

```
ChatBot/
├── RocketBot.py          # Main Streamlit application
├── requirements.txt      # Python dependencies
├── .env                  # Local secrets (not committed)
├── .gitignore            # Ignores .env, .venv, caches, local DB files
├── .devcontainer/        # Dev container configuration (auto-generated)
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+ (3.11+ recommended)
- An OpenRouter API key — create one at [openrouter.ai/keys](https://openrouter.ai/keys)

### 1. Clone the repository

```bash
git clone https://github.com/Aryan8915s/ChatBot.git
cd ChatBot
```

### 2. Create and activate a virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
# Required
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# Optional — LangSmith tracing
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_PROJECT=RocketBot
```

> `.env` is listed in `.gitignore` — never commit your API keys.

### 5. Run the app

```bash
streamlit run RocketBot.py
```

Streamlit will start a local server, usually at **http://localhost:8501**.

## How It Works

1. `ChatPromptTemplate` receives a system instruction plus the conversation history and the user's question.
2. `ChatOpenAI` is pointed at OpenRouter's OpenAI-compatible endpoint:

   ```python
   llm = ChatOpenAI(
       model="nvidia/nemotron-3.5-lightning:free",
       api_key=os.getenv("OPENROUTER_API_KEY"),
       base_url="https://openrouter.ai/api/v1",
   )
   ```

3. `prompt | llm | StrOutputParser()` forms the LangChain chain.
4. The user's message and the assistant's reply are appended to `st.session_state.history`, which is sent along with the next question.
5. Any exception from the API call is caught and shown with `st.error(...)`.

## Changing the Model

Edit the `model` value in `RocketBot.py`:

```python
llm = ChatOpenAI(
    model="nvidia/nemotron-3.5-lightning:free",
    ...
)
```

You can use any **chat** model available on [OpenRouter](https://openrouter.ai/models). Free models are convenient for testing, but they can be rate-limited (HTTP 429) — see the error handling block in `RocketBot.py`. Make sure the model you pick supports the chat/completions endpoint (some specialized models, like NVIDIA's `nemotron-3.5-decision-8b:free`, do not).

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **Create app** → **Deploy a public app from GitHub**.
3. Select repository `Aryan8915s/ChatBot`, branch `main`, and main file `RocketBot.py`.
4. Under **Advanced settings → Secrets**, add:

   ```toml
   OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
   LANGCHAIN_API_KEY = "your-langsmith-key"
   LANGCHAIN_PROJECT = "RocketBot"
   ```

5. Deploy and share the generated `*.streamlit.app` URL.

> Do not upload or commit `.env`. Streamlit Cloud injects secrets as environment variables, which `load_dotenv()` / `os.getenv()` can read.

## Troubleshooting

| Problem | Fix |
|---|---|
| `LLM request failed: ... 400` | The selected model is not a chat model or does not exist on OpenRouter. Pick a chat model ID from the OpenRouter catalog. |
| `429 Rate limit` | Free models share an upstream pool. Wait and retry, or switch to another free/paid model. |
| `OPENROUTER_API_KEY` missing | Add the key to `.env` locally or to Streamlit Cloud secrets when deployed. |
| `TypeError` on startup | `LANGCHAIN_API_KEY` is missing while tracing is enabled — add it to `.env`/secrets or guard the LangSmith lines in `RocketBot.py`. |
| App starts but no reply appears | Check the terminal/Streamlit logs for the full exception message. |

## Roadmap / Possible Improvements

- Show full chat history with `st.chat_message` instead of only the latest reply
- Trigger replies with `st.chat_input` / a Send button (avoid re-running on every Streamlit rerun)
- Stream responses with `llm.stream(...)`
- Persist conversations in SQLite via `SQLChatMessageHistory`
- Sidebar with model selector, temperature control, and "Clear chat"

## Author

**Aryan Kumar Barnwal**

- GitHub: [@Aryan8915s](https://github.com/Aryan8915s)
- Portfolio: https://portfolio-mr-arb.vercel.app
