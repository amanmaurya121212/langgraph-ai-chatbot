from langgraph.graph import StateGraph,START,END
from typing import TypedDict ,Annotated,Optional
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.prebuilt import ToolNode ,tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.tools import tool
import sqlite3
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# from mcp import stdio_client

# client = stdio_client.StdioClient("python", "your_mcp_server.py")


# import asyncio
# async def connect_mcp():
#     client = stdio_client("python", "productivity_server.py")
#     await client.connect()
#     return client

# mcp_client = asyncio.run(connect_mcp())




class mystate(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]
    # name: Annotated[Optional[str],"extract user(human) name from given query if availble"]
    # age:Annotated[Optional[int],"extract age from given query or repaly if availble"]
    # like:Annotated[Optional[str],"extract like things from given query or replay if availble"]
    # hi: Annotated[list[BaseMessage],add_messages]

class user_info(TypedDict):
        name: Annotated[Optional[str],"extract user(human) name from given query if availble"]
        age:Annotated[Optional[int],"extract age from given query or repaly if availble"]
        like:Annotated[Optional[str],"extract like things from given query or replay if availble"]

# Load the Google Generative AI key from the environment (see .env.example).
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key, "
        "or export GOOGLE_API_KEY in your environment."
    )
# Create the model
llm = ChatGoogleGenerativeAI(
    #model="gemini-1.5-flash",
    # model="models/gemini-1.5-flash-latest",
    model="gemini-2.5-flash",

          # Free tier model
    google_api_key=API_KEY,
    temperature=0.7             # Creativity level
)
# Send a prompt
# response = llm.invoke([
#     HumanMessage(content="what is  sum of 5 and 19.")
# ])
# print(response.content)

# ***********************  Tools **********************************
search_tool=DuckDuckGoSearchRun(region="us-en")

@tool
def calculator(first_num: float, sec_num: float, operation: str) -> dict:
    """Perform basic arithmetic operations on two numbers.
       Supported operations: add, substract, multi, div.
    """
    try:
        if operation == "add":
            result = first_num + sec_num
        elif operation == "substract":
            result = first_num - sec_num
        elif operation == "multi":
            result = first_num * sec_num
        elif operation == "div":
            if sec_num == 0:
                return {"error": "division by zero is not allowed"}
            result = first_num / sec_num
        else:
            return {"error": f"operation '{operation}' is not supported"}
        return {
            "first_num": first_num,
            "sec_num": sec_num,
            "operation": operation,
            "result": result
        }
    except Exception as e:
        return {"error": str(e)}

from langchain.tools import tool

# @tool
# def add_task(title: str, priority: str = "medium", category: str = "general") -> dict:
#     """Add a task using local MCP Productivity server."""
#     result = asyncio.run(mcp_client.call_tool("add_task", {
#         "title": title,
#         "priority": priority,
#         "category": category
#     }))
#     return result


tools=[search_tool,calculator]#,add_task]
llm_with_tools=llm.bind_tools(tools)   


conn=sqlite3.connect(database="chatbot2.db",check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)
graph=StateGraph(mystate)
# llm=model()
def mess(state:mystate):
    """LLM that may just answer or call a tool """
    input=state["messages"]
    # a="hello Aman nknkzkc jlkzjcch chxzkx  vvkc c hj  c xx  jhf jhfahkjashfhfiuehf hf fuish jhjk fhf "
    # state["hi"]=a
    response =llm_with_tools.invoke(input)
    # always return as a list of messages for add_messages to append
    if isinstance(response, BaseMessage):
        return {"messages": [response]}
    elif isinstance(response, list):
        return {"messages": response}
    else:
        # fallback: wrap in an AIMessage
        return {"messages": [AIMessage(content=str(response))]}
tool_node=ToolNode(tools)
# add node
graph.add_node("messages",mess)
# graph.add_node("extract",extractinfo)
graph.add_node("tools",tool_node)
# add edge
graph.add_edge(START,"messages")
# graph.add_edge("messages","extract")
graph.add_conditional_edges("messages",tools_condition)

graph.add_edge("tools","messages")
graph.add_edge("messages",END)
# compile
workflow=graph.compile(checkpointer=checkpointer)
def retrieve_all_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config["configurable"]["thread_id"])
    return (list(all_threads))

# def delete_thread(thread_id):
#     # This removes all checkpoints related to a thread
#     checkpointer.delete(
#         configurable={"thread_id": thread_id}
#     )

# def delete_all_threads():
#     for checkpoint in checkpointer.list(None):
#         thread_id = checkpoint.config["configurable"]["thread_id"]
#         checkpointer.delete(configurable={"thread_id": thread_id}) 


# In delete_functions.py


def delete_thread_from_sqlite(thread_id, db_path="chatbot2.db"):
    """
    Deletes all checkpoints for a given thread_id from your SQLite database.
    """
    thread_id=str(thread_id)
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"SQLite database file not found at: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM checkpoints WHERE thread_id = ?",
        (thread_id,)
    )

    conn.commit()
    conn.close()

    print(f"✅ Thread '{thread_id}' deleted from database.")




def load_conversation(thread_id):
    state = workflow.get_state(config={"configurable": {"thread_id": thread_id}})
    return state.values.get("messages", [])

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "a2a22n11"}}

    # a = workflow.invoke(
    #     {"messages": [HumanMessage(content="Use productivity tool to add my tasks for study math for 2 hour.")]},
    #     config=config
    # )
    # print(a["messages"][-1].content)
    # print(dict(mystate))

    # print(workflow.get_state(config=config).values)
    # print("AI ANSWER : ")

    # ----------------backend-------------
    # thread_id="1"
    # while True:
    #     user_input=input("JUST ASK : ")
    #     if user_input.strip().lower() in ['stop','quit',"bye"]:
    #         break
    #     else:
    #         config={"configurable":{"thread_id":thread_id}}
    #         output=workflow.invoke({"hi":user_input},config=config)
    #         final= output["hi"]
    #         print(f". AI BOT : {final}")
    pass


