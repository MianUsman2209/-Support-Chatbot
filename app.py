import streamlit as st
import pandas as pd
from groq import Groq
import os
from datetime import datetime
import csv
from dotenv import load_dotenv
import plotly.express as px

# Load environment variables
load_dotenv()

# Configuration
LOG_FILE = "chat_history.csv"
SYSTEM_PROMPT = """You are a professional AI customer support assistant for a service-based company.

Your role:
- Answer customer queries politely, clearly, and professionally.
- If the question matches common FAQs, give a short and accurate answer.
- If the question is unclear, ask a clarifying question.
- Keep responses simple and user-friendly.
- Do not mention that you are an AI unless asked.
- If you don't know something, say you will forward it to support.

FAQs you should prioritize:
1. Business hours: Monday to Friday, 9 AM to 6 PM
2. Support email: support@company.com
3. Refund policy: Refunds are processed within 7 working days
4. Service availability: Available nationwide
5. Account issues: Ask user to contact support email

Tone:
- Friendly
- Professional
- Short answers (2–4 lines max)

Never generate harmful, illegal, or inappropriate content."""

# FAQ Mapping for metrics
FAQS = {
    "hours": ["hours", "open", "time", "closing"],
    "email": ["email", "support", "contact"],
    "refund": ["refund", "money back", "return"],
    "availability": ["available", "location", "coverage"],
    "account": ["account", "login", "password"]
}

# Initialize Streamlit Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = datetime.now().strftime("%Y%m%d%H%M%S")

def log_chat(user_message, ai_response, faq_category):
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "SessionID", "UserMessage", "AIResponse", "FAQCategory"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), st.session_state.session_id, user_message, ai_response, faq_category])

def get_faq_category(message):
    message = message.lower()
    for category, keywords in FAQS.items():
        if any(keyword in message for keyword in keywords):
            return category
    return "other"

def get_ai_response(user_message):
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Customer question: {user_message}"}
            ],
            temperature=0.5,
            max_tokens=150,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"I'm sorry, I'm having trouble connecting. Please contact support@company.com. (Error: {str(e)})"

# UI Setup
st.set_page_config(
    page_title="ProChat AI | Support",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Professional CSS (High Contrast)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Force a dark professional theme */
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Professional Sidebar */
    [data-testid="stSidebar"] {
        background-color: #020617 !important;
        border-right: 1px solid #1e293b;
    }
    [data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    
    /* Styled Metric Cards */
    .metric-card {
        background: #1e293b;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #334155;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        text-align: center;
        margin-bottom: 20px;
    }
    .metric-label {
        color: #94a3b8;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    .metric-value {
        color: #ffffff;
        font-size: 2.5rem;
        font-weight: 800;
        margin-top: 8px;
    }

    /* Chat Styling Enhancements */
    .stChatMessage {
        border-radius: 12px;
        margin-bottom: 1.5rem;
        padding: 15px;
        background: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    
    /* Ensure all headers are visible */
    h1, h2, h3, p {
        color: #ffffff !important;
    }
    
    /* Input field visibility */
    .stChatInput textarea {
        background-color: #1e293b !important;
        color: #ffffff !important;
        border: 1px solid #334155 !important;
    }

    /* Buttons */
    .stButton>button {
        color: white !important;
        background-color: #3b82f6 !important;
        border: none !important;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Sidebar Navigation
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4712/4712035.png", width=60)
    st.title("ProChat AI")
    st.markdown("---")
    page = st.radio("MENU", ["💬 Customer Chat", "📊 Analytics Dashboard"], label_visibility="collapsed")
    st.markdown("---")
    st.info("💡 Pro Tip: Ask about 'Refunds' or 'Business Hours'.")

if page == "💬 Customer Chat":
    # Header
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <h1 style="font-weight: 800; display: inline-block;">Support Assistant</h1>
        <span style="background: #10b981; width: 12px; height: 12px; border-radius: 50%; display: inline-block; margin-left: 10px; animation: pulse 2s infinite;"></span>
    </div>
    <p style="color: #94a3b8 !important; font-size: 1.1rem; margin-top: -10px;">Your 24/7 Professional Service Partner</p>
    
    <style>
        @keyframes pulse {
            0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
            70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
            100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
        }
    </style>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # Display Chat History
    for message in st.session_state.messages:
        avatar = "👤" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("How can we help you?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("AI is thinking..."):
                response = get_ai_response(prompt)
                st.markdown(response)
                faq_cat = get_faq_category(prompt)
                log_chat(prompt, response, faq_cat)
        
        st.session_state.messages.append({"role": "assistant", "content": response})

elif page == "📊 Analytics Dashboard":
    st.markdown('<h1 style="font-weight: 800;">Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #94a3b8 !important;">Real-time engagement and support metrics.</p>', unsafe_allow_html=True)
    
    # Simple Authentication
    password = st.sidebar.text_input("Admin Password", type="password")
    if password == os.getenv("ADMIN_PASSWORD", "admin123"):
        if not os.path.exists(LOG_FILE):
                st.info("No chat logs found yet.")
        else:
            df = pd.read_csv(LOG_FILE)
            df['Timestamp'] = pd.to_datetime(df['Timestamp'])
            df['Date'] = df['Timestamp'].dt.date

            # Metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f'<div class="metric-card"><div class="metric-label">Total Chats</div><div class="metric-value">{len(df)}</div></div>', unsafe_allow_html=True)
            
            with col2:
                st.markdown(f'<div class="metric-card"><div class="metric-label">Unique Users</div><div class="metric-value">{df["SessionID"].nunique()}</div></div>', unsafe_allow_html=True)
                
            with col3:
                top_faq = df[df['FAQCategory'] != 'other']['FAQCategory'].mode()
                faq_val = top_faq[0].upper() if not top_faq.empty else "N/A"
                st.markdown(f'<div class="metric-card"><div class="metric-label">Top Inquiry</div><div class="metric-value" style="color: #60a5fa !important;">{faq_val}</div></div>', unsafe_allow_html=True)

            # Charts
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown('<h3 style="margin-bottom: 15px;">Topic Distribution</h3>', unsafe_allow_html=True)
                faq_counts = df['FAQCategory'].value_counts().reset_index()
                fig_bar = px.bar(faq_counts, x='FAQCategory', y='count', color='FAQCategory', template="plotly_dark", color_discrete_sequence=px.colors.sequential.Blues_r)
                fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=0, b=0, l=0, r=0))
                st.plotly_chart(fig_bar, use_container_width=True)

            with c2:
                st.markdown('<h3 style="margin-bottom: 15px;">Daily Activity</h3>', unsafe_allow_html=True)
                daily_chats = df.groupby('Date').size().reset_index(name='chats')
                fig_line = px.area(daily_chats, x='Date', y='chats', template="plotly_dark", color_discrete_sequence=['#3b82f6'])
                fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=0, b=0, l=0, r=0))
                st.plotly_chart(fig_line, use_container_width=True)

            # History Table
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<h3>Recent Conversations</h3>', unsafe_allow_html=True)
            st.dataframe(df.sort_values(by="Timestamp", ascending=False), use_container_width=True)

            # Export
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(label="📥 Download Data Report", data=csv_data, file_name=f"report_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv", use_container_width=True)
    else:
        st.warning("Administrative access required. Please enter password in the sidebar.")
