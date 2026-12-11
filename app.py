import os, requests
from flask import Flask, request, jsonify

app = Flask(__name__)

VERIFY_TOKEN = "whatsapp123"
WHATSAPP_TOKEN = "EAGiprTOJkqwBTAl02ObkkgUoCwW5YZBejxJiJ1Uo0EHLZBrMAGYCG17lEaMXqRJH2MLMK5sjHreiBXu3MML4ZCHvh45NQpsIJLZALjkM4lQMZCdrfmnKRnoVAF5Wiq7ZAXYZCiFZAX21vdEBoUWb9OysamlpcShqXm6L4MtERjda3NjbjERooJhVnbt5aTFAMZCCpBkFLjvGjLS8fMZCTWndeP0iCokegbub59PWCgW22RZAtT5zE7HXaQtwumhu9NYDJzJRHZConiKrCjoSj8ZCmkV9R28uW"
PHONE_NUMBER_ID = "1550056474854082"
OPENROUTER_KEY = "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"

def ask_ai(user_msg):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "meta-llama/llama-3.1-8b-instruct:free",
        "messages": [{"role": "user", "content": user_msg}]
    }
    res = requests.post(url, headers=headers, json=data)
    print(res.json())
    try:
        return res.json()["choices"][0]["message"]["content"]
    except:
        return "ভাই একটু পরে আবার চেষ্টা করো"

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return request.args.get("hub.challenge")
        return "Invalid", 403
    data = request.get_json()
    try:
        msg = data["entry"][0]["changes"][0]["value"]["messages"][0]
        from_number = msg["from"]
        text = msg["text"]["body"]
        print(f"Message from {from_number}: {text}")
        reply = ask_ai(text)
        send_url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
        send_headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
        send_data = {"messaging_product": "whatsapp", "to": from_number, "text": {"body": reply}}
        requests.post(send_url, headers=send_headers, json=send_data)
    except Exception as e:
        print(f"Error: {e}")
    return jsonify({"status": "ok"})

@app.route("/")
def home():
    return "Bot is running"

if __name__ == "__main__":
    app.run(port=5000)
