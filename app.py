from flask import Flask, request
import requests

app = Flask(__name__)

# --- তোমার Token গুলা ---
WHATSAPP_TOKEN = "EAGiprTOJkqwBTAl02ObkkgUoCwW5YZBejxJiJ1Uo0EHLZBrMAGYCG17lEaMXqRJH2MLMK5sjHreiBXu3MML4ZCHvh45NQpsIJLZALjkM4lQMZCdrfmnKRnoVAF5Wiq7ZAXYZCiFZAX21vdEBoUWb9OysamlpcShqXm6L4MtERjda3NjbjERooJhVnbt5aTFAMZCCpBkFLjvGjLS8fMZCTWndeP0iCokegbub59PWCgW22RZAtT5zE7HXaQtwumhu9NYDJzJRHZConiKrCjoSj8ZCmkV9R28uW"
GROQ_API_KEY = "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"
VERIFY_TOKEN = "futureit123"
PHONE_NUMBER_ID = "1060611685761729"
# -------------------------

@app.route('/')
def home():
    return "FutureIT Bot is Running!"

@app.route('/webhook', methods=['GET'])
def verify():
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    if mode == 'subscribe' and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.get_json()
        entry = data['entry'][0]['changes'][0]['value']
        if 'messages' in entry:
            msg = entry['messages'][0]
            from_number = msg['from']
            text = msg['text']['body']
            print(f"Message from {from_number}: {text}")

            # Groq দিয়ে উত্তর বানাও
            gem_url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "You are FutureIT Bot, a helpful assistant. Reply in same language user used."},
                    {"role": "user", "content": text}
                ]
            }
            res = requests.post(gem_url, headers=headers, json=payload, timeout=30)
            reply = res.json()['choices'][0]['message']['content']

            # WhatsApp এ পাঠাও
            url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
            headers2 = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
            payload2 = {
                "messaging_product": "whatsapp",
                "to": from_number,
                "type": "text",
                "text": {"body": reply}
            }
            requests.post(url, headers=headers2, json=payload2)
        return "OK", 200
    except Exception as e:
        print(f"Error: {e}")
        return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
