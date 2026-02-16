import os
import logging
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from dotenv import load_dotenv
from src.agent import PersonalAgent

# Load Environment from .env file
load_dotenv()

# Configuration
API_KEY = os.getenv("GEMINI_API_KEY")

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialize App & Agent
app = FastAPI(title="Personal Bot API")

if not API_KEY:
    logger.error("GEMINI_API_KEY not found.")
    exit(1)

agent = PersonalAgent(api_key=API_KEY)

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str

@app.get("/")
def read_root():
    return {"status": "running", "bot": "Personal Assistant"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a message to the agent and get a response.
    """
    try:
        logger.info(f"API Request from {request.user_id}: {request.message}")
        response_text = await agent.send_message(request.user_id, request.message)
        return ChatResponse(response=response_text)
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
