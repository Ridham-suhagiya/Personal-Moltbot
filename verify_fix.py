
import firebase_admin
from firebase_admin import credentials, db
import time
import sys

# Initialize Firebase (Admin SDK)
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase_credentials.json")
    firebase_admin.initialize_app(cred, {
        'databaseURL': "https://userapplication-70287-default-rtdb.firebaseio.com/" 
    })

test_questions = [
    "Hello bot, are you working?",
    "What is the capital of France?",
    "Calculate 2 + 2",
    "Tell me a short joke",
    "Final check: Status?"
]

def send_and_wait(question, index):
    print(f"[{index}/5] Sending: '{question}'")
    ref = db.reference('messages/inbox')
    new_msg_ref = ref.push()
    
    new_msg_ref.set({
        "user_id": "verify_fix_user",
        "text": question,
        "timestamp": time.time(),
        "status": "pending"
    })
    
    # Wait for reply
    for _ in range(30): # Wait up to 30 seconds
        time.sleep(1)
        data = new_msg_ref.get()
        if data.get("status") == "responded":
            reply = data.get("response")
            print(f"[{index}/5] Reply: '{reply}'")
            if "encountered an error" in reply:
                print("❌ FAILED: Error response received.")
                return False
            print("✅ SUCCESS")
            return True
            
    print("❌ FAILED: Timeout waiting for reply.")
    return False

print("Starting 5-Question Verification Loop...")
failures = 0
for i, q in enumerate(test_questions, 1):
    if not send_and_wait(q, i):
        failures += 1
    time.sleep(2) # Brief pause between messages

if failures == 0:
    print("\n🎉 ALL 5 TESTS PASSED! System is stable.")
    sys.exit(0)
else:
    print(f"\n⚠️ {failures} TESTS FAILED.")
    sys.exit(1)
