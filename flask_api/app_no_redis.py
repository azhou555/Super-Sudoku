from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import os
from datetime import datetime, timedelta
import json
from sudoku import Sudoku
from random import randint

# Import AI functionality
try:
    from model import SudokuAI
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'super-sudoku-secret-key')

# Enable CORS for web and mobile clients
CORS(app, supports_credentials=True, origins=['*'])

# Simple in-memory storage (not production ready, but good for testing)
user_sessions = {}

class UserSession:
    """Manages user-specific data including chat history and puzzle state"""
    
    def __init__(self, user_id):
        self.user_id = user_id
        self.chat_history = []
        self.current_puzzle = None
        self.current_solution = None
        self.puzzle_state = None
        self.theme = "classic"
        self.created_at = datetime.now()
        self.last_activity = datetime.now()

def get_user_session(user_id):
    """Get or create user session"""
    if user_id not in user_sessions:
        user_sessions[user_id] = UserSession(user_id)
    user_sessions[user_id].last_activity = datetime.now()
    return user_sessions[user_id]

def generate_sudoku_puzzle(difficulty=0.5):
    """Generate a sudoku puzzle using py-sudoku library"""
    try:
        # Convert difficulty (0.0-1.0) to size parameter for py-sudoku
        # Higher difficulty = more empty cells
        if difficulty < 0.3:
            size = 3  # Easy
        elif difficulty < 0.6:
            size = 4  # Medium  
        elif difficulty < 0.8:
            size = 5  # Hard
        else:
            size = 6  # Expert
        
        puzzle = Sudoku(3, seed=randint(1, 1000000)).difficulty(difficulty)
        return puzzle.board
    except Exception as e:
        print(f"Error generating puzzle: {e}")
        # Fallback: return a simple puzzle
        return [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9]
        ]

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'ai_available': AI_AVAILABLE,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/session', methods=['POST'])
def create_session():
    """Create a new user session"""
    user_id = str(uuid.uuid4())
    session = get_user_session(user_id)
    
    return jsonify({
        'user_id': user_id,
        'created_at': session.created_at.isoformat()
    })

@app.route('/api/puzzle/new', methods=['POST'])
def generate_puzzle():
    """Generate a new puzzle"""
    data = request.get_json()
    user_id = data.get('user_id')
    difficulty = data.get('difficulty', 0.5)
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    session = get_user_session(user_id)
    puzzle = generate_sudoku_puzzle(difficulty)
    session.current_puzzle = puzzle
    
    return jsonify({
        'puzzle': puzzle,
        'difficulty': difficulty,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/puzzle/validate', methods=['POST'])
def validate_move():
    """Validate a puzzle move"""
    data = request.get_json()
    user_id = data.get('user_id')
    row = data.get('row')
    col = data.get('col')
    value = data.get('value')
    board = data.get('board')
    
    if not all([user_id, row is not None, col is not None, value is not None, board]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Simple validation logic
    def is_valid_move(board, row, col, num):
        # Check row
        for x in range(9):
            if board[row][x] == num:
                return False
        
        # Check column
        for x in range(9):
            if board[x][col] == num:
                return False
        
        # Check 3x3 box
        start_row = row - row % 3
        start_col = col - col % 3
        for i in range(3):
            for j in range(3):
                if board[i + start_row][j + start_col] == num:
                    return False
        
        return True
    
    valid = is_valid_move(board, row, col, value)
    
    return jsonify({
        'valid': valid,
        'row': row,
        'col': col,
        'value': value
    })

@app.route('/api/puzzle/check-completion', methods=['POST'])
def check_completion():
    """Check if puzzle is completed"""
    data = request.get_json()
    user_id = data.get('user_id')
    board = data.get('board')
    
    if not user_id or not board:
        return jsonify({'error': 'Missing required fields'}), 400
    
    def is_complete(board):
        for row in board:
            for cell in row:
                if cell == 0:
                    return False
        return True
    
    def is_valid_solution(board):
        # Check all rows, columns, and 3x3 boxes
        for i in range(9):
            # Check row
            row = board[i]
            if len(set(row)) != 9 or sum(row) != 45:
                return False
            
            # Check column
            col = [board[j][i] for j in range(9)]
            if len(set(col)) != 9 or sum(col) != 45:
                return False
        
        # Check 3x3 boxes
        for box_row in range(3):
            for box_col in range(3):
                box = []
                for i in range(3):
                    for j in range(3):
                        box.append(board[box_row * 3 + i][box_col * 3 + j])
                if len(set(box)) != 9 or sum(box) != 45:
                    return False
        
        return True
    
    completed = is_complete(board)
    valid = is_valid_solution(board) if completed else True
    
    return jsonify({
        'completed': completed,
        'valid': valid
    })

@app.route('/api/hint', methods=['POST'])
def get_hint():
    """Get AI-powered hint"""
    if not AI_AVAILABLE:
        return jsonify({'error': 'AI features not available'}), 503
    
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    # Placeholder hint response
    return jsonify({
        'hint': 'Look for cells with only one possible number.',
        'type': 'general',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat with AI assistant"""
    if not AI_AVAILABLE:
        return jsonify({'error': 'AI features not available'}), 503
    
    data = request.get_json()
    user_id = data.get('user_id')
    message = data.get('message')
    
    if not user_id or not message:
        return jsonify({'error': 'User ID and message required'}), 400
    
    session = get_user_session(user_id)
    
    # Add user message to history
    session.chat_history.append({
        'role': 'user',
        'content': message,
        'timestamp': datetime.now().isoformat()
    })
    
    # Simple AI response (placeholder)
    response = f"I understand you said: '{message}'. How can I help you with your Sudoku puzzle?"
    
    # Add AI response to history
    session.chat_history.append({
        'role': 'assistant', 
        'content': response,
        'timestamp': datetime.now().isoformat()
    })
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat/history/<user_id>', methods=['GET'])
def get_chat_history(user_id):
    """Get chat history for user"""
    session = get_user_session(user_id)
    return jsonify({
        'chat_history': session.chat_history,
        'user_id': user_id
    })

@app.route('/api/chat/clear/<user_id>', methods=['POST'])
def clear_chat_history(user_id):
    """Clear chat history for user"""
    session = get_user_session(user_id)
    session.chat_history = []
    return jsonify({
        'message': 'Chat history cleared',
        'user_id': user_id
    })

@app.route('/api/theme/<user_id>', methods=['GET'])
def get_theme(user_id):
    """Get user theme preference"""
    session = get_user_session(user_id)
    return jsonify({
        'theme': session.theme,
        'user_id': user_id
    })

@app.route('/api/theme', methods=['POST'])
def set_theme():
    """Set user theme preference"""
    data = request.get_json()
    user_id = data.get('user_id')
    theme = data.get('theme')
    
    if not user_id or not theme:
        return jsonify({'error': 'User ID and theme required'}), 400
    
    session = get_user_session(user_id)
    session.theme = theme
    
    return jsonify({
        'message': 'Theme updated',
        'theme': theme,
        'user_id': user_id
    })

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    print(f"Starting Flask API...")
    print(f"AI Available: {AI_AVAILABLE}")
    print(f"Debug Mode: {debug}")
    
    app.run(host='0.0.0.0', port=5000, debug=debug)