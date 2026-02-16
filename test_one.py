
import firebase_admin
from firebase_admin import credentials, db
import time

# Initialize Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase_credentials.json")
    firebase_admin.initialize_app(cred, {
        'databaseURL': "https://userapplication-70287-default-rtdb.firebaseio.com/" 
    })

def send_test():
    ref = db.reference('messages/inbox')
    new_msg_ref = ref.push()
    
    print(f"Sending test message...")
    new_msg_ref.set({
        "user_id": "regression_tester",
        "text": "Status Check",
        "timestamp": time.time(),
        "status": "pending"
    })
    
    # Wait for reply
    for _ in range(20):
        time.sleep(1)
        data = new_msg_ref.get()
        if data.get("status") == "responded":
            print(f"Reply: {data.get('response')}")
            return
            
    print("Timeout waiting for reply.")

if __name__ == "__main__":
    send_test()
