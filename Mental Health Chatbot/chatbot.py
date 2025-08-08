import requests
import json
import os
from typing import Optional

class MentalHealthChatbot:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("Mistral API key not found. Set MISTRAL_API_KEY in environment variables")
        
        self.api_url = "https://api.mistral.ai/v1/chat/completions"
        self.conversation_history = []
    
    def generate_response(self, user_input: str, sentiment: str, polarity: float) -> str:
        try:
            self.conversation_history.append({"role": "user", "content": user_input})
            
            messages = [
                {
                    "role": "system",
                    "content": """You are a compassionate mental health assistant. Provide:
                    1. Empathetic responses under 3 sentences
                    2. Open-ended questions
                    3. Never give medical advice"""
                }
            ] + self.conversation_history[-6:]  # Keep last 6 messages
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "mistral-tiny",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 300
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            
            assistant_reply = response.json()["choices"][0]["message"]["content"]
            self.conversation_history.append({"role": "assistant", "content": assistant_reply})
            
            # Add resources if negative sentiment
            if sentiment == "negative" and polarity < -0.3:
                assistant_reply += "\n\n💡 You might find these helpful:\n"
                assistant_reply += "- [Crisis Support](https://www.crisistextline.org)\n"
                assistant_reply += "- [Self-Care Guide](https://mhanational.org/self-help-tools)"
            
            return assistant_reply
            
        except Exception as e:
            return "I'm having trouble responding. Please try again later."

    def reset_conversation(self):
        self.conversation_history = []