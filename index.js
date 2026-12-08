const express = require('express');
const axios = require('axios');
const { GoogleGenerativeAI } = require('@google/generative-ai');
const app = express();
app.use(express.json());

const genAI = new GoogleGenerativeAI(process.env.GEMINI_KEY);
const model = genAI.getGenerativeModel({ model: "gemini-1.5-flash" });

const VERIFY_TOKEN = process.env.VERIFY_TOKEN || "future123";
const WHATSAPP_TOKEN = process.env.WHATSAPP_TOKEN;
const PHONE_NUMBER_ID = process.env.PHONE_NUMBER_ID;
const SHEET_ID = "1N4rZVw4hQVJ9y2HqWz8gqJdXyO9Qm4V3GvFfG3D2s";
const SHEET_URL = `https://docs.google.com/spreadsheets/d/${SHEET_ID}/gviz/tq?tqx=out:json`;

async function sendWhatsApp(to, text) {
  await axios.post(`https://graph.facebook.com/v21.0/${PHONE_NUMBER_ID}/messages`, {
    messaging_product: "whatsapp",
    to: to,
    type: "text",
    text: { body: text }
  }, { headers: { Authorization: `Bearer ${WHATSAPP_TOKEN}` } });
}

// 1. Verify - Meta jokhon check korbe
app.get('/webhook', (req, res) => {
  const mode = req.query['hub.mode'];
  const token = req.query['hub.verify_token'];
  const challenge = req.query['hub.challenge'];
  if (mode === 'subscribe' && token === VERIFY_TOKEN) {
    console.log('WEBHOOK VERIFIED');
    res.status(200).send(challenge);
  } else {
    res.sendStatus(403);
  }
});

// 2. Message ashle
app.post('/webhook', async (req, res) => {
  try {
    const entry = req.body.entry?.[0]?.changes?.[0]?.value;
    const msg = entry?.messages?.[0];
    if (!msg || !msg.text) return res.sendStatus(200);
    const from = msg.from;
    const text = msg.text.body;
    console.log('User:', text);

    const prompt = `Tumi Future IT, Maulvibazar er WhatsApp assistant. Tumi Sylheti/Bangla te kotha bolo, friendly. User bolche: ${text}. Course, admission, computer shikha niye help koro. Short reply dao.`;
    const result = await model.generateContent(prompt);
    const reply = result.response.text();
    await sendWhatsApp(from, reply);
    res.sendStatus(200);
  } catch (e) {
    console.log('Error:', e.message);
    res.sendStatus(200);
  }
});

app.get('/', (req, res) => res.send('Future IT Bot Live'));
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log('Server running on ' + PORT));
