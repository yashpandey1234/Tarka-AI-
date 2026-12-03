# from langgraph.graph import StateGraph, START
# from typing import TypedDict, Annotated

# from langchain_core.messages import BaseMessage
# from langchain_groq import ChatGroq

# from langgraph.checkpoint.sqlite import SqliteSaver
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition

# from langchain_core.tools import tool
# from langchain_mcp_adapters.client import MultiServerMCPClient

# from dotenv import load_dotenv

# import sqlite3
# import requests
# import asyncio

# load_dotenv()

# # ====================================
# # GROQ MODEL
# # ====================================

# llm = ChatGroq(
#     model="llama-3.1-8b-instant",
#     temperature=0
# )

# # ====================================
# # STOCK TOOL
# # ====================================

# @tool
# def get_stock_price(symbol: str) -> str:
#     """
#     Get latest stock price.

#     Examples:
#     AAPL
#     TSLA
#     MSFT
#     """

#     url = (
#         f"https://www.alphavantage.co/query"
#         f"?function=GLOBAL_QUOTE"
#         f"&symbol={symbol}"
#         f"&apikey=DZPGJ2O8YS6CKBSO"
#     )

#     response = requests.get(url)

#     return str(response.json())


# # ====================================
# # MCP TOOLS
# # ====================================

# async def load_mcp_tools():

#     client = MultiServerMCPClient(
#         {
#             "expense": {
#                 "transport": "streamable_http",
#                 "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
#             }
#         }
#     )

#     return await client.get_tools()


# mcp_tools = asyncio.run(load_mcp_tools())

# print("\n==============================")
# print("MCP TOOLS LOADED")
# print("==============================")

# for tool in mcp_tools:
#     print(tool.name)

# # ====================================
# # ALL TOOLS
# # ====================================

# tools = [
#     get_stock_price,
#     *mcp_tools
# ]

# print("\n==============================")
# print("ACTIVE TOOLS")
# print("==============================")

# for tool in tools:
#     print(tool.name)

# llm_with_tools = llm.bind_tools(tools)

# # ====================================
# # STATE
# # ====================================

# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]

# # ====================================
# # CHAT NODE
# # ====================================

# def chat_node(state: ChatState):

#     messages = state["messages"]

#     response = llm_with_tools.invoke(messages)

#     return {
#         "messages": [response]
#     }

# # ====================================
# # TOOL NODE
# # ====================================

# tool_node = ToolNode(tools)

# # ====================================
# # SQLITE MEMORY
# # ====================================

# conn = sqlite3.connect(
#     "chatbot.db",
#     check_same_thread=False
# )

# checkpointer = SqliteSaver(conn)

# # ====================================
# # GRAPH
# # ====================================

# graph = StateGraph(ChatState)

# graph.add_node(
#     "chat_node",
#     chat_node
# )

# graph.add_node(
#     "tools",
#     tool_node
# )

# graph.add_edge(
#     START,
#     "chat_node"
# )

# graph.add_conditional_edges(
#     "chat_node",
#     tools_condition
# )

# graph.add_edge(
#     "tools",
#     "chat_node"
# )

# chatbot = graph.compile(
#     checkpointer=checkpointer
# )

# # ====================================
# # THREAD HELPER
# # ====================================

# def retrieve_all_threads():

#     all_threads = set()

#     for checkpoint in checkpointer.list(None):

#         all_threads.add(
#             checkpoint.config["configurable"]["thread_id"]
#         )

#     return list(all_threads)







































from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated

from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient

from dotenv import load_dotenv

import sqlite3
import requests
import asyncio

load_dotenv()

# ====================================
# GROQ MODEL
# ====================================

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

# ====================================
# STOCK TOOL
# ====================================

@tool
def get_stock_price(symbol: str) -> str:
    """
    Get latest stock price.

    Example:
    AAPL
    TSLA
    MSFT
    """

    url = (
        f"https://www.alphavantage.co/query"
        f"?function=GLOBAL_QUOTE"
        f"&symbol={symbol}"
        f"&apikey=DZPGJ2O8YS6CKBSO"
    )

    response = requests.get(url)

    return str(response.json())

# ====================================
# MCP TOOLS
# ====================================

async def load_mcp_tools():

    client = MultiServerMCPClient(
        {
            "expense": {
                "transport": "streamable_http",
                "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
            }
        }
    )

    return await client.get_tools()

mcp_tools = asyncio.run(load_mcp_tools())

print("\nMCP TOOLS LOADED:\n")

for tool in mcp_tools:
    print(tool.name)

# ====================================
# TOOL LIST
# ====================================

tools = [
    get_stock_price,
    *mcp_tools
]

llm_with_tools = llm.bind_tools(tools)

# ====================================
# STATE
# ====================================

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# ====================================
# CHAT NODE
# ====================================

def chat_node(state: ChatState):

    messages = state["messages"]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }

# ====================================
# TOOL NODE
# ====================================

tool_node = ToolNode(tools)

# ====================================
# SQLITE MEMORY
# ====================================

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)

checkpointer = SqliteSaver(conn)

# ====================================
# GRAPH
# ====================================

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_node")

graph.add_conditional_edges(
    "chat_node",
    tools_condition
)

graph.add_edge(
    "tools",
    "chat_node"
)

chatbot = graph.compile(
    checkpointer=checkpointer
)

# ====================================
# THREADS
# ====================================

def retrieve_all_threads():

    all_threads = set()

    for checkpoint in checkpointer.list(None):

        all_threads.add(
            checkpoint.config["configurable"]["thread_id"]
        )

    return list(all_threads)


















# from langgraph.graph import StateGraph, START, END
# from typing import TypedDict, Annotated

# from langchain_core.messages import BaseMessage
# from langchain_groq import ChatGroq

# from langgraph.checkpoint.sqlite import SqliteSaver
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition

# from langchain_core.tools import tool

# from dotenv import load_dotenv

# import sqlite3
# import requests

# load_dotenv()

# # =========================
# # GROQ MODEL
# # =========================

# llm = ChatGroq(
#     model="llama-3.1-8b-instant",
#     temperature=0
# )

# # =========================
# # TOOL
# # =========================

# @tool
# def get_stock_price(symbol: str) -> str:
#     """
#     Get latest stock price.
#     Example:
#     AAPL
#     TSLA
#     MSFT
#     """

#     url = (
#         f"https://www.alphavantage.co/query"
#         f"?function=GLOBAL_QUOTE"
#         f"&symbol={symbol}"
#         f"&apikey=DZPGJ2O8YS6CKBSO"
#     )

#     response = requests.get(url)

#     return str(response.json())

# # =========================
# # TOOLS
# # =========================

# tools = [get_stock_price]

# llm_with_tools = llm.bind_tools(tools)

# # =========================
# # STATE
# # =========================

# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]

# # =========================
# # CHAT NODE
# # =========================

# def chat_node(state: ChatState):

#     messages = state["messages"]

#     print("\n====================")
#     print("MESSAGES")
#     print(messages)
#     print("====================")

#     response = llm_with_tools.invoke(messages)

#     return {
#         "messages": [response]
#     }

# # =========================
# # TOOL NODE
# # =========================

# tool_node = ToolNode(tools)

# # =========================
# # SQLITE MEMORY
# # =========================

# conn = sqlite3.connect(
#     "chatbot.db",
#     check_same_thread=False
# )

# checkpointer = SqliteSaver(conn)

# # =========================
# # GRAPH
# # =========================

# graph = StateGraph(ChatState)

# graph.add_node(
#     "chat_node",
#     chat_node
# )

# graph.add_node(
#     "tools",
#     tool_node
# )

# graph.add_edge(
#     START,
#     "chat_node"
# )

# graph.add_conditional_edges(
#     "chat_node",
#     tools_condition
# )

# graph.add_edge(
#     "tools",
#     "chat_node"
# )

# chatbot = graph.compile(
#     checkpointer=checkpointer
# )

# # =========================
# # THREADS
# # =========================

# def retrieve_all_threads():

#     all_threads = set()

#     for checkpoint in checkpointer.list(None):

#         all_threads.add(
#             checkpoint.config["configurable"]["thread_id"]
#         )

#     return list(all_threads)