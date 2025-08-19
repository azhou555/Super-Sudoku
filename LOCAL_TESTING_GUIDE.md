# Local Testing Guide - Super Sudoku Cross-Platform

This guide walks you through testing all platforms locally in the correct order.

## 🗂️ Testing Order

**Recommended testing sequence:**
1. **Desktop App** (standalone, works immediately)
2. **Flask API Backend** (required for web/mobile)
3. **Web Application** (requires API)
4. **iOS Application** (requires API)

---

## 🖥️ 1. Desktop Application (Standalone)

The desktop app works completely offline and is the easiest to test first.

### Setup & Run
```bash
cd "Super Sudoku/super-sudoku-desktop"

# Install dependencies
pip install -r requirements_minimal.txt

# Run the app
python app.py
```

### What to Test
- ✅ **Puzzle Generation**: Try Easy, Medium, Hard, Expert difficulties
- ✅ **Game Modes**: Switch between Classic and Autocheck modes
- ✅ **Themes**: Test all 9 themes (Classic, Dark, Ocean, etc.)
- ✅ **Controls**: Keyboard input (1-9, arrows, delete) and mouse clicks
- ✅ **AI Features** (if OpenAI key configured):
  - Get hints
  - Chat with Arlo
  - Strategy explanations

### Expected Results
- App launches with a medium difficulty puzzle
- All UI controls respond smoothly
- Themes switch instantly
- Puzzle completion shows celebration animation

---

## 🔌 2. Flask API Backend

The backend API is required for web and mobile platforms.

### Prerequisites
```bash
# Install Redis (required for session storage)
# Windows (with Chocolatey):
choco install redis-64

# macOS:
brew install redis

# Ubuntu/Linux:
sudo apt install redis-server
```

### Setup & Run
```bash
cd "Super Sudoku/flask_api"

# Option 1: Install with AI features (recommended)
pip install -r requirements.txt

# Option 2: Install minimal (no AI features)
# pip install -r requirements_minimal.txt

# Configure environment
cp .env.example .env

# Edit .env file and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
# SECRET_KEY=your-secret-key
```

### Start Services
```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Flask API
python app.py
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:5000/api/health

# Create session
curl -X POST http://localhost:5000/api/session

# Generate puzzle (replace USER_ID with response from above)
curl -X POST http://localhost:5000/api/puzzle/new \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USER_ID","difficulty":0.5}'
```

### Expected Results
- Redis starts without errors
- Flask API runs on `http://localhost:5000`
- Health check returns `{"status": "healthy", "ai_available": true}`
- Session creation returns a user ID
- Puzzle generation returns a 9x9 grid

---

## 🌐 3. Web Application (Angular)

### Prerequisites
```bash
# Install Node.js (if not already installed)
# Download from: https://nodejs.org/

# Verify installation
node --version  # Should be 16+
npm --version
```

### Setup & Run
```bash
cd "Super Sudoku/super-sudoku-web"

# Install dependencies
npm install

# Start development server
npm start
```

### Access & Test
1. **Open Browser**: Navigate to `http://localhost:4200`
2. **API Connection**: Ensure Flask API is running on `http://localhost:5000`

### What to Test
- ✅ **Session Creation**: Should automatically create session on load
- ✅ **Puzzle Generation**: Click Easy/Medium/Hard/Expert buttons
- ✅ **Number Input**: Click numbers 1-9 in the number panel
- ✅ **Cell Interaction**: Click cells to select, right-click to clear
- ✅ **Game Modes**: Switch between Classic and Autocheck
- ✅ **Themes**: Test all theme options in dropdown
- ✅ **AI Assistant**: Get hints and chat (if API key configured)
- ✅ **Responsive Design**: Resize browser window
- ✅ **Mobile View**: Use browser dev tools to simulate mobile

### Expected Results
- Page loads without console errors
- Status shows "Session created. AI available/unavailable"
- All interactions work smoothly
- Themes apply instantly across the entire interface
- Number selection highlights matching cells

### Troubleshooting Web App
```bash
# If API connection fails, check:
# 1. Flask API is running on localhost:5000
# 2. CORS is enabled in Flask (should be by default)
# 3. No firewall blocking connections

# Clear browser cache if issues persist
# Open Dev Tools (F12) → Application → Clear Storage
```

---

## 📱 4. iOS Application (SwiftUI)

### Prerequisites
- **macOS** with Xcode 15.0+
- **iOS Simulator** or physical iOS device
- **Flask API** running on localhost:5000

### Setup
1. **Open Project**:
   ```bash
   cd "Super Sudoku/super-sudoku-ios"
   open SuperSudoku.xcodeproj
   ```

2. **Configure API Endpoint** (if needed):
   - Open `SuperSudoku/Services/APIService.swift`
   - Update `baseURL` if your API runs on different port:
   ```swift
   private let baseURL = "http://localhost:5000/api"
   ```

### Run & Test
1. **Select Target**: Choose iOS Simulator or connected device
2. **Build & Run**: Press ⌘+R or click the play button
3. **Network Permissions**: Allow network access when prompted

### What to Test
- ✅ **Session Creation**: App should connect to API automatically
- ✅ **Mobile Number Input**: Tap numbers 1-9 in the grid at bottom
- ✅ **Touch Controls**: Tap cells to select, long-press to clear
- ✅ **Puzzle Generation**: Use menu to generate different difficulties
- ✅ **Haptic Feedback**: Feel vibrations on supported devices
- ✅ **Orientation**: Rotate device between portrait and landscape
- ✅ **Themes**: Test theme switching in settings
- ✅ **AI Assistant**: Open AI sheet, get hints, chat
- ✅ **Visual Feedback**: Completion animations, error highlighting

### Expected Results
- App launches and connects to API
- Mobile number input appears at bottom of screen
- Touch interactions feel responsive
- Haptic feedback on button presses
- Smooth animations and transitions
- Consistent theme appearance with web version

### Troubleshooting iOS App
```bash
# If API connection fails:
# 1. Ensure Flask API allows connections from iOS Simulator
# 2. Check iOS Simulator network settings
# 3. Try using actual IP address instead of localhost:

# Find your IP address:
ipconfig getifaddr en0  # macOS
ipconfig               # Windows

# Update APIService.swift:
# private let baseURL = "http://192.168.1.XXX:5000/api"
```

---

## 🧪 Cross-Platform Testing Scenarios

### Test Session Continuity
1. **Start Chat**: Begin conversation with Arlo on web app
2. **Switch Platform**: Open iOS app with same API backend
3. **Check History**: Verify chat history appears on mobile
4. **Continue Chat**: Add more messages and verify sync

### Test Theme Consistency
1. **Set Theme**: Choose "Dark Mode" on web app
2. **Compare Colors**: Open desktop app and set same theme
3. **Visual Check**: Colors should be nearly identical across platforms
4. **Mobile Verify**: iOS app should show consistent appearance

### Test Puzzle Sync
1. **Generate Puzzle**: Create puzzle on one platform
2. **Play Partially**: Fill in some numbers
3. **Note**: Current implementation doesn't sync puzzle state (by design)
4. **Each Platform**: Maintains its own puzzle instance

---

## 🔍 Common Issues & Solutions

### Dependency Installation Issues

**Flask API Dependency Conflicts**
```bash
# If you get langchain dependency conflicts:

# Option 1: Install without AI features first
cd flask_api
pip install -r requirements_minimal.txt
python app.py  # Test basic functionality

# Option 2: Use virtual environment (recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Option 3: Update pip and try again
pip install --upgrade pip
pip install -r requirements.txt
```

### API Connection Problems
```bash
# Check if API is running
curl http://localhost:5000/api/health

# Check Redis is running
redis-cli ping  # Should return "PONG"

# Restart services if needed
```

### Port Conflicts
```bash
# If port 5000 is busy, change Flask API port:
# In flask_api/app.py, change:
# app.run(host='0.0.0.0', port=5001, debug=debug)

# Update client endpoints accordingly
```

### OpenAI API Issues
- **Desktop**: Configure in Settings dialog
- **Web/Mobile**: Set in Flask API `.env` file
- **Test**: Try desktop app first to verify API key works

### Theme Not Applying
- **Web**: Check browser console for CSS errors
- **iOS**: Restart app after theme change
- **Desktop**: Themes should apply instantly

---

## ✅ Success Checklist

### Desktop Application
- [ ] App launches without errors
- [ ] Can generate puzzles
- [ ] Themes switch properly
- [ ] Controls respond correctly
- [ ] AI features work (if configured)

### Flask API
- [ ] Health endpoint returns success
- [ ] Can create sessions
- [ ] Puzzle generation works
- [ ] Redis stores session data
- [ ] AI endpoints respond (if configured)

### Web Application
- [ ] Page loads in browser
- [ ] Connects to API successfully
- [ ] All UI interactions work
- [ ] Responsive design functions
- [ ] Themes apply correctly

### iOS Application
- [ ] App builds and runs
- [ ] Connects to API
- [ ] Touch controls work smoothly
- [ ] Mobile number input functions
- [ ] Orientation changes work
- [ ] Native iOS features work (haptics, etc.)

---

## 🚀 Next Steps

Once local testing is complete:

1. **Production Deployment**: Deploy Flask API to cloud service
2. **Web Hosting**: Deploy Angular app to Netlify/Vercel
3. **iOS App Store**: Prepare for TestFlight/App Store submission
4. **Testing**: Conduct cross-device testing with real users

---

**Happy Testing! 🧪✨**