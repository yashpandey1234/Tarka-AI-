
import streamlit as st
from langgraph_database_backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid

# **************************************** utility functions *************************

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    # Check if messages key exists in state values, return empty list if not
    return state.values.get('messages', [])


# **************************************** Session Setup ******************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])


# **************************************** Sidebar UI *********************************

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages


# **************************************** Main UI ************************************

# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:

    # first add the message to message_history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    #CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {
            "thread_id": st.session_state["thread_id"]
        },
        "run_name": "chat_turn",
    }

    # first add the message to message_history
    with st.chat_message('assistant'):

        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config= CONFIG,
                stream_mode= 'messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})












































































# import streamlit as st
# from langgraph_database_backend import chatbot, retrieve_all_threads, save_thread_name, get_thread_name
# from langchain_core.messages import HumanMessage
# import uuid
 
# st.set_page_config(page_title="VartaLaap", page_icon="💬", layout="wide")
 
# # ───────────────────── Theme Setup ─────────────────────
# if "dark_mode" not in st.session_state:
#     st.session_state["dark_mode"] = False
 
# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []
 
# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = str(uuid.uuid4())
 
# if "chat_threads" not in st.session_state:
#     st.session_state["chat_threads"] = retrieve_all_threads()
 
# if "thread_named" not in st.session_state:
#     st.session_state["thread_named"] = False
 
# dark = st.session_state["dark_mode"]
 
# if dark:
#     bg        = "#212121"
#     sidebar   = "#171717"
#     text      = "#ececec"
#     subtext   = "#aaaaaa"
#     inputbg   = "#2f2f2f"
#     btnbg     = "#2a2a2a"
#     btntext   = "#ececec"
#     border    = "#444"
# else:
#     bg        = "#ffffff"
#     sidebar   = "#f7f7f8"
#     text      = "#111111"
#     subtext   = "#666666"
#     inputbg   = "#f0f0f0"
#     btnbg     = "#e8e8e8"
#     btntext   = "#111111"
#     border    = "#dddddd"
 
# st.markdown(f"""
# <style>
# section[data-testid="stSidebar"] > div {{
#     background-color: {sidebar};
#     padding: 20px 12px;
# }}
# section[data-testid="stSidebar"] p,
# section[data-testid="stSidebar"] span,
# section[data-testid="stSidebar"] label {{
#     color: {text} !important;
# }}
# section[data-testid="stSidebar"] .stButton button {{
#     background-color: {btnbg};
#     color: {btntext};
#     border: 1px solid {border};
#     border-radius: 8px;
#     width: 100%;
#     text-align: left;
#     padding: 8px 12px;
#     margin-bottom: 6px;
#     font-size: 13px;
#     white-space: nowrap;
#     overflow: hidden;
#     text-overflow: ellipsis;
# }}
# section[data-testid="stSidebar"] .stButton button:hover {{
#     opacity: 0.85;
# }}
# .stApp {{
#     background-color: {bg};
# }}
# .stApp p, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3 {{
#     color: {text} !important;
# }}
# [data-testid="stChatInput"] textarea {{
#     background-color: {inputbg} !important;
#     color: {text} !important;
# }}
# #MainMenu, footer, header {{visibility: hidden;}}
# </style>
# """, unsafe_allow_html=True)
 
# # ───────────────────── Utility Functions ─────────────────────
# def reset_chat():
#     st.session_state["thread_id"] = str(uuid.uuid4())
#     st.session_state["message_history"] = []
#     st.session_state["thread_named"] = False
#     threads = retrieve_all_threads()
#     st.session_state["chat_threads"] = threads
 
# def load_conversation(thread_id):
#     state = chatbot.get_state(config={"configurable": {"thread_id": str(thread_id)}})
#     return state.values.get("messages", [])
 
# # ───────────────────── Sidebar ─────────────────────
# with st.sidebar:
#     st.markdown(f"<h2 style='color:{text}; margin-bottom:4px;'>💬 VartaLaap 1.0</h2>", unsafe_allow_html=True)
#     st.markdown(f"<p style='color:{subtext}; font-size:12px; margin-bottom:16px;'>Powered by Llama 3.3</p>", unsafe_allow_html=True)
 
#     if st.button("✏️  New Chat"):
#         reset_chat()
#         st.rerun()
 
#     # Dark / Light toggle
#     toggle_label = "☀️ Switch to Light Mode" if dark else "🌙 Switch to Dark Mode"
#     if st.button(toggle_label):
#         st.session_state["dark_mode"] = not st.session_state["dark_mode"]
#         st.rerun()
 
#     st.markdown(f"<hr style='border:1px solid {border}; margin:16px 0;'>", unsafe_allow_html=True)
#     st.markdown(f"<p style='color:{subtext}; font-size:12px; margin-bottom:8px;'>🕓 Recent Chats</p>", unsafe_allow_html=True)
 
#     all_threads = retrieve_all_threads()
#     if all_threads:
#         for tid in reversed(all_threads):
#             name = get_thread_name(tid)
#             if st.button(f"💬 {name}", key=f"thread_{tid}"):
#                 st.session_state["thread_id"] = tid
#                 st.session_state["thread_named"] = True
#                 msgs = load_conversation(tid)
#                 temp = []
#                 for msg in msgs:
#                     role = "user" if isinstance(msg, HumanMessage) else "assistant"
#                     temp.append({"role": role, "content": msg.content})
#                 st.session_state["message_history"] = temp
#                 st.rerun()
#     else:
#         st.markdown(f"<p style='color:{subtext}; font-size:12px;'>No conversations yet.</p>", unsafe_allow_html=True)
 
# # ───────────────────── Main Area ─────────────────────
# if not st.session_state["message_history"]:
#     st.markdown(f"""
#     <div style='text-align:center; margin-top:120px;'>
#         <div style='font-size:56px;'>💬</div>
#         <h1 style='color:{text}; margin:12px 0 6px 0;'>VartaLaap</h1>
#         <p style='color:{subtext}; font-size:15px;'>Aapka AI assistant — kuch bhi poochho!</p>
#     </div>
#     """, unsafe_allow_html=True)
 
# for message in st.session_state["message_history"]:
#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])
 
# user_input = st.chat_input("Message VartaLaap...")
 
# if user_input:
#     if not st.session_state["thread_named"]:
#         name = user_input[:40] + ("..." if len(user_input) > 40 else "")
#         save_thread_name(str(st.session_state["thread_id"]), name)
#         st.session_state["thread_named"] = True
#         st.session_state["chat_threads"] = retrieve_all_threads()
 
#     st.session_state["message_history"].append({"role": "user", "content": user_input})
#     with st.chat_message("user"):
#         st.markdown(user_input)
 
#     CONFIG = {"configurable": {"thread_id": str(st.session_state["thread_id"])}}
 
#     with st.chat_message("assistant"):
#         ai_message = st.write_stream(
#             chunk.content
#             for chunk, meta in chatbot.stream(
#                 {"messages": [HumanMessage(content=user_input)]},
#                 config=CONFIG,
#                 stream_mode="messages"
#             )
#         )
 
#     st.session_state["message_history"].append({"role": "assistant", "content": ai_message})