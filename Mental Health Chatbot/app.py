import streamlit as st
from chatbot import MentalHealthChatbot
from sentiment_analysis import SentimentAnalyzer
import time
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize components
@st.cache_resource
def load_chatbot():
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        st.error("Mistral API key not found. Please set MISTRAL_API_KEY in .env file")
        st.stop()
    return MentalHealthChatbot(api_key=api_key)

@st.cache_resource
def load_sentiment_analyzer():
    return SentimentAnalyzer()

chatbot = load_chatbot()
sentiment_analyzer = load_sentiment_analyzer()

# Mood Tracker Dashboard
def mood_tracker_dashboard():
    st.sidebar.header("📊 Mood Tracker")
    
    if "mood_data" not in st.session_state:
        st.session_state.mood_data = pd.DataFrame({
            "Date": [pd.Timestamp.today().date()],
            "Mood": [3]  # Default neutral mood
        })
    
    if len(st.session_state.mood_data) > 1:
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.plot(st.session_state.mood_data["Date"], 
                st.session_state.mood_data["Mood"], 
                marker='o', color='#FF6B6B', linewidth=2)
        ax.set_yticks([1, 2, 3, 4, 5])
        ax.set_yticklabels(["😞", "😕", "😐", "🙂", "😊"])
        ax.set_title("Your Mood This Week", pad=10)
        st.sidebar.pyplot(fig, use_container_width=True)
    
    current_mood = st.sidebar.select_slider("Rate your mood today", 
                                          options=[1, 2, 3, 4, 5],
                                          value=3,
                                          format_func=lambda x: ["😞", "😕", "😐", "🙂", "😊"][x-1])
    if st.sidebar.button("💾 Save Mood", use_container_width=True):
        new_entry = pd.DataFrame({
            "Date": [pd.Timestamp.today().date()],
            "Mood": [current_mood]
        })
        st.session_state.mood_data = pd.concat([st.session_state.mood_data, new_entry])\
                                     .drop_duplicates("Date", keep="last")
        st.sidebar.success("Mood saved!")

# Resources Section
def show_resources():
    st.sidebar.header("🆘 Quick Resources")
    
    resources = {
        "National Suicide Prevention Lifeline (US)": "https://988lifeline.org",
        "Crisis Text Line": "https://www.crisistextline.org",
        "Mental Health America": "https://mhanational.org",
        "7 Cups (Online Therapy)": "https://www.7cups.com",
        "Headspace (Meditation)": "https://www.headspace.com"
    }
    
    for name, url in resources.items():
        st.sidebar.markdown(f"• [{name}]({url})", unsafe_allow_html=True)
    
    if st.sidebar.button("🚨 Emergency Help", use_container_width=True, type="primary"):
        st.sidebar.error("""
        **Immediate Support:**\n
        • US: Call/text [988](tel:988)\n  
        • UK: [116 123](tel:116123)\n  
        • Worldwide: [Find local help](https://findahelpline.com)
        """)

# Main App UI
st.set_page_config(
    page_title="Mental Health Chatbot", 
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for chat interface
st.markdown("""
    <style>
    /* Main chat container */
    .main .block-container {
        padding-bottom: 100px;
    }
    
    /* Chat input container */
    .stChatInput {
        position: fixed;
        bottom: 20px;
        left: 50%;
        transform: translateX(-50%);
        width: 75%;
        max-width: 800px;
        background: white;
        border-radius: 20px;
        box-shadow: 0 2px 15px rgba(0,0,0,0.1);
        padding: 15px;
        z-index: 100;
    }
    
    /* Text input field */
    .stTextInput>div>div>input {
        min-height: 70px !important;
        padding: 15px 20px !important;
        font-size: 16px !important;
        border-radius: 15px !important;
        border: 1px solid #e0e0e0 !important;
    }
    
    /* Send button */
    .stChatInput .stButton>button {
        height: 70px !important;
        width: 100px !important;
        border-radius: 15px !important;
        background-color: #4CAF50 !important;
        color: white !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
    }
    
    .stChatInput .stButton>button:hover {
        background-color: #45a049 !important;
        transform: scale(1.02) !important;
    }
    
    /* Chat messages */
    .stChatMessage {
        max-width: 80%;
        margin: 12px auto;
        padding: 15px 20px;
        border-radius: 18px;
    }
    
    /* User messages */
    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {
        background-color: #4CAF50 !important;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .stChatInput {
            width: 90% !important;
            padding: 10px !important;
        }
        
        .stTextInput>div>div>input {
            min-height: 60px !important;
            padding: 12px 15px !important;
        }
        
        .stChatInput .stButton>button {
            height: 60px !important;
            width: 80px !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

st.title("🤖 Mental Health Support Chatbot")
st.markdown("""
    <div style='text-align: center; margin-bottom: 30px; color: #555;'>
    This is a safe space to share your thoughts and feelings. Start typing below to begin.
    </div>
""", unsafe_allow_html=True)

# Sidebar components
mood_tracker_dashboard()
show_resources()

# Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I'm here to listen. How are you feeling today?"}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Type your message here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Analyze sentiment - passing user input to sentiment analyzer
    sentiment, polarity = sentiment_analyzer.analyze_sentiment(prompt)
    sentiment_feedback = sentiment_analyzer.get_sentiment_feedback(sentiment, polarity, prompt)
    
    # Display sentiment response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        for chunk in sentiment_feedback.split():
            full_response += chunk + " "
            time.sleep(0.03)
            message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)
    
    st.session_state.messages.append({"role": "assistant", "content": sentiment_feedback})
    
    # Generate chatbot response
    response = chatbot.generate_response(prompt, sentiment, polarity)
    
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        for chunk in response.split():
            full_response += chunk + " "
            time.sleep(0.03)
            message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})

# Reset button
if st.sidebar.button("🔄 Reset Conversation", use_container_width=True):
    chatbot.reset_conversation()
    st.session_state.messages = [{"role": "assistant", "content": "Hello! I'm here to listen. How are you feeling today?"}]
    st.rerun()