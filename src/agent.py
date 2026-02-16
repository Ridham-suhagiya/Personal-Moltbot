import os
import json
import logging
import google.generativeai as genai
from google.generativeai.types import content_types
from collections import defaultdict
from pathlib import Path

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PersonalAgent:
    def __init__(self, api_key: str, history_dir: str = "data/history"):
        genai.configure(api_key=api_key)
        
        # Tools definitions
        from src.tools.coding import list_files, read_file, write_file, create_project, execute_shell
        from src.tools.contacts import get_mac_contacts
        from src.tools.calendar_ops import list_upcoming_events, create_event
        from src.tools.messaging import save_contact, list_saved_contacts, send_telegram_message
        
        self.tools = [
            list_files, read_file, write_file, create_project, execute_shell,
            get_mac_contacts,
            list_upcoming_events, create_event,
            save_contact, list_saved_contacts, send_telegram_message
        ]
        
        self.model = genai.GenerativeModel(
            'gemini-2.5-flash-lite',
            # tools=self.tools # Disabled temporarily due to invalid_grant (token expired)
        )
        logger.info(f"Initialized GenerativeModel with: gemini-2.5-flash-lite")
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self._chats = {} # In-memory cache of chat sessions

    def _load_history(self, user_id: str) -> list:
        """Loads chat history from local JSON file."""
        file_path = self.history_dir / f"{user_id}.json"
        if file_path.exists():
            try:
                with open(file_path, "r") as f:
                    history_data = json.load(f)
                    # For initial version, just returning empty. 
                    # Rehydrating history with tools can be tricky with current SDK.
                    # We will rely on new session for now or implement complex rehydration later.
                    return [] 
            except Exception as e:
                logger.error(f"Failed to load history for {user_id}: {e}")
        return []

    def _save_history(self, user_id: str, history: list):
        """Saves chat history to local JSON file."""
        file_path = self.history_dir / f"{user_id}.json"
        try:
             # Basic serialization for debug purposes (not full restore yet)
            serialized_history = [str(msg) for msg in history]
            with open(file_path, "w") as f:
                json.dump(serialized_history, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save history for {user_id}: {e}")

    def get_chat(self, user_id: str):
        """Retrieves or creates a chat session for the user."""
        if user_id not in self._chats:
             # Basic system instruction for the persona
            self._chats[user_id] = self.model.start_chat(
                history=[
                    {"role": "user", "parts": [f"System Info: My Chat ID is {user_id}. When I ask to save my contact, use this ID."]},
                    {"role": "model", "parts": ["Understood."]}
                ],
                enable_automatic_function_calling=True
            )
        return self._chats[user_id]

    def send_message(self, user_id: str, message_text: str):
        """Sends a message to the agent and gets a response."""
        chat = self.get_chat(user_id)
        try:
            response = chat.send_message(message_text)
            self._save_history(user_id, chat.history)
            
            # Check if response has text, otherwise fallback
            try:
                return response.text
            except Exception:
                # If tool execution happened but no final text was generated
                return "Action performed successfully."
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return "I encountered an error processing your request."
