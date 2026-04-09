# =========================
# AI Market Intelligence MCP Server (FINAL WITH LANGUAGE FIX)
# =========================

import streamlit as st
import os
import requests
import yfinance as yf
from textblob import TextBlob
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# =========================
# ENV
# =========================
load_dotenv()

mcp = FastMCP("Market Intelligence Server")

# =========================
# 🌍 LANGUAGE CONFIG
# =========================
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu",
    "Hinglish": "hi-en"
}

# =========================
# 🔥 NEW: QUERY FIX (IMPORTANT)
# =========================
def get_query_by_language(query, lang):
    if lang == "hi":
        return f"{query} हिंदी समाचार"
    elif lang == "gu":
        return f"{query} ગુજરાતી સમાચાર"
    elif lang == "hi-en":
        return f"{query} hinglish news india"
    return query

# =========================
# 🔥 NEW: TRANSLATION FALLBACK
# =========================
def translate_text(text, lang):
    try:
        if lang == "en":
            return text

        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "auto",
            "tl": lang if lang != "hi-en" else "hi",
            "dt": "t",
            "q": text
        }

        res = requests.get(url, params=params)
        data = res.json()

        translated = "".join([t[0] for t in data[0]])

        if lang == "hi-en":
            return translated + " (Hinglish)"

        return translated

    except:
        return text

# =========================
# 🔥 MANUAL STOCK MAP
# =========================
INDIAN_STOCK_MAP = {
    # Banking
    "hdfc": "HDFCBANK.NS",
    "hdfc bank": "HDFCBANK.NS",
    "icici": "ICICIBANK.NS",
    "icici bank": "ICICIBANK.NS",
    "sbi": "SBIN.NS",
    "state bank of india": "SBIN.NS",
    "axis bank": "AXISBANK.NS",
    "kotak": "KOTAKBANK.NS",
    "kotak bank": "KOTAKBANK.NS",
    "indusind bank": "INDUSINDBK.NS",

    # IT
    "tcs": "TCS.NS",
    "infosys": "INFY.NS",
    "wipro": "WIPRO.NS",
    "hcl": "HCLTECH.NS",
    "hcl tech": "HCLTECH.NS",
    "tech mahindra": "TECHM.NS",

    # Reliance / Energy
    "reliance": "RELIANCE.NS",
    "ongc": "ONGC.NS",
    "coal india": "COALINDIA.NS",
    "ntpc": "NTPC.NS",
    "power grid": "POWERGRID.NS",

    # FMCG
    "hul": "HINDUNILVR.NS",
    "hindustan unilever": "HINDUNILVR.NS",
    "itc": "ITC.NS",
    "nestle": "NESTLEIND.NS",
    "britannia": "BRITANNIA.NS",
    "dabur": "DABUR.NS",

    # Automobile
    "maruti": "MARUTI.NS",
    "maruti suzuki": "MARUTI.NS",
    "tata motors": "TATAMOTORS.NS",
    "mahindra": "M&M.NS",
    "mahindra and mahindra": "M&M.NS",
    "bajaj auto": "BAJAJ-AUTO.NS",
    "hero motocorp": "HEROMOTOCO.NS",

    # Pharma
    "sun pharma": "SUNPHARMA.NS",
    "dr reddy": "DRREDDY.NS",
    "cipla": "CIPLA.NS",
    "divis": "DIVISLAB.NS",

    # Cement / Infra
    "ultratech cement": "ULTRACEMCO.NS",
    "adani enterprises": "ADANIENT.NS",
    "adani ports": "ADANIPORTS.NS",
    "l&t": "LT.NS",
    "larsen": "LT.NS",

    # Others
    "mrf": "MRF.NS",
    "asian paints": "ASIANPAINT.NS",
    "pidilite": "PIDILITIND.NS",
    "zomato": "ZOMATO.NS",
    "paytm": "PAYTM.NS"
}
# =========================
# 🔥 SYMBOL VALIDATOR
# =========================
def is_valid_symbol(symbol):
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="1d")
        return not hist.empty
    except:
        return False

# =========================
# 🔥 SYMBOL FINDER
# =========================
def find_symbol(company_name):
    try:
        company_name = company_name.strip().lower()

        if company_name in INDIAN_STOCK_MAP:
            return INDIAN_STOCK_MAP[company_name]

        url = "https://query1.finance.yahoo.com/v1/finance/search"
        params = {"q": company_name, "quotesCount": 10, "newsCount": 0}
        res = requests.get(url, params=params, timeout=5)
        data = res.json()

        for q in data.get("quotes", []):
            symbol = q.get("symbol", "")
            exchange = q.get("exchange", "")

            if "NS" in symbol or exchange == "NSI":
                if is_valid_symbol(symbol):
                    return symbol

        for q in data.get("quotes", []):
            symbol = q.get("symbol", "")
            if symbol and is_valid_symbol(symbol):
                return symbol

        base = company_name.replace(" ", "").upper()
        for sym in [f"{base}.NS", f"{base}.BO"]:
            if is_valid_symbol(sym):
                return sym

        return None

    except:
        return None

# =========================
# 🌐 GOOGLE NEWS (FIXED)
# =========================
@mcp.tool()
def google_search(query: str, lang: str = "en") -> str:
    try:
        final_query = get_query_by_language(query, lang)

        url = "https://serpapi.com/search"
        params = {
            "q": final_query,
            "api_key": os.getenv("SERPAPI_API_KEY"),
            "num": 5,
            "tbm": "nws"
        }

        res = requests.get(url, params=params)
        data = res.json()

        results = []
        for r in data.get("news_results", [])[:5]:
            text = f"{r.get('title')} {r.get('snippet')}"
            text = translate_text(text, lang)

            results.append(f"🔹 {text} ({r.get('date')})")

        return "\n\n".join(results) if results else "No news found."

    except Exception as e:
        return f"Error: {str(e)}"

# =========================
# 🔥 STOCK TOOL
# =========================
@mcp.tool()
def get_stock_data(symbol: str) -> str:
    try:
        stock = yf.Ticker(symbol)

        data = stock.fast_info
        if data:
            open_price = data.get("open", 0)
            if open_price and open_price != 0:
                return f"""
📈 {symbol} OPEN PRICE
📊 Open: ₹{round(open_price,2)}
"""

        hist = stock.history(period="1d")
        if not hist.empty:
            latest = hist.iloc[-1]
            open_price = latest["Open"]

            return f"""
📈 {symbol} OPEN PRICE
📊 Open: ₹{round(open_price,2)}
"""

        return f"❌ No data found for {symbol}"

    except Exception as e:
        return f"Stock error: {str(e)}"

# =========================
# 🔥 SENTIMENT
# =========================
@mcp.tool()
def analyze_sentiment(text: str) -> str:
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "🟢 Positive"
    elif polarity < 0:
        return "🔴 Negative"
    return "🟡 Neutral"

@mcp.tool()
def textile_news(lang="en") -> str:
    return google_search("textile industry India latest news", lang)

# =========================
# UI (UNCHANGED)
# =========================
st.set_page_config(page_title="Market Intelligence", layout="wide")
st.title("📊 AI Market Intelligence Dashboard")

st.sidebar.header("🌐 Settings")

selected_lang_name = st.sidebar.selectbox(
    "Select News Language",
    list(LANGUAGES.keys())
)

selected_lang = LANGUAGES[selected_lang_name]

st.subheader("📰 Select News Category")

col1, col2, col3, col4 = st.columns(4)

if "news_data" not in st.session_state:
    st.session_state.news_data = ""

with col1:
    if st.button("📊 Stock News"):
        news = google_search("Indian stock market latest news", selected_lang)
        sentiment = analyze_sentiment(news)
        st.session_state.news_data = f"### 📊 Stock Market News\n\n{news}\n\n💬 Sentiment: {sentiment}"

with col2:
    if st.button("🧵 Textile News"):
        news = textile_news(selected_lang)
        sentiment = analyze_sentiment(news)
        st.session_state.news_data = f"### 🧵 Textile Industry News\n\n{news}\n\n💬 Sentiment: {sentiment}"

with col3:
    if st.button("🏢 Business News"):
        news = google_search("India business latest news", selected_lang)
        sentiment = analyze_sentiment(news)
        st.session_state.news_data = f"### 🏢 Business News\n\n{news}\n\n💬 Sentiment: {sentiment}"

with col4:
    if st.button("🌍 General News"):
        news = google_search("world latest news", selected_lang)
        sentiment = analyze_sentiment(news)
        st.session_state.news_data = f"### 🌍 Global News\n\n{news}\n\n💬 Sentiment: {sentiment}"

st.divider()

if st.session_state.news_data:
    st.markdown(st.session_state.news_data)

# =========================
# CHATBOT (UNCHANGED)
# =========================
def run_analysis(user_input: str):
    user_input_lower = user_input.lower()

    if "stock" in user_input_lower or "price" in user_input_lower or "share" in user_input_lower:

        company = user_input_lower.replace("stock", "").replace("price", "").replace("share", "").strip()

        if not company:
            return "❌ Please enter company name"

        symbol = find_symbol(company)

        if not symbol:
            return f"❌ Could not find stock for '{company}'"

        stock = get_stock_data(symbol)

        return f"""
📊 STOCK ANALYSIS
🏢 Company: {company.title()}
🔖 Symbol: {symbol}
{stock}
"""

    elif "textile" in user_input_lower:
        news = textile_news(selected_lang)
        sentiment = analyze_sentiment(news)

        return f"""
🧵 TEXTILE MARKET
📰 News:
{news}
💬 Sentiment: {sentiment}
"""

    else:
        news = google_search(user_input + " latest news", selected_lang)
        sentiment = analyze_sentiment(news)

        return f"""
🌍 MARKET INSIGHT
📰 News:
{news}
💬 Sentiment: {sentiment}
"""

st.divider()
st.subheader("💬 Ask AI")

if "history" not in st.session_state:
    st.session_state.history = []

user_input = st.chat_input("Ask about stock, textile, or market...")

if user_input:
    response = run_analysis(user_input)
    st.session_state.history.append(("user", user_input))
    st.session_state.history.append(("assistant", response))

for role, msg in st.session_state.history:
    if role == "user":
        st.chat_message("user").write(msg)
    else:
        st.chat_message("assistant").write(msg)

# =========================
# SIDEBAR INFO
# =========================
st.sidebar.header("⚙️ MCP Tools")

st.sidebar.markdown("""
### MCP Tools:
- google_search
- get_stock_data
- analyze_sentiment
- textile_news

### Example Queries:
- textile industry news
- global market news
- stock market news
""")    