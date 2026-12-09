const express = require("express");
const axios = require("axios");
const app = express();
app.use(express.json());

const VERIFY_TOKEN = process.env.VERIFY_TOKEN;
const WHATSAPP_TOKEN = process.env.WHATSAPP_TOKEN;
const PHONE_NUMBER_ID = process.env.PHONE_NUMBER_ID;
const GEMINI_KEY = process.env.GEMINI_KEY;
const SHEET_URL = process.env.SHEET_URL;

// Sheet থেকে ডাটা আনা
async function getSheetData() {
  try {
    let url = SHEET_URL;
    // Google Sheet লিংক থেকে ID বের করে CSV বানানো
    const match = SHEET_URL.match(/\/d\/([^\/]+)/);
    if (match) {
      url = `https://docs.google.com/spreadsheets/d/${match[1]}/export?format=csv`;
    }
    const res = await axios.get(url);
    return res.data;
  } catch (e) {
    console.log("Sheet Error:", e.message);
    return "";
  }
}

// Gemini দিয়ে রিপ্লাই বানানো
async function askGemini(userMsg, sheetData) {
  const prompt = `তুমি Future IT এর দোকানের সহকারী। বাংলায় সুন্দর করে, ছোট করে উত্তর দাও।

দোকানের প্রোডাক্ট লিস্ট (Sheet থেকে):
${sheetData}

কাস্টমারের মেসেজ: ${userMsg}

নিয়ম:
- Sheet এ থাকলে দাম আর Details থেকে উত্তর দাও
- Sheet এ না থাকলে বলো দোকানে যোগাযোগ করতে
- দাম না জানলে বানিয়ে বলো না`;

  const res = await axios.post(
    `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${GEMINI_KEY}`,
    { contents: [{ parts: [{ text: prompt }] }] }
  );
  return res.data.candidates[0].content.parts[0].text;
}

// Webhook Verify
app.get("/webhook", (req, res) => {
  if (req.query["hub.verify_token"] === VERIFY_TOKEN) {
    res.send(req.query["hub.challenge"]);
  } else {
    res.sendStatus(403);
  }
});

// মেসেজ আসলে
app.post("/webhook", async (req, res) => {
  res.sendStatus(200);
  try {
    const msg = req.body.entry?.[0]?.changes?.[0]?.value?.messages?.[0];
    if (!msg) return;
    const from = msg.from;
    const text = msg.text?.body || "";
    console.log("User:", text);

    const sheetData = await getSheetData();
    const reply = await askGemini(text, sheetData);

    await axios.post(
      `https://graph.facebook.com/v18.0/${PHONE_NUMBER_ID}/messages`,
      {
        messaging_product: "whatsapp",
        to: from,
        text: { body: reply },
      },
      { headers: { Authorization: `Bearer ${WHATSAPP_TOKEN}` } }
    );
    console.log("Reply sent");
  } catch (e) {
    console.log("Error:", e.response?.data || e.message);
  }
});

app.get("/", (req, res) => res.send("Bot Running"));
app.listen(process.env.PORT || 10000, () => console.log("Server running"));
