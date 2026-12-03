from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import sqlite3

load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}

# SQLite connection
conn = sqlite3.connect(
    database="chatbot.db",
    check_same_thread=False
)

# Checkpointer
checkpointer = SqliteSaver(conn=conn)

# Graph
graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# Compile graph
chatbot = graph.compile(checkpointer=checkpointer)

# Function to retrieve all thread IDs
def retrieve_all_threads():
    all_threads = set()

    for checkpoint in checkpointer.list(None):
        all_threads.add(
            checkpoint.config["configurable"]["thread_id"]
        )

    return list(all_threads)






































# from langgraph.graph import StateGraph, START, END
# from typing import TypedDict, Annotated
# from langchain_core.messages import BaseMessage, HumanMessage
# from langchain_groq import ChatGroq
# from langgraph.checkpoint.sqlite import SqliteSaver
# from langgraph.graph.message import add_messages
# from dotenv import load_dotenv
# import sqlite3

# load_dotenv()

# llm = ChatGroq(model="llama-3.3-70b-versatile")

# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]

# def chat_node(state: ChatState):
#     messages = state['messages']
#     response = llm.invoke(messages)
#     return {"messages": [response]}

# conn = sqlite3.connect(database='chatbot.db', check_same_thread=False)

# # Thread names table banao
# conn.execute("""
#     CREATE TABLE IF NOT EXISTS thread_names (
#         thread_id TEXT PRIMARY KEY,
#         name TEXT
#     )
# """)
# conn.commit()

# checkpointer = SqliteSaver(conn=conn)

# graph = StateGraph(ChatState)
# graph.add_node("chat_node", chat_node)
# graph.add_edge(START, "chat_node")
# graph.add_edge("chat_node", END)

# chatbot = graph.compile(checkpointer=checkpointer)

# def retrieve_all_threads():
#     all_threads = set()
#     for checkpoint in checkpointer.list(None):
#         all_threads.add(checkpoint.config['configurable']['thread_id'])
#     return list(all_threads)

# def save_thread_name(thread_id: str, name: str):
#     conn.execute("""
#         INSERT OR IGNORE INTO thread_names (thread_id, name) VALUES (?, ?)
#     """, (str(thread_id), name))
#     conn.commit()

# def get_thread_name(thread_id: str):
#     cursor = conn.execute("SELECT name FROM thread_names WHERE thread_id = ?", (str(thread_id),))
#     row = cursor.fetchone()
#     return row[0] if row else str(thread_id)[:8] + "..."