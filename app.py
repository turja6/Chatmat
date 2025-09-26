import streamlit as st
from datetime import datetime
from cerebras.cloud.sdk import Cerebras  # replace with Qwen if you use OpenRouter

# -----------------------------
# Configuration
# -----------------------------
st.set_page_config(
    page_title="Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# API key (set directly in code)
# -----------------------------
API_KEY = "csk-62988jknjdfvcrcrem4y3mnmpn3ny49f52nvcxt23xywktrj"  # ← Replace with your real API key

# Initialize Cerebras client
client = Cerebras(api_key="csk-62988jknjdfvcrcrem4y3mnmpn3ny49f52nvcxt23xywktrj")
MODEL = "qwen-3-235b-a22b-instruct-2507"
max_tokens=2000,       # Increase max response length
temperature=0.7,       # Makes output more creative
top_p=0.8,
# -----------------------------
# Custom CSS for plain text styling (no chat bubble background)
# -----------------------------
st.markdown("""
<style>
    .main .block-container { padding-top:1rem; padding-bottom:1rem; }
    .chat-container { display:flex; flex-direction:column; gap:10px; max-height:calc(100vh-200px); overflow-y:auto; padding:10px; }
    .user-message, .bot-message { padding:0; margin:5px 0; max-width:70%; }
    .user-message { align-self:flex-end; text-align:right; }
    .bot-message { align-self:flex-start; text-align:left; }
    .timestamp { font-size:0.7em; color:#666; margin-top:2px; }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Session state initialization
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Function to generate bot response
# -----------------------------
def generate_bot_response(user_input):
    try:
        messages = [{"role":"system","content":"You are a helpful assistant."}]
        for msg in st.session_state.messages[-10:]:
            role = "user" if msg["is_user"] else "assistant"
            messages.append({"role": role, "content": msg["content"]})
        messages.append({"role": "user", "content": user_input})
        
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            stream=False
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"Error generating response: {str(e)}"

# -----------------------------
# Display UI
# -----------------------------
st.title("💬 ChatGPT-Style Chatbot")

chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        timestamp = message["timestamp"].strftime("%H:%M")
        if message["is_user"]:
            st.markdown(f'<div class="user-message">{message["content"]}<div class="timestamp">{timestamp}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bot-message">{message["content"]}<div class="timestamp">{timestamp}</div></div>', unsafe_allow_html=True)

# -----------------------------
# Chat input
# -----------------------------
if prompt := st.chat_input("Type your message here...", key="chat_input"):
    user_timestamp = datetime.now()
    st.session_state.messages.append({
        "is_user": True,
        "content": prompt,
        "timestamp": user_timestamp
    })
    
    with st.spinner("Bot is thinking..."):
        bot_response = generate_bot_response(prompt)
    
    bot_timestamp = datetime.now()
    st.session_state.messages.append({
        "is_user": False,
        "content": bot_response,
        "timestamp": bot_timestamp
    })
    
    st.rerun()
