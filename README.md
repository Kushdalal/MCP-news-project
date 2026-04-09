# 📊 AI Market Intelligence Dashboard (MCP Server)

An AI-powered Market Intelligence Dashboard built using Streamlit and MCP (Model Context Protocol).  
This app provides real-time stock data, latest news, sentiment analysis, and multilingual support.

---

## 🚀 Features

### 📈 Stock Analysis
- Get real-time stock open price
- Supports Indian stocks (NSE/BSE)
- Smart company name → stock symbol detection

Example:
Input: mrf stock price  
Output: ₹133507 (Open Price)

---

### 📰 News Intelligence
Fetch latest news using Google News (SerpAPI):

- 📊 Stock Market News  
- 🧵 Textile Industry News  
- 🏢 Business News  
- 🌍 Global News  

---

### 🌐 Multilingual Support
Supports:
- English
- Hindi
- Gujarati
- Hinglish

Includes:
- Smart query translation
- Automatic translation fallback

---

### 💬 AI Chat Assistant
Ask queries like:
- mrf stock price
- textile industry news
- india business news

System will:
- Detect intent
- Fetch relevant data
- Analyze sentiment

---

### 📊 Sentiment Analysis
Uses TextBlob:

- 🟢 Positive  
- 🔴 Negative  
- 🟡 Neutral  

---

## 🧠 MCP Tools

- google_search → Fetch news  
- get_stock_data → Get stock price  
- analyze_sentiment → Sentiment analysis  
- textile_news → Textile news  

---

## 🛠️ Tech Stack

- Frontend: Streamlit  
- Backend: Python  

APIs:
- Yahoo Finance (yfinance)
- SerpAPI (Google News)
- Google Translate API (unofficial)

AI:
- TextBlob
- MCP (FastMCP)

---



## 🔐 Environment Variables

Create a .env file and add:

SERPAPI_API_KEY=your_api_key  

---

## ▶️ Run the App

streamlit run app.py  

---

## 🧪 Example Queries

- mrf stock price  
- reliance share price  
- textile industry news  
- global market news  
- india business news  

---

## 📂 Project Structure

app.py  
req.txt  
.env  
README.md  

---

## ⚡ Highlights

- Natural language stock queries  
- Multilingual news system  
- Smart symbol detection  
- MCP tool integration  
- Streamlit chatbot UI  

---

## ⚠️ Limitations

- Depends on external APIs  
- Translation API may fail sometimes  
- Stock data limited to Yahoo Finance  

---

## 🔮 Future Improvements

- Add charts (Plotly)  
- Portfolio tracking  
- Authentication system  
- Cloud deployment (GCP/AWS)  

---

## 👨‍💻 Author

Kush Dalal 