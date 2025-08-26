import streamlit as st
from openai import OpenAI
import re
import uuid
import time
from datetime import datetime

# Custom CSS for ChatGPT-style beautiful styling with mobile responsiveness
st.markdown("""
<style>
/* Main container styling */
.main-container {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    padding: 10px;
}

/* Mobile-first responsive design */
@media (min-width: 768px) {
    .main-container {
        padding: 20px;
    }
}

/* Header styling */
.header {
    text-align: center;
    background: linear-gradient(135deg, #87CEEB 0%, #B0E0E6 100%);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 15px 10px;
    margin-bottom: 20px;
    box-shadow: 0 8px 32px 0 rgba(135, 206, 235, 0.5);
    border: 1px solid rgba(135, 206, 235, 0.3);
}

.header h1 {
    color: #2C3E50;
    font-size: 1.8rem;
    margin: 0;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    line-height: 1.2;
}

.header p {
    color: #34495E;
    font-size: 0.9rem;
    margin: 8px 0 0 0;
    line-height: 1.4;
}

/* Responsive header for larger screens */
@media (min-width: 768px) {
    .header {
        padding: 20px;
        margin-bottom: 30px;
        border-radius: 20px;
    }
    
    .header h1 {
        font-size: 2.5rem;
    }
    
    .header p {
        font-size: 1.1rem;
        margin: 10px 0 0 0;
    }
}

@media (min-width: 1024px) {
    .header h1 {
        font-size: 3rem;
    }
    
    .header p {
        font-size: 1.2rem;
    }
}

/* Chat container styling */
.chat-container {
    max-height: 400px;
    overflow-y: auto;
    padding: 10px;
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    margin-bottom: 15px;
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    border: 1px solid rgba(255, 255, 255, 0.18);
}

@media (min-width: 768px) {
    .chat-container {
        max-height: 500px;
        padding: 20px;
        margin-bottom: 20px;
        border-radius: 20px;
    }
}

.chat-container::-webkit-scrollbar {
    width: 6px;
}

@media (min-width: 768px) {
    .chat-container::-webkit-scrollbar {
        width: 8px;
    }
}

.chat-container::-webkit-scrollbar-track {
    background: transparent;
}

.chat-container::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.3);
    border-radius: 4px;
}

/* Message styling - ChatGPT style with mobile optimization */
.message-container {
    margin: 12px 0;
    display: flex;
    align-items: flex-start;
    gap: 8px;
}

@media (min-width: 768px) {
    .message-container {
        margin: 15px 0;
        gap: 12px;
    }
}

.user-message-container {
    justify-content: flex-end;
    margin-left: 10%;
}

.bot-message-container {
    justify-content: flex-start;
    margin-right: 10%;
}

@media (min-width: 768px) {
    .user-message-container {
        margin-left: 20%;
    }
    
    .bot-message-container {
        margin-right: 20%;
    }
}

.message-avatar {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 12px;
    flex-shrink: 0;
}

@media (min-width: 768px) {
    .message-avatar {
        width: 32px;
        height: 32px;
        font-size: 14px;
    }
}

.user-avatar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    order: 2;
}

.bot-avatar {
    background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    color: white;
}

.message-content {
    max-width: 85%;
    word-wrap: break-word;
}

@media (min-width: 768px) {
    .message-content {
        max-width: 70%;
    }
}

.user-message {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 16px 16px 4px 16px;
    padding: 10px 12px;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
    font-size: 0.9rem;
}

.bot-message {
    background: rgba(255, 255, 255, 0.95);
    color: #2C3E50;
    border-radius: 16px 16px 16px 4px;
    padding: 10px 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(0, 0, 0, 0.1);
    font-size: 0.9rem;
}

@media (min-width: 768px) {
    .user-message {
        border-radius: 18px 18px 4px 18px;
        padding: 12px 16px;
        font-size: 1rem;
    }
    
    .bot-message {
        border-radius: 18px 18px 18px 4px;
        padding: 12px 16px;
        font-size: 1rem;
    }
}

.timestamp {
    font-size: 0.7rem;
    opacity: 0.7;
    margin-top: 4px;
    text-align: right;
}

@media (min-width: 768px) {
    .timestamp {
        font-size: 0.75rem;
    }
}

.bot-message .timestamp {
    text-align: left;
}

.copy-button {
    background: rgba(0, 0, 0, 0.1);
    border: none;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 10px;
    color: #666;
    cursor: pointer;
    margin-top: 8px;
    transition: background 0.2s;
}

@media (min-width: 768px) {
    .copy-button {
        font-size: 11px;
    }
}

.copy-button:hover {
    background: rgba(0, 0, 0, 0.2);
}

/* Input area styling */
.input-container {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 15px 10px;
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    border: 1px solid rgba(255, 255, 255, 0.18);
}

@media (min-width: 768px) {
    .input-container {
        border-radius: 20px;
        padding: 20px;
    }
}

/* Sidebar styling - optimized for mobile */
.sidebar-content {
    background: linear-gradient(135deg, #87CEEB 0%, #B0E0E6 100%);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 15px;
    box-shadow: 0 4px 15px 0 rgba(135, 206, 235, 0.3);
    border: 1px solid rgba(135, 206, 235, 0.2);
}

@media (min-width: 768px) {
    .sidebar-content {
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 20px;
    }
}

.sidebar-content h3, .sidebar-content h4 {
    color: #2C3E50 !important;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    font-size: 1.1rem !important;
}

@media (min-width: 768px) {
    .sidebar-content h3, .sidebar-content h4 {
        font-size: 1.2rem !important;
    }
}

.sidebar-content ul {
    color: #34495E !important;
    font-size: 0.85rem;
}

@media (min-width: 768px) {
    .sidebar-content ul {
        font-size: 0.9rem;
    }
}

.sidebar-content li {
    color: #34495E !important;
    margin-bottom: 3px;
}

.sidebar-content p {
    color: #2C3E50 !important;
    font-size: 0.85rem;
}

@media (min-width: 768px) {
    .sidebar-content p {
        font-size: 0.9rem;
    }
}

/* Status indicators */
.status-online {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: #4CAF50;
    border-radius: 50%;
    margin-right: 6px;
    animation: pulse 2s infinite;
}

@media (min-width: 768px) {
    .status-online {
        width: 10px;
        height: 10px;
        margin-right: 8px;
    }
}

.stats-card {
    background: linear-gradient(135deg, #87CEEB 0%, #B0E0E6 100%);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 10px;
    text-align: center;
    margin-bottom: 8px;
    border: 1px solid rgba(135, 206, 235, 0.2);
    box-shadow: 0 4px 15px 0 rgba(135, 206, 235, 0.3);
}

@media (min-width: 768px) {
    .stats-card {
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 10px;
    }
}

.stats-number {
    font-size: 1.5rem;
    font-weight: bold;
    color: #2C3E50;
}

@media (min-width: 768px) {
    .stats-number {
        font-size: 2rem;
    }
}

.stats-label {
    font-size: 0.8rem;
    color: #34495E;
    font-weight: 600;
}

@media (min-width: 768px) {
    .stats-label {
        font-size: 0.9rem;
    }
}

@keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.5; }
    100% { opacity: 1; }
}

/* Mobile-specific adjustments */
@media (max-width: 767px) {
    /* Reduce padding on mobile */
    .stApp > header {
        display: none;
    }
    
    /* Make text inputs more mobile-friendly */
    .stTextInput > div > div > input {
        font-size: 16px !important; /* Prevents zoom on iOS */
    }
    
    /* Adjust button sizes for touch */
    .stButton > button {
        min-height: 44px;
        font-size: 0.9rem;
    }
}

/* Hide Streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Fix for Streamlit container widths on mobile */
.block-container {
    padding-left: 1rem !important;
    padding-right: 1rem !important;
    max-width: none !important;
}

@media (min-width: 768px) {
    .block-container {
        padding-left: 5rem !important;
        padding-right: 5rem !important;
    }
}

/* Mobile-friendly form styling */
@media (max-width: 767px) {
    .stForm {
        border: none !important;
        background: transparent !important;
    }
}
</style>
""", unsafe_allow_html=True)

# --- Configuration ---
HF_TOKEN = st.secrets["HF_TOKEN"]  # <-- safe, no key in GitHub


client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "message_count" not in st.session_state:
    st.session_state["message_count"] = 0
if "session_start" not in st.session_state:
    st.session_state["session_start"] = datetime.now()

# --- Page Configuration ---
st.set_page_config(
    page_title="Satyasaran's AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Sidebar ---
with st.sidebar:
    st.markdown("""
    <div class="sidebar-content">
        <h3>🤖 Chat Statistics</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats cards
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stats-number">{len(st.session_state['messages'])}</div>
            <div class="stats-label">Messages</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        session_duration = datetime.now() - st.session_state["session_start"]
        minutes = int(session_duration.total_seconds() // 60)
        st.markdown(f"""
        <div class="stats-card">
            <div class="stats-number">{minutes}</div>
            <div class="stats-label">Minutes</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="sidebar-content">
        <h4>🎯 Features</h4>
        <ul>
            <li>✨ ChatGPT-style UI</li>
            <li>🧮 LaTeX Math Support</li>
            <li>📋 Copy Messages</li>
            <li>🕐 Timestamps</li>
            <li>📊 Live Statistics</li>
            <li>📱 Mobile Responsive</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="sidebar-content">
        <h4>ℹ️ Status</h4>
        <p>
            <span class="status-online"></span>
            AI Model Online
        </p>
        <p>Model: GPT-OSS-120B</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["messages"] = []
        st.session_state["message_count"] = 0
        st.rerun()

# --- Main Content ---
# Header
st.markdown("""
<div class="header">
    <h1>🤖 Satyasaran's AI Chatbot</h1>
    <p>Powered by OpenAI GPT-OSS-120B model</p>
    <p>Created by Satyasaran Changdar, Assistant Professor, University of Copenhagen, Denmark</p>
    <p>Contact me if you need a new access token! 🙂</p>
    <p>Enjoy, have a great day! 🙂</p>
</div>
""", unsafe_allow_html=True)

# Chat container
chat_container = st.container()
with chat_container:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    # Display messages
    for i, msg in enumerate(st.session_state["messages"]):
        timestamp = datetime.now().strftime("%H:%M")
        
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="message-container user-message-container">
                <div class="message-content">
                    <div class="user-message">
                        {msg['content']}
                        <div class="timestamp">{timestamp}</div>
                    </div>
                </div>
                <div class="message-avatar user-avatar">U</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Process the bot message content
            processed_content = msg['content']
            # LaTeX conversion for math expressions
            processed_content = re.sub(r"\(\((.+?)\)\)", r"$\1$", processed_content)
            processed_content = re.sub(r"\[\[(.+?)\]\]", r"$$\1$$", processed_content)
            
            st.markdown(f"""
            <div class="message-container bot-message-container">
                <div class="message-avatar bot-avatar">🤖</div>
                <div class="message-content">
                    <div class="bot-message">
                        {processed_content}
                        <div class="timestamp">{timestamp}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Input area
st.markdown('<div class="input-container">', unsafe_allow_html=True)

# Create input form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input(
            "💬 Type your message here...",
            placeholder="Ask me anything!",
            label_visibility="collapsed"
        )
    with col2:
        send_button = st.form_submit_button("🚀 Send", use_container_width=True, type="primary")

st.markdown('</div>', unsafe_allow_html=True)

# Handle input
if send_button and user_input.strip():
    # Add user message
    st.session_state["messages"].append({"role": "user", "content": user_input.strip()})
    st.session_state["message_count"] += 1
    
    # Show typing indicator
    with st.spinner("🤖 AI is thinking..."):
        try:
            completion = client.chat.completions.create(
                model="openai/gpt-oss-120b:cerebras",
                messages=st.session_state["messages"],
                temperature=0.7,
                max_tokens=1000
            )
            reply = completion.choices[0].message.content
            
            # Add bot response
            st.session_state["messages"].append({"role": "assistant", "content": reply})
            
        except Exception as e:
            error_msg = f"⚠️ Sorry, I encountered an error: {str(e)}"
            st.session_state["messages"].append({"role": "assistant", "content": error_msg})
    
    # Rerun to update the interface
    st.rerun()

# Footer
st.markdown("""
<div style="text-align: center; margin-top: 20px; padding: 15px;">
    <p style="color: rgba(255,255,255,0.6); font-size: 0.8rem;">
        ✨ Enhanced AI Chatbot • Made with Streamlit & Hugging Face •
        <span style="color: #4CAF50;">●</span> Online & Ready
    </p>
</div>
""", unsafe_allow_html=True)
