from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from chat import get_answer

app = FastAPI()

# Ye frontend ko server se baat karne deta hai
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Customer ka message is format mein aayega
class ChatRequest(BaseModel):
    message: str

# Ye hamara main endpoint hai
@app.post("/chat")
def chat(request: ChatRequest):
    answer = get_answer(request.message)
    return {"reply": answer}