# 🤖 Smart-Navigate AI: Autonomous Local Browser Agent

An autonomous, privacy-first web navigation agent powered by local LLMs. You give it a goal in plain English, and it autonomously drives a headless browser to accomplish it—complete with a live-updating UI, visual element highlighting, and short-term action memory.

## 🚀 Features
* **100% Local & Private:** Powered by Llama 3.2 via Ollama (Zero API costs, zero data leakage).
* **Live Visual Dashboard:** Built with Streamlit to stream the AI's "thought process" and live browser screenshots in real-time.
* **Autonomous Execution:** Uses Playwright to inject Javascript, parse the DOM, highlight elements, and physically interact with web pages.
* **Self-Correcting Memory:** The agent remembers its past actions to avoid infinite loops and adjust its strategy on the fly.

## 🛠️ Tech Stack
* **Python 3** (Managed via `uv` for lightning-fast dependency resolution)
* **Playwright** (Asynchronous browser automation)
* **Streamlit** (Frontend UI)
* **Ollama / Llama 3.2** (Local LLM inference)