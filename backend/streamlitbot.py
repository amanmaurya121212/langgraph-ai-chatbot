import streamlit  as st
from chatbot import workflow,retrieve_all_threads,delete_thread_from_sqlite
import uuid
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import time
# --------------------------utility functions ------------------
def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state["thread_id"]=thread_id
    add_threads(st.session_state["thread_id"])
    st.session_state["message_history"]=[]

def add_threads(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

def load_conversation(thread_id):
    state = workflow.get_state(config={"configurable": {"thread_id": thread_id}})
    return state.values.get("messages", [])

def insert_text(text):
    st.session_state["chat_input"] = text
 
def title_for_empty(msg):
    if msg==[]:
        st.markdown("<h1 style='text-align: center;'>What can I help with </h1>", unsafe_allow_html=True)
        



def add_title(thread_id):
    msg=load_conversation(thread_id)
    if not msg:
        return str(thread_id)[:7]
   
    result=msg[0].content
      

    return result[:7]

# ----------------------session setup------------------
if "message_history" not in st.session_state:
    st.session_state["message_history"]=[]

if "thread_id" not in st.session_state:
    st.session_state["thread_id"]=generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"]=retrieve_all_threads()
    add_threads(st.session_state["thread_id"])

if "titles" not in st.session_state:
    st.session_state["titles"] = {str(t): add_title(t) for t in st.session_state["chat_threads"]}
    # st.session_state["titles"]=

# ---------------- Sidebar ---------------- #
st.sidebar.title("💬 LangGraph Chat Bot")
if st.sidebar.button("➕ New Chat"):
    st.balloons()
    reset_chat()

st.sidebar.header("📂 My Conversations")
# for thread_id in st.session_state["chat_threads"]:




with st.sidebar:
    col1,col2=st.sidebar.columns([3,1])
for thread_id in st.session_state["chat_threads"]:
    with col1:
        if st.button(st.session_state["titles"].get(thread_id, add_title(thread_id)),key=f"title-{thread_id}"):
            st.session_state["thread_id"] = thread_id
            messages = load_conversation(thread_id)
            temp_messages = []
            for message in messages:
                role = "user" if isinstance(message, HumanMessage) else "assistant"
                temp_messages.append({"role": role, "content": message.content})
            st.session_state["message_history"] = temp_messages
# for thread_id in st.session_state["chat_threads"]:
    with col2:
        if st.button("⛔",key=str(thread_id)):
            delete_thread_from_sqlite(thread_id)
            st.session_state["chat_threads"].remove(thread_id)
            st.rerun()

        # print(messages)

# print(st.session_state["message_history"]
user_input= st.chat_input("Type here", key="chat_input",)
# assistant_reply=""
# -------------------main ui----------------

for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        if isinstance(message["content"], dict):
            continue

    # with st.chat_message(message["role"]):
        st.markdown(str(message["content"]))
        # st.markdown(message["content"])

title_for_empty(st.session_state["message_history"])

if user_input:
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {"configurable": {"thread_id": st.session_state["thread_id"]}}

    # with st.chat_message("assistant"):
    #     placeholder = st.empty()
    #     full_response = ""
    with st.chat_message("assistant"):
        full_response = ""

        def ai_only_stream():
            global full_response
            for chunk, meta in workflow.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            ):
                if isinstance(chunk, AIMessage):
                    full_response += chunk.content
                    yield chunk.content  # show progressively in UI

        ai_message = st.write_stream(ai_only_stream)

    # ✅ append the final text, not placeholder
    st.session_state["message_history"].append(
        {"role": "assistant", "content": full_response}
    )

# st.rerun()