from typing import Tuple
from textblob import TextBlob

class SentimentAnalyzer:
    def analyze_sentiment(self, text: str) -> Tuple[str, float]:
        """Analyze text sentiment and return (sentiment, polarity)"""
        analysis = TextBlob(text)
        polarity = analysis.sentiment.polarity
        
        if polarity > 0.1:
            return ("positive", polarity)
        elif polarity < -0.1:
            return ("negative", polarity)
        return ("neutral", polarity)
    
    def get_sentiment_feedback(self, sentiment: str, polarity: float, user_input: str) -> str:
        """Generate appropriate response based on sentiment and user input"""
        # Special greeting response only for "hi"
        if user_input.strip().lower() in ["hi", "hello", "hey"]:
            return "Hello! What would you like to talk about today? 🤗"
            
        # Positive sentiment responses
        if sentiment == "positive":
            return "I'm glad you're feeling positive! 😊 What's making you feel good today?"
            
        # Negative sentiment responses
        elif sentiment == "negative":
            if polarity < -0.5:
                return "I can see you're really struggling. Would you like to share more about what's bothering you? 💙"
            return "It sounds like you're having a tough time. I'm here to listen if you'd like to talk."
            
        # Default neutral response
        return "I appreciate you sharing. How can I support you right now?"