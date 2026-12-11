# import uuid

# import streamlit as st
# from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

# from langraph_rag_backend import (
#     chatbot,
#     ingest_pdf,
#     retrieve_all_threads,
#     thread_document_metadata,
# )


# # =========================== Utilities ===========================
# def generate_thread_id():
#     return uuid.uuid4()


# def reset_chat():
#     thread_id = generate_thread_id()
#     st.session_state["thread_id"] = thread_id
#     add_thread(thread_id)
#     st.session_state["message_history"] = []


# def add_thread(thread_id):
#     if thread_id not in st.session_state["chat_threads"]:
#         st.session_state["chat_threads"].append(thread_id)


# def load_conversation(thread_id):
#     state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}})
#     return state.values.get("messages", [])


# # ======================= Session Initialization ===================
# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []

# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = generate_thread_id()

# if "chat_threads" not in st.session_state:
#     st.session_state["chat_threads"] = retrieve_all_threads()

# if "ingested_docs" not in st.session_state:
#     st.session_state["ingested_docs"] = {}

# add_thread(st.session_state["thread_id"])

# thread_key = str(st.session_state["thread_id"])
# thread_docs = st.session_state["ingested_docs"].setdefault(thread_key, {})
# threads = st.session_state["chat_threads"][::-1]
# selected_thread = None

# # ============================ Sidebar ============================
# st.sidebar.title("Tarka AI ⚛️")
# st.sidebar.markdown(f"**Thread ID:** `{thread_key}`")

# if st.sidebar.button("New Chat", use_container_width=True):
#     reset_chat()
#     st.rerun()

# if thread_docs:
#     latest_doc = list(thread_docs.values())[-1]
#     st.sidebar.success(
#         f"Using `{latest_doc.get('filename')}` "
#         f"({latest_doc.get('chunks')} chunks from {latest_doc.get('documents')} pages)"
#     )
# else:
#     st.sidebar.info("No PDF indexed yet.")

# uploaded_pdf = st.sidebar.file_uploader("Upload a PDF for this chat", type=["pdf"])
# if uploaded_pdf:
#     if uploaded_pdf.name in thread_docs:
#         st.sidebar.info(f"`{uploaded_pdf.name}` already processed for this chat.")
#     else:
#         with st.sidebar.status("Indexing PDF…", expanded=True) as status_box:
#             summary = ingest_pdf(
#                 uploaded_pdf.getvalue(),
#                 thread_id=thread_key,
#                 filename=uploaded_pdf.name,
#             )
#             thread_docs[uploaded_pdf.name] = summary
#             status_box.update(label="✅ PDF indexed", state="complete", expanded=False)

# st.sidebar.subheader("Past conversations")
# if not threads:
#     st.sidebar.write("No past conversations yet.")
# else:
#     for thread_id in threads:
#         if st.sidebar.button(str(thread_id), key=f"side-thread-{thread_id}"):
#             selected_thread = thread_id

# # ============================ Main Layout ========================
# # st.title("Multi Utility Chatbot")
# st.title("⚛️ TARKA AI | The Think Hub")
# st.caption("🧠 Think Smarter. Discover Deeper.")

# # Chat area
# for message in st.session_state["message_history"]:
#     with st.chat_message(message["role"]):
#         st.text(message["content"])

# user_input = st.chat_input("Ask about your document or use tools")

# if user_input:
#     st.session_state["message_history"].append({"role": "user", "content": user_input})
#     with st.chat_message("user"):
#         st.text(user_input)

#     CONFIG = {
#         "configurable": {"thread_id": thread_key},
#         "metadata": {"thread_id": thread_key},
#         "run_name": "chat_turn",
#     }

#     with st.chat_message("assistant"):
#         status_holder = {"box": None}

#         def ai_only_stream():
#             for message_chunk, _ in chatbot.stream(
#                 {"messages": [HumanMessage(content=user_input)]},
#                 config=CONFIG,
#                 stream_mode="messages",
#             ):
#                 if isinstance(message_chunk, ToolMessage):
#                     tool_name = getattr(message_chunk, "name", "tool")
#                     if status_holder["box"] is None:
#                         status_holder["box"] = st.status(
#                             f"🔧 Using `{tool_name}` …", expanded=True
#                         )
#                     else:
#                         status_holder["box"].update(
#                             label=f"🔧 Using `{tool_name}` …",
#                             state="running",
#                             expanded=True,
#                         )

#                 if isinstance(message_chunk, AIMessage):
#                     yield message_chunk.content

#         ai_message = st.write_stream(ai_only_stream())

#         if status_holder["box"] is not None:
#             status_holder["box"].update(
#                 label="✅ Tool finished", state="complete", expanded=False
#             )

#     st.session_state["message_history"].append(
#         {"role": "assistant", "content": ai_message}
#     )

#     doc_meta = thread_document_metadata(thread_key)
#     if doc_meta:
#         st.caption(
#             f"Document indexed: {doc_meta.get('filename')} "
#             f"(chunks: {doc_meta.get('chunks')}, pages: {doc_meta.get('documents')})"
#         )

# st.divider()

# if selected_thread:
#     st.session_state["thread_id"] = selected_thread
#     messages = load_conversation(selected_thread)

#     temp_messages = []
#     for msg in messages:
#         role = "user" if isinstance(msg, HumanMessage) else "assistant"
#         temp_messages.append({"role": role, "content": msg.content})
#     st.session_state["message_history"] = temp_messages
#     st.session_state["ingested_docs"].setdefault(str(selected_thread), {})
#     st.rerun()
















# import uuid
# from datetime import datetime

# import streamlit as st
# from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

# from langraph_rag_backend import (
#     chatbot,
#     delete_thread,
#     ingest_pdf,
#     list_threads,
#     load_messages,
#     rename_thread,
#     thread_document_metadata,
#     touch_thread,
# )

# st.set_page_config(page_title="Tarka AI", page_icon="⚛️", layout="centered")

# # Translucent colours so it works in both light and dark theme.
# st.markdown(
#     """
# <style>
# .block-container {max-width: 780px; padding-top: 4rem;}
# section[data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.2);}
# section[data-testid="stSidebar"] button[kind="tertiary"] {
#     width: 100%; justify-content: flex-start; text-align: left;
#     padding: .3rem .6rem; border-radius: 8px;
# }
# section[data-testid="stSidebar"] button[kind="tertiary"]:hover {background: rgba(124,92,230,.12);}
# section[data-testid="stSidebar"] button[kind="tertiary"] p {
#     white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
# }
# /* compact chat menu button: just the dots */
# section[data-testid="stSidebar"] [data-testid="stPopover"] button {border: none; background: transparent; padding: 0 .4rem;}
# /* user messages: bubble on the right; assistant: plain text */
# div[data-testid="stChatMessage"] {background: transparent;}
# div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
#     background: rgba(124,92,230,.12); border-radius: 18px;
#     width: fit-content; max-width: 85%; margin-left: auto; padding: .7rem 1.1rem;
# }
# [data-testid="stChatMessageAvatarUser"] {display: none;}
# .greeting {text-align: center; font-size: 2.2rem; font-weight: 600; margin: 18vh 0 1.5rem;}
# </style>
# """,
#     unsafe_allow_html=True,
# )


# # =========================== State and callbacks ===========================
# st.session_state.setdefault("thread_id", str(uuid.uuid4()))
# st.session_state.setdefault("pending", None)


# def new_chat():
#     st.session_state["thread_id"] = str(uuid.uuid4())
#     st.session_state["pending"] = None


# def open_chat(thread_id):
#     st.session_state["thread_id"] = thread_id
#     st.session_state["pending"] = None


# def save_title(thread_id):
#     rename_thread(thread_id, st.session_state[f"rename-{thread_id}"])


# def remove_chat(thread_id):
#     delete_thread(thread_id)
#     if thread_id == st.session_state["thread_id"]:
#         new_chat()


# thread_id = st.session_state["thread_id"]

# # ================================= Sidebar =================================
# with st.sidebar:
#     st.title("⚛️ Tarka AI")
#     st.button("New chat", icon=":material/add:", on_click=new_chat, use_container_width=True)
#     search = st.text_input(
#         "Search chats", placeholder="Search chats", label_visibility="collapsed"
#     )
#     st.caption("Recents")

#     threads = [t for t in list_threads() if search.lower() in t[1].lower()]
#     if not threads:
#         st.caption("No chats found." if search else "Your chats will appear here.")

#     for tid, title in threads:
#         row, menu = st.columns([5, 1], vertical_alignment="center")
#         # Escape Markdown so titles show exactly as written.
#         label = "".join("\\" + c if c in "\\`*_[]#<>$:~" else c for c in title)
#         if tid == thread_id:
#             label = f"**{label}**"
#         row.button(label, key=f"open-{tid}", type="tertiary", on_click=open_chat, args=(tid,))
#         with menu.popover("", icon=":material/more_horiz:"):
#             st.text_input(
#                 "Rename", value=title, key=f"rename-{tid}", on_change=save_title, args=(tid,)
#             )
#             st.button(
#                 "Delete", key=f"delete-{tid}", icon=":material/delete:",
#                 on_click=remove_chat, args=(tid,),
#             )


# # ================================= Helpers =================================
# def render_history(messages):
#     """Show user and assistant text; tool messages stay hidden."""
#     reply = []

#     def flush():
#         if reply:
#             with st.chat_message("assistant", avatar="⚛️"):
#                 st.markdown("\n\n".join(reply))
#             reply.clear()

#     for message in messages:
#         if isinstance(message, HumanMessage):
#             flush()
#             with st.chat_message("user"):
#                 st.markdown(message.content)
#         elif isinstance(message, AIMessage) and message.content:
#             reply.append(message.content)
#     flush()


# def index_files(files):
#     for file in files:
#         try:
#             with st.spinner(f"Indexing {file.name}…"):
#                 ingest_pdf(file.getvalue(), thread_id=thread_id, filename=file.name)
#         except Exception as e:
#             st.error(f"Could not read {file.name}: {e}")
#             return False
#     return True


# def stream_reply(text):
#     config = {
#         "configurable": {"thread_id": thread_id},
#         "metadata": {"thread_id": thread_id},
#         "run_name": "chat_turn",
#     }
#     status = None
#     last_id = None
#     for chunk, _ in chatbot.stream(
#         {"messages": [HumanMessage(content=text)]}, config=config, stream_mode="messages"
#     ):
#         if isinstance(chunk, ToolMessage):
#             label = f"Used `{chunk.name}`"
#             if status is None:
#                 status = st.status(label, state="complete")
#             else:
#                 status.update(label=label)
#         elif isinstance(chunk, AIMessage) and chunk.content:
#             if last_id and chunk.id != last_id:
#                 yield "\n\n"
#             last_id = chunk.id
#             yield chunk.content


# def prompt_box():
#     return st.chat_input(
#         "How can I help you today?", accept_file=True, file_type=["pdf"], key="prompt"
#     )


# def show_document():
#     doc = thread_document_metadata(thread_id)
#     if doc:
#         st.caption(f"📄 {doc['filename']} · {doc['documents']} pages")


# # =============================== Main layout ===============================
# history = load_messages(thread_id)
# pending = st.session_state["pending"]

# if not history and not pending:
#     # New chat: greeting with the input box in the middle of the page.
#     hour = datetime.now().hour
#     part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
#     st.markdown(f'<div class="greeting">⚛️ Good {part}</div>', unsafe_allow_html=True)
#     with st.container():
#         submission = prompt_box()
#     show_document()
#     if submission:
#         if index_files(submission.files):
#             if submission.text.strip():
#                 st.session_state["pending"] = submission.text
#             st.rerun()
# else:
#     render_history(history)
#     submission = prompt_box()  # pinned to the bottom
#     text = pending
#     st.session_state["pending"] = None
#     if submission and index_files(submission.files):
#         text = submission.text.strip()

#     if text:
#         with st.chat_message("user"):
#             st.markdown(text)
#         with st.chat_message("assistant", avatar="⚛️"):
#             try:
#                 with st.spinner("Thinking…"):
#                     touch_thread(thread_id, text)
#                 st.write_stream(stream_reply(text))
#             except Exception as e:
#                 st.error(f"Something went wrong: {e}")
#                 st.stop()
#         st.rerun()  # refresh the sidebar title and order

#     show_document()















































import hashlib
from datetime import datetime

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from langraph_rag_backend import (
    chatbot,
    new_thread_id,
    delete_thread,
    ingest_pdf,
    list_threads,
    load_messages,
    rename_thread,
    thread_document_metadata,
    touch_thread,
)

st.set_page_config(page_title="Tarka AI", page_icon="⚛️", layout="centered")

# Translucent colours so it works in both light and dark theme.
st.markdown(
    """
<style>
.block-container {max-width: 780px; padding-top: 4rem;}
section[data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.2);}
section[data-testid="stSidebar"] button[kind="tertiary"] {
    width: 100%; justify-content: flex-start; text-align: left;
    padding: .3rem .6rem; border-radius: 8px;
}
section[data-testid="stSidebar"] button[kind="tertiary"]:hover {background: rgba(124,92,230,.12);}
section[data-testid="stSidebar"] button[kind="tertiary"] p {
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
/* compact chat menu button: just the dots */
section[data-testid="stSidebar"] [data-testid="stPopover"] button {border: none; background: transparent; padding: 0 .4rem;}
/* user messages: bubble on the right; assistant: plain text */
div[data-testid="stChatMessage"] {background: transparent;}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: rgba(124,92,230,.12); border-radius: 18px;
    width: fit-content; max-width: 85%; margin-left: auto; padding: .7rem 1.1rem;
}
[data-testid="stChatMessageAvatarUser"] {display: none;}
.greeting {text-align: center; font-size: 2.2rem; font-weight: 600; margin: 18vh 0 1.5rem;}
</style>
""",
    unsafe_allow_html=True,
)


# =========================== State and callbacks ===========================
if not st.user.is_logged_in:
    st.title("⚛️ Tarka AI")
    st.info("Sign in to access your saved conversations.")
    st.button("Sign in", on_click=st.login)
    st.stop()

subject = st.user.get("sub")
issuer = st.user.get("iss")
if not subject:
    st.error("Login provider did not return a stable user ID.")
    st.stop()
owner_id = f"{issuer or 'oidc'}:{subject}"
prefix = hashlib.sha256(owner_id.encode()).hexdigest() + ":"

def owns(tid):
    return isinstance(tid, str) and tid.startswith(prefix)

if st.session_state.get("owner_id") != owner_id:
    st.session_state.clear()
    st.session_state["owner_id"] = owner_id

if not owns(st.session_state.get("thread_id")):
    saved = list_threads(owner_id)
    st.session_state["thread_id"] = saved[0][0] if saved else new_thread_id(owner_id)
st.session_state.setdefault("pending", None)


def new_chat():
    st.session_state["thread_id"] = new_thread_id(owner_id)
    st.session_state["pending"] = None


def open_chat(thread_id):
    if not owns(thread_id):
        return
    st.session_state["thread_id"] = thread_id
    st.session_state["pending"] = None


def save_title(thread_id):
    if not owns(thread_id):
        return
    rename_thread(thread_id, st.session_state[f"rename-{thread_id}"])


def remove_chat(thread_id):
    if not owns(thread_id):
        return
    delete_thread(thread_id)
    if thread_id == st.session_state["thread_id"]:
        new_chat()


thread_id = st.session_state["thread_id"]
if not owns(thread_id):
    st.stop()

# ================================= Sidebar =================================
with st.sidebar:
    st.title("⚛️ Tarka AI")
    st.button("Sign out", on_click=st.logout)
    st.button("New chat", icon=":material/add:", on_click=new_chat, use_container_width=True)
    search = st.text_input(
        "Search chats", placeholder="Search chats", label_visibility="collapsed"
    )
    st.caption("Recents")

    threads = [t for t in list_threads(owner_id) if search.lower() in t[1].lower()]
    if not threads:
        st.caption("No chats found." if search else "Your chats will appear here.")

    for tid, title in threads:
        row, menu = st.columns([5, 1], vertical_alignment="center")
        # Escape Markdown so titles show exactly as written.
        label = "".join("\\" + c if c in "\\`*_[]#<>$:~" else c for c in title)
        if tid == thread_id:
            label = f"**{label}**"
        row.button(label, key=f"open-{tid}", type="tertiary", on_click=open_chat, args=(tid,))
        with menu.popover("", icon=":material/more_horiz:"):
            st.text_input(
                "Rename", value=title, key=f"rename-{tid}", on_change=save_title, args=(tid,)
            )
            st.button(
                "Delete", key=f"delete-{tid}", icon=":material/delete:",
                on_click=remove_chat, args=(tid,),
            )


# ================================= Helpers =================================
def render_history(messages):
    """Show user and assistant text; tool messages stay hidden."""
    reply = []

    def flush():
        if reply:
            with st.chat_message("assistant", avatar="⚛️"):
                st.markdown("\n\n".join(reply))
            reply.clear()

    for message in messages:
        if isinstance(message, HumanMessage):
            flush()
            with st.chat_message("user"):
                st.markdown(message.content)
        elif isinstance(message, AIMessage) and message.content:
            reply.append(message.content)
    flush()


def index_files(files):
    for file in files:
        try:
            with st.spinner(f"Indexing {file.name}…"):
                ingest_pdf(file.getvalue(), thread_id=thread_id, filename=file.name)
        except Exception as e:
            st.error(f"Could not read {file.name}.")
            return False
    return True


def stream_reply(text):
    config = {
        "configurable": {"thread_id": thread_id},
        "metadata": {"thread_id": thread_id},
        "run_name": "chat_turn",
    }
    status = None
    last_id = None
    for chunk, _ in chatbot.stream(
        {"messages": [HumanMessage(content=text)]}, config=config, stream_mode="messages"
    ):
        if isinstance(chunk, ToolMessage):
            label = f"Used `{chunk.name}`"
            if status is None:
                status = st.status(label, state="complete")
            else:
                status.update(label=label)
        elif isinstance(chunk, AIMessage) and chunk.content:
            if last_id and chunk.id != last_id:
                yield "\n\n"
            last_id = chunk.id
            yield chunk.content


def prompt_box():
    return st.chat_input(
        "How can I help you today?", accept_file=True, file_type=["pdf"], key="prompt"
    )


def show_document():
    doc = thread_document_metadata(thread_id)
    if doc:
        st.caption(f"📄 {doc['filename']} · {doc['documents']} pages")


# =============================== Main layout ===============================
history = load_messages(thread_id)
pending = st.session_state["pending"]

if not history and not pending:
    # New chat: greeting with the input box in the middle of the page.
    hour = datetime.now().hour
    part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
    st.markdown(f'<div class="greeting">⚛️ Good {part}</div>', unsafe_allow_html=True)
    with st.container():
        submission = prompt_box()
    show_document()
    if submission:
        if index_files(submission.files):
            if submission.text.strip():
                st.session_state["pending"] = submission.text
            st.rerun()
else:
    render_history(history)
    submission = prompt_box()  # pinned to the bottom
    text = pending
    st.session_state["pending"] = None
    if submission and index_files(submission.files):
        text = submission.text.strip()

    if text:
        with st.chat_message("user"):
            st.markdown(text)
        with st.chat_message("assistant", avatar="⚛️"):
            try:
                with st.spinner("Thinking…"):
                    touch_thread(thread_id, text)
                st.write_stream(stream_reply(text))
            except Exception as e:
                st.error("Something went wrong. Please try again or check the server logs.")
                st.stop()
        st.rerun()  # refresh the sidebar title and order

    show_document()

