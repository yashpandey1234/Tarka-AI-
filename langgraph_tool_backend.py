from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated

from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool

from dotenv import load_dotenv

import sqlite3
import requests

load_dotenv()

# --------------------------------------------------
# LLM (Groq)
# --------------------------------------------------

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)

# --------------------------------------------------
# TOOLS
# --------------------------------------------------

search_tool = DuckDuckGoSearchRun(region="us-en")

@tool
def calculator(
    first_num: float,
    second_num: float,
    operation: str
) -> dict:
    """
    Perform arithmetic operations.

    Supported:
    add
    sub
    mul
    div
    """

    try:

        if operation == "add":
            result = first_num + second_num

        elif operation == "sub":
            result = first_num - second_num

        elif operation == "mul":
            result = first_num * second_num

        elif operation == "div":

            if second_num == 0:
                return {
                    "error":
                    "Division by zero is not allowed"
                }

            result = first_num / second_num

        else:

            return {
                "error":
                f"Unsupported operation {operation}"
            }

        return {
            "first_num": first_num,
            "second_num": second_num,
            "operation": operation,
            "result": result
        }

    except Exception as e:

        return {
            "error": str(e)
        }


@tool
def get_stock_price(symbol: str) -> dict:
    """
    Get stock price.

    Example:
    AAPL
    TSLA
    MSFT
    """

    url = (
        "https://www.alphavantage.co/query"
        f"?function=GLOBAL_QUOTE"
        f"&symbol={symbol}"
        f"&apikey=DZPGJ2O8YS6CKBSO"
    )

    response = requests.get(url)

    return response.json()


# --------------------------------------------------
# TOOL LIST
# --------------------------------------------------

tools = [
    search_tool,
    get_stock_price,
    calculator
]

llm_with_tools = llm.bind_tools(tools)

# --------------------------------------------------
# STATE
# --------------------------------------------------

class ChatState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

# --------------------------------------------------
# CHAT NODE
# --------------------------------------------------

def chat_node(state: ChatState):

    messages = state["messages"]

    response = llm_with_tools.invoke(
        messages
    )

    return {
        "messages": [response]
    }

# --------------------------------------------------
# TOOL NODE
# --------------------------------------------------

tool_node = ToolNode(tools)

# --------------------------------------------------
# SQLITE CHECKPOINTER
# --------------------------------------------------

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)

checkpointer = SqliteSaver(
    conn=conn
)

# --------------------------------------------------
# GRAPH
# --------------------------------------------------

graph = StateGraph(ChatState)

graph.add_node(
    "chat_node",
    chat_node
)

graph.add_node(
    "tools",
    tool_node
)

graph.add_edge(
    START,
    "chat_node"
)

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

# --------------------------------------------------
# THREAD HELPER
# --------------------------------------------------

def retrieve_all_threads():

    all_threads = set()

    for checkpoint in checkpointer.list(None):

        all_threads.add(
            checkpoint.config["configurable"]["thread_id"]
        )

    return list(all_threads)