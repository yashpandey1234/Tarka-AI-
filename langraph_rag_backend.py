# from __future__ import annotations

# import os
# import sqlite3
# import tempfile
# from typing import Annotated, Any, Dict, Optional, TypedDict

# from dotenv import load_dotenv
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_community.tools import DuckDuckGoSearchRun
# from langchain_community.vectorstores import FAISS
# from langchain_core.messages import BaseMessage, SystemMessage
# from langchain_core.tools import tool
# from langchain_groq import ChatGroq
# from langchain_huggingface import HuggingFaceEmbeddings
# from langgraph.checkpoint.sqlite import SqliteSaver
# from langgraph.graph import START, StateGraph
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition
# import requests

# load_dotenv()

# # -------------------
# # 1. LLM + embeddings
# # -------------------
# llm = ChatGroq(model="openai/gpt-oss-120b")
# embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# # -------------------
# # 2. PDF retriever store (per thread)
# # -------------------
# _THREAD_RETRIEVERS: Dict[str, Any] = {}
# _THREAD_METADATA: Dict[str, dict] = {}


# def _get_retriever(thread_id: Optional[str]):
#     """Fetch the retriever for a thread if available."""
#     if thread_id and thread_id in _THREAD_RETRIEVERS:
#         return _THREAD_RETRIEVERS[thread_id]
#     return None


# def ingest_pdf(file_bytes: bytes, thread_id: str, filename: Optional[str] = None) -> dict:
#     """
#     Build a FAISS retriever for the uploaded PDF and store it for the thread.

#     Returns a summary dict that can be surfaced in the UI.
#     """
#     if not file_bytes:
#         raise ValueError("No bytes received for ingestion.")

#     with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
#         temp_file.write(file_bytes)
#         temp_path = temp_file.name

#     try:
#         loader = PyPDFLoader(temp_path)
#         docs = loader.load()

#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=1000, chunk_overlap=200, separators=["\n\n", "\n", " ", ""]
#         )
#         chunks = splitter.split_documents(docs)

#         vector_store = FAISS.from_documents(chunks, embeddings)
#         retriever = vector_store.as_retriever(
#             search_type="similarity", search_kwargs={"k": 4}
#         )

#         _THREAD_RETRIEVERS[str(thread_id)] = retriever
#         _THREAD_METADATA[str(thread_id)] = {
#             "filename": filename or os.path.basename(temp_path),
#             "documents": len(docs),
#             "chunks": len(chunks),
#         }

#         return {
#             "filename": filename or os.path.basename(temp_path),
#             "documents": len(docs),
#             "chunks": len(chunks),
#         }
#     finally:
#         # The FAISS store keeps copies of the text, so the temp file is safe to remove.
#         try:
#             os.remove(temp_path)
#         except OSError:
#             pass


# # -------------------
# # 3. Tools
# # -------------------
# search_tool = DuckDuckGoSearchRun(region="us-en")


# @tool
# def calculator(first_num: float, second_num: float, operation: str) -> dict:
#     """
#     Perform a basic arithmetic operation on two numbers.
#     Supported operations: add, sub, mul, div
#     """
#     try:
#         if operation == "add":
#             result = first_num + second_num
#         elif operation == "sub":
#             result = first_num - second_num
#         elif operation == "mul":
#             result = first_num * second_num
#         elif operation == "div":
#             if second_num == 0:
#                 return {"error": "Division by zero is not allowed"}
#             result = first_num / second_num
#         else:
#             return {"error": f"Unsupported operation '{operation}'"}

#         return {
#             "first_num": first_num,
#             "second_num": second_num,
#             "operation": operation,
#             "result": result,
#         }
#     except Exception as e:
#         return {"error": str(e)}


# @tool
# def get_stock_price(symbol: str) -> dict:
#     """
#     Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
#     using Alpha Vantage with API key in the URL.
#     """
#     url = (
#         "https://www.alphavantage.co/query"
#         f"?function=GLOBAL_QUOTE&symbol={symbol}&apikey=DZPGJ2O8YS6CKBSO"
#     )
#     r = requests.get(url)
#     return r.json()


# @tool
# def rag_tool(query: str, thread_id: Optional[str] = None) -> dict:
#     """
#     Retrieve relevant information from the uploaded PDF for this chat thread.
#     Always include the thread_id when calling this tool.
#     """
#     retriever = _get_retriever(thread_id)
#     if retriever is None:
#         return {
#             "error": "No document indexed for this chat. Upload a PDF first.",
#             "query": query,
#         }

#     result = retriever.invoke(query)
#     context = [doc.page_content for doc in result]
#     metadata = [doc.metadata for doc in result]

#     return {
#         "query": query,
#         "context": context,
#         "metadata": metadata,
#         "source_file": _THREAD_METADATA.get(str(thread_id), {}).get("filename"),
#     }


# tools = [search_tool, get_stock_price, calculator, rag_tool]
# llm_with_tools = llm.bind_tools(tools)

# # -------------------
# # 4. State
# # -------------------
# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]


# # -------------------
# # 5. Nodes
# # -------------------
# def chat_node(state: ChatState, config=None):
#     """LLM node that may answer or request a tool call."""
#     thread_id = None
#     if config and isinstance(config, dict):
#         thread_id = config.get("configurable", {}).get("thread_id")

#     system_message = SystemMessage(
#         content=(
#             "You are a helpful assistant. For questions about the uploaded PDF, call "
#             "the `rag_tool` and include the thread_id "
#             f"`{thread_id}`. You can also use the web search, stock price, and "
#             "calculator tools when helpful. If no document is available, ask the user "
#             "to upload a PDF."
#         )
#     )

#     messages = [system_message, *state["messages"]]
#     response = llm_with_tools.invoke(messages, config=config)
#     return {"messages": [response]}


# tool_node = ToolNode(tools)

# # -------------------
# # 6. Checkpointer
# # -------------------
# conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
# checkpointer = SqliteSaver(conn=conn)

# # -------------------
# # 7. Graph
# # -------------------
# graph = StateGraph(ChatState)
# graph.add_node("chat_node", chat_node)
# graph.add_node("tools", tool_node)

# graph.add_edge(START, "chat_node")
# graph.add_conditional_edges("chat_node", tools_condition)
# graph.add_edge("tools", "chat_node")

# chatbot = graph.compile(checkpointer=checkpointer)

# # -------------------
# # 8. Helpers
# # -------------------
# def retrieve_all_threads():
#     all_threads = set()
#     for checkpoint in checkpointer.list(None):
#         all_threads.add(checkpoint.config["configurable"]["thread_id"])
#     return list(all_threads)


# def thread_has_document(thread_id: str) -> bool:
#     return str(thread_id) in _THREAD_RETRIEVERS


# def thread_document_metadata(thread_id: str) -> dict:
#     return _THREAD_METADATA.get(str(thread_id), {})














# from __future__ import annotations

# import os
# import sqlite3
# import tempfile
# import time
# from datetime import datetime
# from typing import Annotated, Any, Dict, Optional, TypedDict

# import requests
# from dotenv import load_dotenv
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_community.tools import DuckDuckGoSearchRun
# from langchain_community.vectorstores import FAISS
# from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
# from langchain_core.runnables import RunnableConfig
# from langchain_core.tools import tool
# from langchain_groq import ChatGroq
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langgraph.checkpoint.sqlite import SqliteSaver
# from langgraph.graph import START, StateGraph
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition

# load_dotenv()

# DB_PATH = "chatbot.db"

# # -------------------
# # 1. LLM + embeddings
# # -------------------
# llm = ChatGroq(model="openai/gpt-oss-120b")
# embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# # -------------------
# # 2. PDF retriever store (per thread, in memory)
# # -------------------
# _THREAD_RETRIEVERS: Dict[str, Any] = {}
# _THREAD_METADATA: Dict[str, dict] = {}


# def ingest_pdf(file_bytes: bytes, thread_id: str, filename: Optional[str] = None) -> dict:
#     """Build a FAISS retriever for the uploaded PDF and store it for the thread."""
#     if not file_bytes:
#         raise ValueError("No bytes received for ingestion.")

#     with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
#         temp_file.write(file_bytes)
#         temp_path = temp_file.name

#     try:
#         docs = PyPDFLoader(temp_path).load()
#         splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#         chunks = splitter.split_documents(docs)
#         if not chunks:
#             raise ValueError("No text found in this PDF (it may be a scanned image).")

#         vector_store = FAISS.from_documents(chunks, embeddings)
#         summary = {
#             "filename": filename or os.path.basename(temp_path),
#             "documents": len(docs),
#             "chunks": len(chunks),
#         }
#         _THREAD_RETRIEVERS[str(thread_id)] = vector_store.as_retriever(
#             search_type="similarity", search_kwargs={"k": 4}
#         )
#         _THREAD_METADATA[str(thread_id)] = summary
#         return summary
#     finally:
#         try:
#             os.remove(temp_path)
#         except OSError:
#             pass


# def thread_document_metadata(thread_id: str) -> dict:
#     return _THREAD_METADATA.get(str(thread_id), {})


# # -------------------
# # 3. Tools
# # -------------------
# search_tool = DuckDuckGoSearchRun(region="us-en")


# @tool
# def calculator(first_num: float, second_num: float, operation: str) -> dict:
#     """
#     Perform a basic arithmetic operation on two numbers.
#     Supported operations: add, sub, mul, div
#     """
#     if operation == "add":
#         result = first_num + second_num
#     elif operation == "sub":
#         result = first_num - second_num
#     elif operation == "mul":
#         result = first_num * second_num
#     elif operation == "div":
#         if second_num == 0:
#             return {"error": "Division by zero is not allowed"}
#         result = first_num / second_num
#     else:
#         return {"error": f"Unsupported operation '{operation}'"}
#     return {"result": result}


# @tool
# def get_stock_price(symbol: str) -> dict:
#     """Fetch the latest stock price for a symbol (e.g. 'AAPL', 'TSLA')."""
#     api_key = os.getenv("ALPHAVANTAGE_API_KEY")
#     if not api_key:
#         return {"error": "ALPHAVANTAGE_API_KEY is not set in .env"}
#     try:
#         response = requests.get(
#             "https://www.alphavantage.co/query",
#             params={"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": api_key},
#             timeout=15,
#         )
#         response.raise_for_status()
#         return response.json()
#     except (requests.RequestException, ValueError) as e:
#         # Don't return str(e): it can contain the URL with the API key.
#         return {"error": f"Stock lookup failed ({type(e).__name__})"}


# @tool
# def rag_tool(query: str, config: RunnableConfig) -> dict:
#     """Retrieve relevant information from the PDF uploaded in this chat."""
#     # thread_id comes from the run config, so the model can't get it wrong.
#     thread_id = str(config.get("configurable", {}).get("thread_id"))
#     retriever = _THREAD_RETRIEVERS.get(thread_id)
#     if retriever is None:
#         return {"error": "No document indexed for this chat. Upload a PDF first."}

#     result = retriever.invoke(query)
#     return {
#         "context": [doc.page_content for doc in result],
#         "metadata": [doc.metadata for doc in result],
#         "source_file": thread_document_metadata(thread_id).get("filename"),
#     }


# tools = [search_tool, get_stock_price, calculator, rag_tool]
# llm_with_tools = llm.bind_tools(tools)


# # -------------------
# # 4. Graph
# # -------------------
# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]


# def chat_node(state: ChatState, config: RunnableConfig):
#     """LLM node that may answer or request a tool call."""
#     thread_id = config.get("configurable", {}).get("thread_id")
#     filename = thread_document_metadata(thread_id).get("filename")
#     document_note = (
#         f"A PDF named '{filename}' is uploaded; use `rag_tool` for questions about it."
#         if filename
#         else "No PDF is uploaded. If the user asks about a document, ask them to attach one."
#     )
#     system_message = SystemMessage(
#         content=(
#             "You are Tarka AI, a helpful assistant. Use the web search, stock price "
#             f"and calculator tools when helpful. {document_note}"
#         )
#     )
#     response = llm_with_tools.invoke([system_message, *state["messages"]], config=config)
#     return {"messages": [response]}


# conn = sqlite3.connect(DB_PATH, check_same_thread=False)
# checkpointer = SqliteSaver(conn=conn)
# checkpointer.setup()

# graph = StateGraph(ChatState)
# graph.add_node("chat_node", chat_node)
# graph.add_node("tools", ToolNode(tools))
# graph.add_edge(START, "chat_node")
# graph.add_conditional_edges("chat_node", tools_condition)
# graph.add_edge("tools", "chat_node")

# chatbot = graph.compile(checkpointer=checkpointer)


# def load_messages(thread_id: str) -> list:
#     state = chatbot.get_state(config={"configurable": {"thread_id": str(thread_id)}})
#     return state.values.get("messages", [])


# # -------------------
# # 5. Chat titles
# # -------------------
# def _db(sql: str, params: tuple = ()) -> list:
#     """Run one statement on a short-lived connection."""
#     connection = sqlite3.connect(DB_PATH, timeout=10)
#     try:
#         with connection:
#             return connection.execute(sql, params).fetchall()
#     finally:
#         connection.close()


# _db(
#     "CREATE TABLE IF NOT EXISTS chat_titles ("
#     "thread_id TEXT PRIMARY KEY, title TEXT NOT NULL, updated_at REAL NOT NULL)"
# )


# def _short_title(text: str, limit: int = 40) -> str:
#     text = " ".join(str(text).split())
#     if not text:
#         return "New chat"
#     if len(text) <= limit:
#         return text
#     return text[:limit].rsplit(" ", 1)[0] + "…"


# def generate_title(first_message: str) -> str:
#     """Ask the LLM for a short title; fall back to the message itself."""
#     try:
#         response = llm.invoke(
#             [
#                 SystemMessage(
#                     content="Write a title of 3 to 6 words summarising the user's message. "
#                     "Reply with the title only: no quotes, no full stop. Do not answer it."
#                 ),
#                 HumanMessage(content=first_message[:1000]),
#             ]
#         )
#         title = response.content.strip().strip("\"'*#. ")
#         return _short_title(title or first_message, 60)
#     except Exception:
#         return _short_title(first_message)


# def touch_thread(thread_id: str, first_message: str) -> None:
#     """Create a title for a new chat, or move an existing chat to the top."""
#     thread_id = str(thread_id)
#     if _db("SELECT 1 FROM chat_titles WHERE thread_id = ?", (thread_id,)):
#         _db("UPDATE chat_titles SET updated_at = ? WHERE thread_id = ?", (time.time(), thread_id))
#     else:
#         _db(
#             "INSERT OR IGNORE INTO chat_titles VALUES (?, ?, ?)",
#             (thread_id, generate_title(first_message), time.time()),
#         )


# def backfill_titles() -> None:
#     """Give chats saved by the old version a title taken from their first message."""
#     known = {row[0] for row in _db("SELECT thread_id FROM chat_titles")}
#     latest: Dict[str, str] = {}
#     for checkpoint in checkpointer.list(None):
#         thread_id = checkpoint.config["configurable"]["thread_id"]
#         ts = checkpoint.checkpoint["ts"]
#         if thread_id not in known and ts > latest.get(thread_id, ""):
#             latest[thread_id] = ts

#     for thread_id, ts in latest.items():
#         first = next(
#             (m.content for m in load_messages(thread_id) if isinstance(m, HumanMessage)), ""
#         )
#         _db(
#             "INSERT OR IGNORE INTO chat_titles VALUES (?, ?, ?)",
#             (thread_id, _short_title(first), datetime.fromisoformat(ts).timestamp()),
#         )


# def list_threads() -> list[tuple[str, str]]:
#     """(thread_id, title) pairs, most recent first."""
#     return _db("SELECT thread_id, title FROM chat_titles ORDER BY updated_at DESC")


# def rename_thread(thread_id: str, title: str) -> None:
#     if title.strip():
#         _db(
#             "UPDATE chat_titles SET title = ? WHERE thread_id = ?",
#             (title.strip()[:60], str(thread_id)),
#         )


# def delete_thread(thread_id: str) -> None:
#     thread_id = str(thread_id)
#     checkpointer.delete_thread(thread_id)
#     _db("DELETE FROM chat_titles WHERE thread_id = ?", (thread_id,))
#     _THREAD_RETRIEVERS.pop(thread_id, None)
#     _THREAD_METADATA.pop(thread_id, None)


# backfill_titles()






from __future__ import annotations

import os
import sqlite3
import tempfile
import time
from datetime import datetime
from typing import Annotated, Any, Dict, Optional, TypedDict

import requests
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from ddgs import DDGS
import logging
import psycopg
from psycopg.rows import dict_row
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_community.vectorstores import FAISS
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

DB_PATH = "chatbot.db"
DATABASE_URL = os.getenv("DATABASE_URL")
logger = logging.getLogger(__name__)

# -------------------
# 1. LLM + embeddings
# -------------------
llm = ChatGroq(model="openai/gpt-oss-120b")
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# -------------------
# 2. PDF retriever store (per thread, in memory)
# -------------------
_THREAD_RETRIEVERS: Dict[str, Any] = {}
_THREAD_METADATA: Dict[str, dict] = {}


def ingest_pdf(file_bytes: bytes, thread_id: str, filename: Optional[str] = None) -> dict:
    """Build a FAISS retriever for the uploaded PDF and store it for the thread."""
    if not file_bytes:
        raise ValueError("No bytes received for ingestion.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(file_bytes)
        temp_path = temp_file.name

    try:
        docs = PyPDFLoader(temp_path).load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(docs)
        if not chunks:
            raise ValueError("No text found in this PDF (it may be a scanned image).")

        vector_store = FAISS.from_documents(chunks, embeddings)
        summary = {
            "filename": filename or os.path.basename(temp_path),
            "documents": len(docs),
            "chunks": len(chunks),
        }
        _THREAD_RETRIEVERS[str(thread_id)] = vector_store.as_retriever(
            search_type="similarity", search_kwargs={"k": 4}
        )
        _THREAD_METADATA[str(thread_id)] = summary
        return summary
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


def thread_document_metadata(thread_id: str) -> dict:
    return _THREAD_METADATA.get(str(thread_id), {})


# -------------------
# 3. Tools
# -------------------
@tool
def search_tool(query: str) -> dict:
    """Search the internet for current information and news."""
    for backend in ["duckduckgo", "bing", "brave"]:
        try:
            results = DDGS(timeout=15).text(
                query, region="us-en", safesearch="moderate",
                max_results=5, backend=backend
            )
            if results:
                return {"results": results, "source": backend}
        except Exception as exc:
            logger.warning("Search backend %s failed: %s", backend, type(exc).__name__)
    return {"error": "Web search is temporarily unavailable. Please try again."}


@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div
    """
    if operation == "add":
        result = first_num + second_num
    elif operation == "sub":
        result = first_num - second_num
    elif operation == "mul":
        result = first_num * second_num
    elif operation == "div":
        if second_num == 0:
            return {"error": "Division by zero is not allowed"}
        result = first_num / second_num
    else:
        return {"error": f"Unsupported operation '{operation}'"}
    return {"result": result}


@tool
def get_stock_price(symbol: str) -> dict:
    """Fetch the latest stock price for a symbol (e.g. 'AAPL', 'TSLA')."""
    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    if not api_key:
        return {"error": "ALPHAVANTAGE_API_KEY is not set in .env"}
    try:
        response = requests.get(
            "https://www.alphavantage.co/query",
            params={"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": api_key},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as e:
        # Don't return str(e): it can contain the URL with the API key.
        return {"error": f"Stock lookup failed ({type(e).__name__})"}


@tool
def rag_tool(query: str, config: RunnableConfig) -> dict:
    """Retrieve relevant information from the PDF uploaded in this chat."""
    # thread_id comes from the run config, so the model can't get it wrong.
    thread_id = str(config.get("configurable", {}).get("thread_id"))
    retriever = _THREAD_RETRIEVERS.get(thread_id)
    if retriever is None:
        return {"error": "No document indexed for this chat. Upload a PDF first."}

    result = retriever.invoke(query)
    return {
        "context": [doc.page_content for doc in result],
        "metadata": [doc.metadata for doc in result],
        "source_file": thread_document_metadata(thread_id).get("filename"),
    }


tools = [search_tool, get_stock_price, calculator, rag_tool]
llm_with_tools = llm.bind_tools(tools)


# -------------------
# 4. Graph
# -------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: ChatState, config: RunnableConfig):
    """LLM node that may answer or request a tool call."""
    thread_id = config.get("configurable", {}).get("thread_id")
    filename = thread_document_metadata(thread_id).get("filename")
    document_note = (
        f"A PDF named '{filename}' is uploaded; use `rag_tool` for questions about it."
        if filename
        else "No PDF is uploaded. If the user asks about a document, ask them to attach one."
    )
    system_message = SystemMessage(
        content=(
            "You are Tarka AI, a helpful assistant. Use the web search, stock price "
            f"and calculator tools when helpful. Use get_stock_price for stock quotes; never invent live prices or claim failed searches succeeded. {document_note}"
        )
    )
    response = llm_with_tools.invoke([system_message, *state["messages"]], config=config)
    return {"messages": [response]}


if DATABASE_URL:
    from psycopg_pool import ConnectionPool
    pool = ConnectionPool(
        conninfo=DATABASE_URL, min_size=1, max_size=5,
        kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
    )
    checkpointer = PostgresSaver(pool)
else:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn=conn)
checkpointer.setup()

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", ToolNode(tools))
graph.add_edge(START, "chat_node")
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools", "chat_node")

chatbot = graph.compile(checkpointer=checkpointer)


def load_messages(thread_id: str) -> list:
    state = chatbot.get_state(config={"configurable": {"thread_id": str(thread_id)}})
    return state.values.get("messages", [])


# -------------------
# 5. Chat titles
# -------------------
def _db(sql: str, params: tuple = ()) -> list:
    """Run one statement on a short-lived connection."""
    if DATABASE_URL:
        sql = sql.replace("?", "%s").replace(
            "INSERT OR IGNORE INTO chat_titles", "INSERT INTO chat_titles"
        )
        if sql.startswith("INSERT INTO chat_titles"):
            sql += " ON CONFLICT (thread_id) DO NOTHING"
        with pool.connection() as connection:
            with connection.cursor(row_factory=psycopg.rows.tuple_row) as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall() if cursor.description else []
    connection = sqlite3.connect(DB_PATH, timeout=10)
    try:
        with connection:
            return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


_db(
    "CREATE TABLE IF NOT EXISTS chat_titles ("
    "thread_id TEXT PRIMARY KEY, title TEXT NOT NULL, updated_at DOUBLE PRECISION NOT NULL)"
)


def _short_title(text: str, limit: int = 40) -> str:
    text = " ".join(str(text).split())
    if not text:
        return "New chat"
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


def generate_title(first_message: str) -> str:
    """Ask the LLM for a short title; fall back to the message itself."""
    try:
        response = llm.invoke(
            [
                SystemMessage(
                    content="Write a title of 3 to 6 words summarising the user's message. "
                    "Reply with the title only: no quotes, no full stop. Do not answer it."
                ),
                HumanMessage(content=first_message[:1000]),
            ]
        )
        title = response.content.strip().strip("\"'*#. ")
        return _short_title(title or first_message, 60)
    except Exception:
        return _short_title(first_message)


def touch_thread(thread_id: str, first_message: str) -> None:
    """Create a title for a new chat, or move an existing chat to the top."""
    thread_id = str(thread_id)
    if _db("SELECT 1 FROM chat_titles WHERE thread_id = ?", (thread_id,)):
        _db("UPDATE chat_titles SET updated_at = ? WHERE thread_id = ?", (time.time(), thread_id))
    else:
        _db(
            "INSERT OR IGNORE INTO chat_titles VALUES (?, ?, ?)",
            (thread_id, generate_title(first_message), time.time()),
        )


def backfill_titles() -> None:
    """Give chats saved by the old version a title taken from their first message."""
    known = {row[0] for row in _db("SELECT thread_id FROM chat_titles")}
    latest: Dict[str, str] = {}
    for checkpoint in checkpointer.list(None):
        thread_id = checkpoint.config["configurable"]["thread_id"]
        ts = checkpoint.checkpoint["ts"]
        if thread_id not in known and ts > latest.get(thread_id, ""):
            latest[thread_id] = ts

    for thread_id, ts in latest.items():
        first = next(
            (m.content for m in load_messages(thread_id) if isinstance(m, HumanMessage)), ""
        )
        _db(
            "INSERT OR IGNORE INTO chat_titles VALUES (?, ?, ?)",
            (thread_id, _short_title(first), datetime.fromisoformat(ts).timestamp()),
        )


def list_threads(owner_id: Optional[str] = None) -> list[tuple[str, str]]:
    """List only chats belonging to the supplied authenticated owner."""
    if owner_id:
        import hashlib
        prefix = hashlib.sha256(owner_id.encode()).hexdigest() + ":"
        return _db("SELECT thread_id, title FROM chat_titles WHERE thread_id LIKE ? ORDER BY updated_at DESC", (prefix + "%",))
    if DATABASE_URL:
        return []
    return _db("SELECT thread_id, title FROM chat_titles ORDER BY updated_at DESC")


def new_thread_id(owner_id: str) -> str:
    import hashlib
    import uuid
    return hashlib.sha256(owner_id.encode()).hexdigest() + ":" + str(uuid.uuid4())


def rename_thread(thread_id: str, title: str) -> None:
    if title.strip():
        _db(
            "UPDATE chat_titles SET title = ? WHERE thread_id = ?",
            (title.strip()[:60], str(thread_id)),
        )


def delete_thread(thread_id: str) -> None:
    thread_id = str(thread_id)
    checkpointer.delete_thread(thread_id)
    _db("DELETE FROM chat_titles WHERE thread_id = ?", (thread_id,))
    _THREAD_RETRIEVERS.pop(thread_id, None)
    _THREAD_METADATA.pop(thread_id, None)


if not DATABASE_URL:
    backfill_titles()


































