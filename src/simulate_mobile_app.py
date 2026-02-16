import firebase_admin
from firebase_admin import credentials, db
import json
import time

# Configuration
CREDENTIALS_FILE = "firebase_credentials.json"

# Load Project ID to guess DB URL (Logic replicated from listener)
try:
    with open(CREDENTIALS_FILE) as f:
        creds_data = json.load(f)
        PROJECT_ID = creds_data.get("project_id")
        DATABASE_URL = f"https://{PROJECT_ID}-default-rtdb.firebaseio.com/"
except Exception as e:
    print(f"Error reading credentials: {e}")
    exit(1)

def main():
    # Initialize connection
    cred = credentials.Certificate(CREDENTIALS_FILE)
    firebase_admin.initialize_app(cred, {
        'databaseURL': DATABASE_URL
    })

    print(f"Connected to {DATABASE_URL}")
    print("Simulating Mobile App...")

    while True:
        user_input = input("\nYou (Mobile): ")
        if user_input.lower() in ['exit', 'quit']:
            break
            
        # Push message to inbox
        ref = db.reference('messages/inbox')
        new_msg_ref = ref.push()
        msg_id = new_msg_ref.key
        
        message_data = {
            "user_id": "mobile_user_1",
            "text": user_input,
            "status": "pending",
            "timestamp": time.time()
        }
        
        new_msg_ref.set(message_data)
        print(f" -> Sent to cloud (ID: {msg_id})")
        
        # Wait for reply (Simulating app listening)
        print(" -> Waiting for Mac to reply...", end="", flush=True)
        
        for _ in range(30): # Wait up to 30 seconds
            updated_msg = new_msg_ref.get()
            if updated_msg.get("status") == "responded":
                print(f"\nMac (Agent): {updated_msg.get('response')}")
                break
            time.sleep(1)
            print(".", end="", flush=True)

if __name__ == "__main__":
    main()
