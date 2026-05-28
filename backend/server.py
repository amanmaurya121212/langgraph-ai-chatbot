from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from chatbot import workflow, retrieve_all_threads, delete_thread_from_sqlite, load_conversation
import uuid

# chatbot.py didn't have generate_thread_id exported, so let's use uuid here
def generate_thread_id():
    return str(uuid.uuid4())

app = FastAPI(title="LangGraph Chatbot API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev, allow all. stricter for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class Thread(BaseModel):
    thread_id: str
    title: str

@app.get("/threads", response_model=List[Thread])
async def get_threads():
    thread_ids = retrieve_all_threads()
    threads = []
    for tid in thread_ids:
        # Simple logic to get a title (first few chars of first message or ID)
        msgs = load_conversation(tid)
        title = str(tid)[:8]
        if msgs and len(msgs) > 0:
            content = msgs[0].content
            if isinstance(content, str):
                 title = content[:20] + "..."
        threads.append(Thread(thread_id=str(tid), title=title))
    return threads

@app.post("/threads")
async def create_thread():
    new_id = generate_thread_id()
    return {"thread_id": new_id}

@app.delete("/threads/{thread_id}")
async def delete_thread(thread_id: str):
    try:
        delete_thread_from_sqlite(thread_id)
        return {"status": "success", "message": f"Thread {thread_id} deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/{thread_id}")
async def get_history(thread_id: str):
    messages = load_conversation(thread_id)
    history = []
    for msg in messages:
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        content = msg.content
        if isinstance(content, str):
            history.append({"role": role, "content": content})
    return history

@app.post("/chat")
async def chat(request: ChatRequest):
    config = {"configurable": {"thread_id": request.thread_id}}
    
    # Run the workflow
    # We can use stream or invoke. For simplicity in this endpoint, let's use invoke 
    # but ideally we'd want StreamingResponse for a premium feel.
    # Let's try to return the full response first.
    
    try:
        response = workflow.invoke(
            {"messages": [HumanMessage(content=request.message)]},
            config=config
        )
        
        # Extract the last AI message
        last_msg = response["messages"][-1]
        return {"response": last_msg.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
