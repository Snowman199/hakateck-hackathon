from fastapi import FastAPI, Request, Response
import uvicorn
import requests
import json
from app import run_hakatech_agent  # This imports your RTX 3070 / Ollama logic

app = FastAPI()

# --- 1. YOUR CREDENTIALS ---
VERIFY_TOKEN = "HAKATECH_SECRET_2026"
ACCESS_TOKEN = "EAAOHOZA6PpZAcBRUYpp0ZBlxzEbJLOf5Bf9FTZCwKnTzlvLKFmvpBoF0xiEKAHaeZBKWHcXBvmaHHRoRiPGf61yJb79tBPI9kayVE6inNpUmYyxmCHsZBNNhkArVphUjDkuHJm2x8bUnKl58sy3tDsrNVZCZA25qMU0mScXdKkif908CHiH7x6a15NCOzqQ5T80KFCd6GlJMnxJjCvAQIlpAYImtcimcEX8QuALh3IcZAKZAvcT88lzlXFvpTLSkqMZCxuAIiDQZAOnZB6suM1Xdz3yZAsbEZBJdMZA706CkTPi6al8ZD"
PHONE_NUMBER_ID = "1187611071092496"

# --- 2. THE SENDER FUNCTION ---
def send_whatsapp_message(to_phone, text):
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    } 
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {"body": text}
    }
    try:
        response = requests.post(url, headers=headers, json=payload)
        print(f"📡 WhatsApp API Response: {response.status_code}")
    except Exception as e:
        print(f"❌ Error sending message: {e}")

# --- 3. THE VERIFICATION (GET) ---
@app.get("/webhook")
async def verify(request: Request):
    params = request.query_params
    if params.get("hub.verify_token") == VERIFY_TOKEN:
        print("✅ Meta Verified Successfully!")
        return Response(content=params.get("hub.challenge"), media_type="text/plain")
    return Response(content="Invalid token", status_code=403)

# --- 4. THE MESSAGE HANDLER (POST) ---
@app.post("/webhook")
async def handle_message(request: Request):
    data = await request.json()
    
    # This checks if the incoming data is a WhatsApp message
    try:
        if "messages" in data["entry"][0]["changes"][0]["value"]:
            message_obj = data["entry"][0]["changes"][0]["value"]["messages"][0]
            user_text = message_obj["text"]["body"]
            user_phone = message_obj["from"]
            
            print(f"📩 New Message from {user_phone}: {user_text}")

            # 🧠 Trigger the RTX 3070 + Ollama + Firebase
            ai_response = run_hakatech_agent(user_text)
            
            print(f"🤖 AI Response: {ai_response}")

            # 📤 Send the reply back to the user
            send_whatsapp_message(user_phone, ai_response)
            
    except Exception as e:
        # This catches "pings" from Meta that aren't actual messages
        pass

    return {"status": "success"}

if __name__ == "__main__":
    # Note: host 0.0.0.0 allows ngrok to see the app
    uvicorn.run(app, host="0.0.0.0", port=8000)