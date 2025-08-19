# Super Sudoku Flask API

This Flask API provides backend services for the Super Sudoku web and mobile applications, including AI chat capabilities, puzzle generation, and user session management.

## Features

- **Puzzle Generation**: Create Sudoku puzzles with various difficulty levels
- **AI Assistant**: Chat with Arlo for hints and Sudoku guidance
- **Session Management**: Maintain user sessions with chat history and puzzle state
- **Theme Support**: Store and retrieve user theme preferences
- **Move Validation**: Validate Sudoku moves according to game rules
- **Completion Checking**: Check if puzzles are completed correctly

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   - Copy `.env.example` to `.env`
   - Set your OpenAI API key and other configuration

3. **Redis Setup** (for session storage)
   ```bash
   # Install and start Redis
   # On macOS:
   brew install redis
   brew services start redis
   
   # On Ubuntu:
   sudo apt install redis-server
   sudo systemctl start redis-server
   ```

4. **Copy Sudoku PDF** (for AI assistance)
   - Copy `solving_sudoku.pdf` from the main project directory to the API directory

5. **Run the API**
   ```bash
   python app.py
   ```

## API Endpoints

### Session Management
- `POST /api/session` - Create new user session
- `GET /api/session/<user_id>` - Get session data

### Puzzle Operations
- `POST /api/puzzle/new` - Generate new puzzle
- `POST /api/puzzle/validate` - Validate a move
- `POST /api/puzzle/check-completion` - Check puzzle completion

### AI Features
- `POST /api/hint` - Get AI hint
- `POST /api/chat` - Chat with AI assistant
- `GET /api/chat/history/<user_id>` - Get chat history
- `POST /api/chat/clear/<user_id>` - Clear chat history

### Theme Management
- `GET /api/themes` - Get available themes
- `GET /api/theme/<user_id>` - Get user theme
- `POST /api/theme` - Set user theme

### Utility
- `GET /api/health` - Health check

## Usage Examples

### Create Session and Generate Puzzle
```javascript
// Create session
const sessionResponse = await fetch('/api/session', {method: 'POST'});
const {user_id} = await sessionResponse.json();

// Generate puzzle
const puzzleResponse = await fetch('/api/puzzle/new', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({user_id, difficulty: 0.5})
});
const puzzleData = await puzzleResponse.json();
```

### Chat with AI
```javascript
const chatResponse = await fetch('/api/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    user_id: 'user-id-here',
    message: 'Can you help me solve this puzzle?'
  })
});
const {response} = await chatResponse.json();
```

## Deployment

### Environment Variables
- `OPENAI_API_KEY`: Required for AI features
- `REDIS_URL`: Redis connection URL
- `SECRET_KEY`: Flask secret key for sessions
- `DEBUG`: Set to 'true' for debug mode
- `PORT`: Port number (default: 5000)

### Docker Deployment (Optional)
```dockerfile
FROM python:3.9-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## Security Notes

- API keys are required for AI features
- Sessions expire after 24 hours of inactivity
- CORS is enabled for web/mobile clients
- Use HTTPS in production
- Consider rate limiting for production deployments