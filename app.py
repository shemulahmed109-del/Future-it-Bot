import os, requests, csv, io
from flask import Flask, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

WHATSAPP_TOKEN = "EAGiprTOJkqwBTAl02ObkkgUoCwW5YZBejxJiJ1Uo0EHLZBrMAGYCG17lEaMXqRJH2MLMK5sjHreiBXu3MML4ZCHvh45NQpsIJLZALjkM4lQMZCdrfmnKRnoVAF5Wiq7ZAXYZCiFZAX21vdEBoUWb9OysamlpcShqXm6L4MtERjda3NjbjERooJhVnbt5aTFAMZCCpBkFLjvGjLS8fMZCTWndeP0iCokegbub59PWCgW22RZAtT5zE7HXaQtwumhu9NYDJzJRHZConiKrCjoSj8ZCmkV9R28uW"
PHONE_NUMBER_ID = "1550056474854082"
GEMINI_API_KEY = "AQ.Ab8RN6IUXtvJA1Ge_hwdipp8873Pz9CllOsRdlY5gGWaPPTmYA"
VERIFY_TOKEN = "futureit123"
SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/17pFrdTYVWwK2luixoO9X3U_Dm1wam6L8/export?format=csv"

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

def get_products():
    try:
        r = requests.get(SHEET_CSV_URL, timeout=10)
        reader = csv.DictReader(io.StringIO(r.text))
        data = ""
        for row in reader:
            data += f"- {row['Product Name']}: দাম {row['Price']} টাকা, বিস্তারিত: {row['Details']}\n"
        return data
    except:
        return "IMOU Camera: দাম 2700 টাকা, ১ বছর ওয়ারেন্টি"

def send_whatsapp(to, text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}}
    requests.post(url, headers=headers, json=payload)

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge")
    return "Error", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    try:
        msg = data['entry'][0]['changes'][0]['value']['messages'][0]
        user_text = msg['text']['body']
        sender = msg['from']
        products = get_products()
        prompt = f"তুমি FutureIT দোকানের দোকানদার। বাংলায়, ভাই বইলা কথা বলবা। তোমার মাল: {products} কাস্টমার: {user_text} Sheet এর দামই কইবা, আন্দাজে না।"
        reply = model.generate_content(prompt).text
        send_whatsapp(sender, reply)
    except Exception as e:
        print(e)
    return jsonify({"status": "ok"})

@app.route("/", methods=["GET"])
def home():
    return "FutureIT Bot Running"

if __name__ == "__main__":
    app.run(port=10000)
