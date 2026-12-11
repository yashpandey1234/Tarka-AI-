# ⚛️ Tarka AI – The Think Hub 



**Think Smarter. Discover Deeper.**

Tarka AI is a multi-utility AI chatbot built with **LangGraph + LangChain + Streamlit**. It remembers every conversation, can chat with your **PDFs (RAG)**, search the web, check stock prices, do calculations, and connect to external tools through **MCP**.

This repo is the final result of my LangGraph learning journey – every stage of the chatbot (basic → streaming → multi-thread → database → tools → MCP → RAG) is kept as a separate file so you can see how it grew.


## 🌐 Live Demo

🚀 **Try Tarka AI Live:** [https://yashtarkabot.streamlit.app/](https://yashtarkabot.streamlit.app/)

Experience Tarka AI directly in your browser without installing anything locally. Explore its AI-powered conversational capabilities, persistent chat history, PDF-based question answering (RAG), web search, stock price lookup, calculations, and MCP tool integration.

**Think Smarter. Discover Deeper.**


---

## ✨ Features

- 💬 **ChatGPT-style UI** – greeting screen, user message bubbles, streaming replies
- 🧠 **Persistent memory** – all chats saved in SQLite (`SqliteSaver` checkpointer)
- 🗂️ **Chat sidebar** – search chats, rename, delete, auto-generated titles (LLM-written, 3–6 words)
- 📄 **RAG on PDFs** – upload a PDF in the chat box → chunked → embedded → FAISS retriever (one per chat thread)
- 🔧 **Tool calling** – DuckDuckGo web search, Alpha Vantage stock price, calculator, `rag_tool`
- 🔌 **MCP support** – connects to a remote MCP server (expense tracker) via `langchain-mcp-adapters`
- ⚡ **Free-tier stack** – Groq (LLM) + HuggingFace (embeddings), no paid API needed

---
## 📸 Output Screenshots

### Tarka AI – Chat UI with sidebar history

[![Tarka AI chat](tarka-chat1.png)](tarka-chat1.png)

### Chat history, rename / delete menu and long answers

[![Tarka AI history](tarka-chat2.png)](tarka-chat2.png)


---

## 🏗️ Architecture

```
User ──► Streamlit UI (streamlit_rag_frontend.py)
              │
              ▼
        LangGraph (langraph_rag_backend.py)
   START ─► chat_node ──(tool call?)──► ToolNode ─┐
              ▲                                   │
              └───────────────────────────────────┘
              │
              ▼
            END

Tools : DuckDuckGo search · get_stock_price · calculator · rag_tool
RAG   : PDF → PyPDFLoader → RecursiveCharacterTextSplitter (1000/200)
        → HuggingFace all-MiniLM-L6-v2 → FAISS (top-4 similarity)
Memory: SQLite (chatbot.db) → checkpoints + chat_titles table
LLM   : Groq (openai/gpt-oss-120b)
```

---

## 📁 Project Structure & What I Learned

| Stage | Backend | Frontend | What I learned |
|---|---|---|---|
| 1. Basic chatbot | `langgraph_backend.py` | `streamlit_frontend.py` | StateGraph, `add_messages`, `InMemorySaver`, `invoke()` |
| 2. Streaming | `langgraph_backend.py` | `streamlit_frontend_streaming.py` | `stream_mode="messages"`, `st.write_stream` |
| 3. Multi-threading | `langgraph_tool_backend.py` | `streamlit_frontend_threading.py` | Thread IDs, New Chat, switching conversations |
| 4. Database memory | `langgraph_database_backend.py` | `streamlit_frontend_database.py` | `SqliteSaver`, persistent chats, `retrieve_all_threads()` |
| 5. Tools | `langgraph_tool_backend.py` | `streamlit_frontend_tool.py` | `bind_tools`, `ToolNode`, `tools_condition`, tool status UI |
| 6. MCP | `langgraph_mcp_backend.py` | `streamlit_frontend_mcp.py` | `MultiServerMCPClient`, streamable-HTTP MCP tools, async streaming |
| 7. RAG + final app ⭐ | `langraph_rag_backend.py` | `streamlit_rag_frontend.py` | PDF ingestion, FAISS, per-thread retrievers, `RunnableConfig`, chat titles |

Other files:

| File | Purpose |
|---|---|
| `mcp_test.py` | Quick script to list the tools exposed by the MCP server |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for API keys (copy to `.env`) |
| `screenshots/` | Images used in this README |



## 💡 How to use

1. Click **New chat** and start typing – or
2. Click the 📎 icon in the chat box, attach a **PDF**, and ask questions about it
3. Ask for live info – *"current stock price of Apple"*, *"latest news on …"*
4. Use the **⋯** menu next to a chat to rename or delete it

---

## 🛠️ Technologies Used

- Python
- LangGraph
- LangChain
- Streamlit
- Groq (Llama / GPT-OSS models)
- HuggingFace Embeddings (`sentence-transformers`)
- FAISS
- SQLite
- MCP (Model Context Protocol)
- DuckDuckGo Search, Alpha Vantage API

## 🎯 Key Skills Gained

- Stateful agent design with LangGraph
- Conversation persistence & multi-thread chat management
- Streaming LLM responses in Streamlit
- Tool calling and conditional routing
- Retrieval-Augmented Generation (RAG) with FAISS
- MCP client integration
- Secure API-key handling with `.env`

---

## 🔐 Security note

Never commit your `.env` file. API keys are loaded with `python-dotenv` and the real `.env` is listed in `.gitignore`. Use `.env.example` as the template.

---

## 👤 Author

**Yash Pandey** – B.Tech CSE (AI & ML)
GitHub: [@yashpandey1234](https://github.com/yashpandey1234)

⭐ If you like this project, give it a star!
