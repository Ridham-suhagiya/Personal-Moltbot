import os
import logging
import json
import time
import firebase_admin
from firebase_admin import credentials, db
from dotenv import load_dotenv
from src.agent import PersonalAgent

# Load Environment from .env file
load_dotenv()

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
CREDENTIALS_FILE = "firebase_credentials.json"
DATABASE_URL = "https://ridham-suhagiya-personal-bot-default-rtdb.firebaseio.com/" # Placeholder - needs to be dynamic or set in env? 
# Actually, the user needs to provide the DB URL or I can try to extract it from credentials if possible (auth doesn't have it).
# PROMPTING USER FOR DB URL IS BETTER, OR I CAN READ PROJECT ID AND GUESS.
# For now, I'll put a placeholder and ask the user or try to find it.
# Wait, the user just created the project. The DB URL is usually https://<project-id>-default-rtdb.firebaseio.com/

# Let's try to load the Project ID from the JSON to guess the URL
try:
    with open(CREDENTIALS_FILE) as f:
        creds_data = json.load(f)
        PROJECT_ID = creds_data.get("project_id")
        # Standard URL for default database often matches project ID, but region matters.
        # It's safer to ask or use an env var. I will guess first.
        DATABASE_URL = f"https://{PROJECT_ID}-default-rtdb.firebaseio.com/" 
except Exception as e:
    logger.error(f"Failed to read credentials file: {e}")
    exit(1)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    logger.error("GEMINI_API_KEY not found.")
    exit(1)


# Initialize Agent
agent = PersonalAgent(api_key=API_KEY)

def initialize_firebase():
    try:
        cred = credentials.Certificate(CREDENTIALS_FILE)
        firebase_admin.initialize_app(cred, {
            'databaseURL': DATABASE_URL
        })
        logger.info(f"Connected to Firebase: {DATABASE_URL}")
    except Exception as e:
        logger.error(f"Failed to connect to Firebase: {e}")
        exit(1)

def listen_for_messages():
    """
    Listens for new messages in /messages/inbox
    Authentication is handled by the Admin SDK (Service Account).
    """
    initialize_firebase()
    ref = db.reference('messages/inbox')
    
    logger.info("Listening for messages... (Synchronous Polling mode)")
    
    while True:
        try:
            # Fetch all messages
            snapshot = ref.get()
            
            if snapshot:
                for msg_id, msg_data in snapshot.items():
                    if not isinstance(msg_data, dict):
                        logger.warning(f"Skipping malformed message {msg_id}: Expected dict, got {type(msg_data)}: {msg_data}")
                        continue
                        
                    if msg_data.get("status") == "pending":
                        user_id = msg_data.get("user_id", "Unknown")
                        text = msg_data.get("text", "")
                        
                        logger.info(f"Processing message {msg_id} from {user_id}: {text}")
                        
                        # Mark as processing
                        ref.child(msg_id).update({"status": "processing"})
                        
                        # Ask Agent
                        response_text = "Error processing"
                        try:
                            # Synchronous call
                            response_text = agent.send_message(user_id, text)
                        except Exception as e:
                            logger.error(f"Agent Error: {e}")
                            response_text = f"I encountered an error: {e}"
                        
                        # Write Response
                        ref.child(msg_id).update({
                            "status": "responded",
                            "response": response_text,
                            "responded_at": time.time()
                        })
                        
                        logger.info(f"Replied: {response_text}")
            
            time.sleep(1) # Poll every second
            
        except KeyboardInterrupt:
            logger.info("Stopped by user.")
            break
        except Exception as e:
            logger.error(f"Polling loop error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    listen_for_messages()
