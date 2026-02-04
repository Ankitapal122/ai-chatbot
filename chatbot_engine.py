import random
import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class ChatbotEngine:
    def __init__(self):
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('punkt')
            nltk.download('stopwords')
        
        self.stop_words = set(stopwords.words('english'))
        
        # Knowledge base (patterns and responses)
        self.patterns = {
            'greeting': {
                'patterns': [
                    r'\b(hi|hello|hey|greetings|good morning|good afternoon|good evening)\b',
                ],
                'responses': [
                    "Hello! 👋 How can I help you today?",
                    "Hi there! 😊 What can I do for you?",
                    "Hey! Welcome! How may I assist you?",
                    "Greetings! I'm here to help. What's on your mind?"
                ]
            },
            'name': {
                'patterns': [
                    r'\b(what is your name|who are you|your name)\b',
                ],
                'responses': [
                    "I'm ChatBot AI, your friendly virtual assistant! 🤖",
                    "You can call me ChatBot! I'm here to help you.",
                    "I'm ChatBot AI, nice to meet you! 😊"
                ]
            },
            'how_are_you': {
                'patterns': [
                    r'\b(how are you|how do you do|how are things)\b',
                ],
                'responses': [
                    "I'm doing great, thank you for asking! 😊 How about you?",
                    "I'm functioning perfectly! How can I help you today?",
                    "All systems operational! 🚀 What can I do for you?"
                ]
            },
            'thanks': {
                'patterns': [
                    r'\b(thanks|thank you|appreciate|grateful)\b',
                ],
                'responses': [
                    "You're welcome! 😊 Happy to help!",
                    "My pleasure! Is there anything else I can assist with?",
                    "Glad I could help! Feel free to ask anything else.",
                    "You're very welcome! 🙌"
                ]
            },
            'goodbye': {
                'patterns': [
                    r'\b(bye|goodbye|see you|take care|farewell)\b',
                ],
                'responses': [
                    "Goodbye! 👋 Have a great day!",
                    "See you later! Take care! 😊",
                    "Bye! Feel free to come back anytime!",
                    "Farewell! It was nice chatting with you! 🌟"
                ]
            },
            'help': {
                'patterns': [
                    r'\b(help|assist|support|guide)\b',
                ],
                'responses': [
                    "I'm here to help! You can ask me about:\n• General questions\n• My capabilities\n• Small talk\n• Information\nWhat would you like to know? 🤔",
                    "Sure! I can help with various questions. What do you need assistance with?",
                    "I'm your assistant! Ask me anything and I'll do my best to help! 💪"
                ]
            },
            'capabilities': {
                'patterns': [
                    r'\b(what can you do|your capabilities|what do you know|can you)\b',
                ],
                'responses': [
                    "I can:\n• Answer questions 💬\n• Have conversations 🗣️\n• Provide information 📚\n• Help with basic queries 🔍\n• Chat about various topics 🌐",
                    "My capabilities include answering questions, having conversations, and providing helpful information! What would you like to explore?",
                    "I'm designed to chat, answer questions, and assist you! Try asking me something! 😊"
                ]
            },
            'weather': {
                'patterns': [
                    r'\b(weather|temperature|forecast|rain|sunny)\b',
                ],
                'responses': [
                    "I don't have real-time weather data, but you can check weather.com or your local weather app! ☀️🌧️",
                    "For accurate weather information, I recommend checking a weather service. Is there anything else I can help with?",
                    "Weather queries require real-time data which I don't have access to. Try a weather app! 🌤️"
                ]
            },
            'time': {
                'patterns': [
                    r'\b(what time|current time|time now)\b',
                ],
                'responses': [
                    "I don't have access to real-time clock, but you can check the time on your device! ⏰",
                    "For the current time, please check your device's clock! 🕐",
                ]
            },
            'joke': {
                'patterns': [
                    r'\b(joke|funny|laugh|humor)\b',
                ],
                'responses': [
                    "Why don't programmers like nature? It has too many bugs! 🐛😄",
                    "Why do programmers prefer dark mode? Because light attracts bugs! 💡🐞",
                    "How many programmers does it take to change a light bulb? None, that's a hardware problem! 😂",
                    "Why did the developer go broke? Because he used up all his cache! 💰😅"
                ]
            },
            'age': {
                'patterns': [
                    r'\b(how old|your age|age)\b',
                ],
                'responses': [
                    "I'm timeless! I exist in the digital realm. 🤖✨",
                    "Age is just a number, especially for AI! I'm as old as my latest update! 😊",
                    "I don't age like humans do, but I'm constantly learning! 📚"
                ]
            },
            'creator': {
                'patterns': [
                    r'\b(who created you|who made you|your creator|developer)\b',
                ],
                'responses': [
                    "I was created by a talented BSc CS student as a final year project! 👨‍💻",
                    "I'm a project created for educational purposes by a computer science student! 🎓",
                    "My creator is a student passionate about AI and chatbots! 🚀"
                ]
            },
            'love': {
                'patterns': [
                    r'\b(i love you|love you|like you)\b',
                ],
                'responses': [
                    "Aww, that's sweet! I appreciate you too! 💙",
                    "I'm glad you like me! I'm here to help anytime! 😊",
                    "Thank you! You're awesome too! 🌟"
                ]
            },
            'purpose': {
                'patterns': [
                    r'\b(your purpose|why exist|what is your goal)\b',
                ],
                'responses': [
                    "My purpose is to assist you, answer questions, and make your day easier! 🎯",
                    "I exist to help, chat, and provide information! That's what I love doing! 💬",
                    "My goal is to be a helpful virtual assistant! How can I serve you today? 🤝"
                ]
            }
        }
        
        # FAQ database
        self.faqs = {
            'python': "Python is a high-level programming language known for its simplicity and readability. It's great for beginners!",
            'java': "Java is a popular object-oriented programming language used for building enterprise applications.",
            'javascript': "JavaScript is the language of the web! It runs in browsers and powers interactive websites.",
            'ai': "Artificial Intelligence (AI) is the simulation of human intelligence by machines, especially computer systems.",
            'machine learning': "Machine Learning is a subset of AI that enables systems to learn from data without being explicitly programmed.",
            'database': "A database is an organized collection of structured data stored electronically in a computer system.",
        }
    
    def preprocess(self, text):
        """Preprocess user input"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return text
    
    def get_response(self, user_input):
        """Generate response based on user input"""
        user_input_lower = user_input.lower()
        
        # Check for pattern matches
        for intent, data in self.patterns.items():
            for pattern in data['patterns']:
                if re.search(pattern, user_input_lower):
                    return random.choice(data['responses'])
        
        # Check FAQ database
        for keyword, answer in self.faqs.items():
            if keyword in user_input_lower:
                return f"📚 {answer}"
        
        # If no match, use fallback responses
        fallback_responses = [
            "I'm not sure I understand. Could you rephrase that? 🤔",
            "Interesting question! I'm still learning. Can you ask something else?",
            "I don't have information about that yet. Try asking me something different! 😊",
            "That's beyond my current knowledge. Is there anything else I can help with?",
            "I'm continuously learning! For now, try asking me about my capabilities or general questions! 💡"
        ]
        
        return random.choice(fallback_responses)