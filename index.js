const express = require('express');
const axios = require('axios');
const { GoogleGenerativeAI } = require('@google/generative-ai');
const app = express();
app.use(express.json());
const SHEET_ID = "17pFrdTYVWwK2luixoO9X3U_Dm1wam6L8";
const SHEET_URL = `https://docs.google.com/spreadsheets/d/${SHEET_ID}/gviz/tq?tqx=out:csv`;
async function getSheetData(){
  try{
    const res = await axios.get(SHEET_URL);
    return res.data;
  }catch(e){ return "Sheet পাওয়া যায় নাই"; }
}
app.post('/webhook', async (req,res)=>{
  const userMsg = req.body.message || "";
  const sheetData = await getSheetData();
  const genAI = new GoogleGenerativeAI(process.env.GEMINI_KEY);
  const model = genAI.getGenerativeModel({model:"gemini-1.5-flash"});
  const prompt = `তুমি Future IT, Maulvibazar এর দোকানের কর্মচারী। সিলেটি বাংলায় কথা বলো। নিচের Sheet এর দাম দিয়েই উত্তর দাও, নিজে দাম বানাইও না। Sheet Data:\n${sheetData}\n\nকাস্টমার: ${userMsg}`;
  const result = await model.generateContent(prompt);
  res.json({reply: result.response.text()});
});
app.get('/', (req,res)=> res.send('Future IT Bot Running'));
app.listen(process.env.PORT || 3000);
