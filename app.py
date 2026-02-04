from flask import Flask, render_template, request, jsonify, session
import sqlite3
from datetime import datetime
import json
from chatbot_engine import ChatbotEngine

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Initialize chatbot engine
chatbot = ChatbotEngine()

# Initialize database
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Conversations table
    c.execute('''CREATE TABLE IF NOT EXISTS conversations
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  session_id TEXT NOT NULL,
                  user_message TEXT NOT NULL,
                  bot_response TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Feedback table
    c.execute('''CREATE TABLE IF NOT EXISTS feedback
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  message_id INTEGER,
                  rating INTEGER,
                  comment TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Analytics table
    c.execute('''CREATE TABLE IF NOT EXISTS analytics
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  total_messages INTEGER DEFAULT 0,
                  total_sessions INTEGER DEFAULT 0,
                  avg_session_length REAL DEFAULT 0,
                  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    """Homepage - Chat Interface"""
    # Generate session ID if not exists
    if 'session_id' not in session:
        session['session_id'] = datetime.now().strftime('%Y%m%d%H%M%S%f')
    
    return render_template('index.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Process chat message"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get session ID
        session_id = session.get('session_id', 'unknown')
        
        # Get bot response
        bot_response = chatbot.get_response(user_message)
        
        # Save to database
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        
        c.execute('''INSERT INTO conversations (session_id, user_message, bot_response)
                     VALUES (?, ?, ?)''',
                  (session_id, user_message, bot_response))
        
        message_id = c.lastrowid
        
        # Update analytics
        c.execute('SELECT COUNT(*) FROM conversations')
        total_messages = c.fetchone()[0]
        
        c.execute('SELECT COUNT(DISTINCT session_id) FROM conversations')
        total_sessions = c.fetchone()[0]
        
        c.execute('''INSERT OR REPLACE INTO analytics 
                     (id, total_messages, total_sessions, updated_at)
                     VALUES (1, ?, ?, ?)''',
                  (total_messages, total_sessions, datetime.now()))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'response': bot_response,
            'message_id': message_id,
            'timestamp': datetime.now().strftime('%H:%M')
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/feedback', methods=['POST'])
def submit_feedback():
    """Submit feedback for a message"""
    try:
        data = request.get_json()
        message_id = data.get('message_id')
        rating = data.get('rating')
        comment = data.get('comment', '')
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        
        c.execute('''INSERT INTO feedback (message_id, rating, comment)
                     VALUES (?, ?, ?)''',
                  (message_id, rating, comment))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Feedback submitted'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    """Get chat history for current session"""
    session_id = session.get('session_id', 'unknown')
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute('''SELECT user_message, bot_response, created_at 
                 FROM conversations 
                 WHERE session_id = ?
                 ORDER BY created_at ASC''', (session_id,))
    
    history = c.fetchall()
    conn.close()
    
    return jsonify({
        'history': [
            {
                'user': h[0],
                'bot': h[1],
                'time': h[2]
            } for h in history
        ]
    })

@app.route('/stats')
def get_stats():
    """Get chatbot statistics"""
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute('SELECT total_messages, total_sessions FROM analytics WHERE id = 1')
    result = c.fetchone()
    
    if result:
        total_messages, total_sessions = result
    else:
        total_messages, total_sessions = 0, 0
    
    # Get average rating
    c.execute('SELECT AVG(rating) FROM feedback')
    avg_rating = c.fetchone()[0] or 0
    
    conn.close()
    
    return jsonify({
        'total_messages': total_messages,
        'total_sessions': total_sessions,
        'average_rating': round(avg_rating, 2)
    })

@app.route('/clear', methods=['POST'])
def clear_chat():
    """Clear current session chat"""
    session_id = session.get('session_id')
    
    if session_id:
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('DELETE FROM conversations WHERE session_id = ?', (session_id,))
        conn.commit()
        conn.close()
    
    # Generate new session
    session['session_id'] = datetime.now().strftime('%Y%m%d%H%M%S%f')
    
    return jsonify({'success': True})

if __name__ == '__main__':
    # Download NLTK data
    import nltk
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
    
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords')
    
    app.run(debug=True, host='0.0.0.0', port=5000)