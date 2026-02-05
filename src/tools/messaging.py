import os
import json
import logging
import httpx

logger = logging.getLogger(__name__)

CONTACTS_FILE = "data/telegram_contacts.json"

def _load_contacts():
    if os.path.exists(CONTACTS_FILE):
        try:
            with open(CONTACTS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def _save_contacts(contacts):
    with open(CONTACTS_FILE, 'w') as f:
        json.dump(contacts, f, indent=2)

def save_contact(name: str, chat_id: str) -> str:
    """
    Saves a contact mapping (Name -> Telegram Chat ID).
    Use this when the user tells you "ID 12345 is John".
    """
    contacts = _load_contacts()
    contacts[name.lower()] = str(chat_id)
    _save_contacts(contacts)
    return f"Saved contact: {name} -> {chat_id}"

def list_saved_contacts() -> str:
    """Lists all saved Telegram contacts and their IDs."""
    contacts = _load_contacts()
    if not contacts:
        return "No contacts saved."
    return "\n".join([f"{k}: {v}" for k, v in contacts.items()])

def send_telegram_message(name: str, message: str) -> str:
    """
    Sends a message to a saved contact.
    The 'name' must be previously saved using save_contact.
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        return "Error: TELEGRAM_BOT_TOKEN not found."

    contacts = _load_contacts()
    chat_id = contacts.get(name.lower())
    
    if not chat_id:
        return f"Error: Contact '{name}' not found. Please use save_contact tool first."

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    
    try:
        # Using httpx synchronous for simplicity in tool
        resp = httpx.post(url, json=payload)
        if resp.status_code == 200:
            return f"Message sent to {name}."
        else:
            return f"Failed to send: {resp.text}"
    except Exception as e:
        return f"Error sending message: {e}"
