from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_session import Session
import uuid
import os
from datetime import datetime, timedelta
import redis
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

# Session configuration - using Redis for session storage
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379'))
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_KEY_PREFIX'] = 'super_sudoku:'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Enable CORS for web and mobile clients
CORS(app, supports_credentials=True, origins=['*'])

# Initialize session
Session(app)

# Global AI instance cache per user
ai_instances = {}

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
    
    def add_chat_message(self, role, message):
        self.chat_history.append({
            'role': role,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        self.last_activity = datetime.now()
    
    def set_puzzle(self, puzzle, solution):
        self.current_puzzle = puzzle
        self.current_solution = solution
        self.puzzle_state = [row[:] for row in puzzle.board]  # Deep copy
        self.last_activity = datetime.now()
    
    def update_puzzle_state(self, board):
        self.puzzle_state = [row[:] for row in board]
        self.last_activity = datetime.now()
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'chat_history': self.chat_history,
            'current_puzzle': self.current_puzzle.board if self.current_puzzle else None,
            'current_solution': self.current_solution.board if self.current_solution else None,
            'puzzle_state': self.puzzle_state,
            'theme': self.theme,
            'created_at': self.created_at.isoformat(),
            'last_activity': self.last_activity.isoformat()
        }

# In-memory session storage (for development - use Redis/database in production)
user_sessions = {}

def get_or_create_session(user_id=None):
    """Get existing user session or create a new one"""
    if not user_id:
        user_id = str(uuid.uuid4())
    
    if user_id not in user_sessions:
        user_sessions[user_id] = UserSession(user_id)
    
    return user_sessions[user_id]

def get_ai_instance(user_id):
    """Get or create AI instance for user"""
    if not AI_AVAILABLE:
        return None
    
    if user_id not in ai_instances:
        try:
            ai_instances[user_id] = SudokuAI()
        except Exception as e:
            print(f"Failed to create AI instance for user {user_id}: {e}")
            return None
    
    return ai_instances[user_id]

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
    session = get_or_create_session(user_id)
    
    return jsonify({
        'user_id': user_id,
        'session_created': True,
        'ai_available': AI_AVAILABLE
    })

@app.route('/api/session/<user_id>', methods=['GET'])
def get_session(user_id):
    """Get user session data"""
    session = get_or_create_session(user_id)
    return jsonify(session.to_dict())

@app.route('/api/puzzle/new', methods=['POST'])
def generate_puzzle():
    """Generate a new Sudoku puzzle"""
    data = request.json
    user_id = data.get('user_id')
    difficulty = data.get('difficulty', 0.5)  # Default medium difficulty
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    session = get_or_create_session(user_id)
    
    try:
        # Generate new puzzle with random seed
        puzzle = Sudoku(3, seed=randint(1, 100000)).difficulty(difficulty)
        solution = puzzle.solve()
        
        # Store in session
        session.set_puzzle(puzzle, solution)
        
        return jsonify({
            'puzzle': puzzle.board,
            'difficulty': difficulty,
            'generated_at': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to generate puzzle: {str(e)}'}), 500

@app.route('/api/puzzle/validate', methods=['POST'])
def validate_move():
    """Validate a Sudoku move"""
    data = request.json
    user_id = data.get('user_id')
    row = data.get('row')
    col = data.get('col')
    value = data.get('value')
    board = data.get('board')
    
    if not all([user_id, row is not None, col is not None, value is not None, board]):
        return jsonify({'error': 'Missing required parameters'}), 400
    
    session = get_or_create_session(user_id)
    
    # Update puzzle state
    session.update_puzzle_state(board)
    
    # Validate move using Sudoku rules
    is_valid = validate_sudoku_move(board, row, col, value)
    
    return jsonify({
        'valid': is_valid,
        'row': row,
        'col': col,
        'value': value
    })

def validate_sudoku_move(board, row, col, value):
    """Validate if a move is valid according to Sudoku rules"""
    if value == 0:  # Empty cell is always valid
        return True
    
    # Check row
    for c in range(9):
        if c != col and board[row][c] == value:
            return False
    
    # Check column
    for r in range(9):
        if r != row and board[r][col] == value:
            return False
    
    # Check 3x3 box
    box_row, box_col = 3 * (row // 3), 3 * (col // 3)
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if (r != row or c != col) and board[r][c] == value:
                return False
    
    return True

@app.route('/api/puzzle/check-completion', methods=['POST'])
def check_completion():
    """Check if puzzle is completed correctly"""
    data = request.json
    user_id = data.get('user_id')
    board = data.get('board')
    
    if not user_id or not board:
        return jsonify({'error': 'Missing required parameters'}), 400
    
    session = get_or_create_session(user_id)
    session.update_puzzle_state(board)
    
    # Check if all cells are filled
    is_complete = True
    for row in board:
        for cell in row:
            if cell is None or cell == 0:
                is_complete = False
                break
        if not is_complete:
            break
    
    # Check if solution is correct
    is_correct = True
    if is_complete:
        for i in range(9):
            for j in range(9):
                if not validate_sudoku_move(board, i, j, board[i][j]):
                    is_correct = False
                    break
            if not is_correct:
                break
    
    return jsonify({
        'complete': is_complete,
        'correct': is_correct
    })

@app.route('/api/hint', methods=['POST'])
def get_hint():
    """Get AI hint for the puzzle"""
    if not AI_AVAILABLE:
        return jsonify({'error': 'AI features not available'}), 503
    
    data = request.json
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    session = get_or_create_session(user_id)
    ai = get_ai_instance(user_id)
    
    if not ai:
        return jsonify({'error': 'Failed to initialize AI'}), 500
    
    if not session.current_puzzle or not session.current_solution:
        return jsonify({'error': 'No active puzzle found'}), 400
    
    try:
        current_board = session.puzzle_state or session.current_puzzle.board
        solution_board = session.current_solution.board
        
        hint_data = ai.get_hint_with_position(current_board, solution_board)
        
        # Add to chat history
        session.add_chat_message('system', f'Hint provided: {hint_data}')
        
        return jsonify({
            'hint': hint_data,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to get hint: {str(e)}'}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat with AI assistant"""
    if not AI_AVAILABLE:
        return jsonify({'error': 'AI features not available'}), 503
    
    data = request.json
    user_id = data.get('user_id')
    message = data.get('message')
    
    if not user_id or not message:
        return jsonify({'error': 'User ID and message required'}), 400
    
    session = get_or_create_session(user_id)
    ai = get_ai_instance(user_id)
    
    if not ai:
        return jsonify({'error': 'Failed to initialize AI'}), 500
    
    try:
        # Add user message to history
        session.add_chat_message('user', message)
        
        # Get current puzzle context
        current_board = session.puzzle_state or (session.current_puzzle.board if session.current_puzzle else None)
        solution_board = session.current_solution.board if session.current_solution else None
        
        # Get AI response
        response = ai.chat(message, current_board, solution_board)
        
        # Add AI response to history
        session.add_chat_message('assistant', response)
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': f'Chat error: {str(e)}'}), 500

@app.route('/api/chat/history/<user_id>', methods=['GET'])
def get_chat_history(user_id):
    """Get chat history for user"""
    session = get_or_create_session(user_id)
    return jsonify({
        'chat_history': session.chat_history,
        'user_id': user_id
    })

@app.route('/api/chat/clear/<user_id>', methods=['POST'])
def clear_chat_history(user_id):
    """Clear chat history for user"""
    session = get_or_create_session(user_id)
    session.chat_history = []
    return jsonify({'cleared': True})

@app.route('/api/theme', methods=['POST'])
def set_theme():
    """Set user theme preference"""
    data = request.json
    user_id = data.get('user_id')
    theme = data.get('theme', 'classic')
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    session = get_or_create_session(user_id)
    session.theme = theme
    
    return jsonify({
        'theme': theme,
        'updated': True
    })

@app.route('/api/theme/<user_id>', methods=['GET'])
def get_theme(user_id):
    """Get user theme preference"""
    session = get_or_create_session(user_id)
    return jsonify({
        'theme': session.theme,
        'user_id': user_id
    })

@app.route('/api/themes', methods=['GET'])
def get_available_themes():
    """Get list of available themes"""
    themes = {
        'classic': 'Classic Light',
        'dark': 'Dark Mode',
        'ocean': 'Ocean Blue',
        'sunset': 'Warm Sunset',
        'purple': 'Purple Dream',
        'botanica': 'Botanica',
        'garden': 'Garden',
        'daydream': 'Daydream',
        'cyber': 'Cyber'
    }
    return jsonify({'themes': themes})

# Clean up old sessions periodically
@app.before_request
def cleanup_sessions():
    """Clean up old inactive sessions"""
    current_time = datetime.now()
    cutoff_time = current_time - timedelta(hours=24)  # Remove sessions older than 24 hours
    
    sessions_to_remove = []
    for user_id, session in user_sessions.items():
        if session.last_activity < cutoff_time:
            sessions_to_remove.append(user_id)
    
    for user_id in sessions_to_remove:
        if user_id in user_sessions:
            del user_sessions[user_id]
        if user_id in ai_instances:
            del ai_instances[user_id]

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)