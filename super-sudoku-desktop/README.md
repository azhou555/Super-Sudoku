# Super Sudoku Desktop Application

The original PyQt6-based desktop application featuring local puzzle generation and AI assistance.

## Features

- **Local Puzzle Generation**: Uses py-sudoku library for offline puzzle creation
- **AI Assistant (Arlo)**: OpenAI GPT-4 powered assistant with RAG system
- **9 Beautiful Themes**: Complete theme system with instant switching
- **Multiple Difficulty Levels**: Easy, Medium, Hard, and Expert puzzles
- **Two Game Modes**: Classic and Autocheck with real-time validation
- **Keyboard Navigation**: Full keyboard support for efficient gameplay
- **Local Configuration**: Settings and themes stored locally

## Installation

### Quick Setup
```bash
# Install minimal dependencies (recommended)
pip install -r requirements_minimal.txt

# Or install with AI features
pip install -r requirements_build.txt
```

### AI Features Setup (Optional)
To enable Arlo AI assistant:

1. **Get OpenAI API Key**: Sign up at https://openai.com/api/
2. **Configure API Key**: 
   - Run the app and go to Settings
   - Enter your OpenAI API key
   - Or set environment variable: `export OPENAI_API_KEY=your_key_here`

## Running the Application

### Standard Launch
```bash
python app.py
```

### Alternative Launch
```bash
python run_app.py
```

## Building Executables

### Windows
```bash
python build_optimized.py
# Or use PyInstaller directly:
pyinstaller SuperSudoku.spec
```

### macOS
```bash
python build_optimized.py
# Or use PyInstaller directly:
pyinstaller SuperSudoku_macOS.spec
```

See `BUILD_OPTIMIZED.md` for detailed build instructions.

## Project Structure

```
super-sudoku-desktop/
├── app.py                    # Main application entry point
├── run_app.py               # Alternative launcher
├── config.py                # Configuration management
├── model.py                 # AI assistant implementation
├── square.py                # Sudoku cell component
├── themes.py                # Theme system and color definitions
├── settings_dialog.py       # Settings UI dialog
├── difficulty_dialog.py     # Custom difficulty selection
├── requirements_minimal.txt # Core dependencies
├── requirements_build.txt   # Full dependencies with AI
├── build_config.py         # Build configuration
├── build_optimized.py      # Optimized build script
├── SuperSudoku.spec        # PyInstaller spec for Windows
├── SuperSudoku_macOS.spec  # PyInstaller spec for macOS
├── install_ai_deps.*       # AI dependency installers
└── README.md               # This file
```

## Configuration

### Settings Location
- **Windows**: `%APPDATA%/SuperSudoku/config.json`
- **macOS**: `~/Library/Application Support/SuperSudoku/config.json`
- **Linux**: `~/.config/SuperSudoku/config.json`

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key for AI features
- `API_KEY`: Legacy API key variable (still supported)

## Controls

### Mouse
- **Click**: Select cell
- **Right-click**: Clear cell
- **Number keys (1-9)**: Enter numbers
- **Delete/Backspace**: Clear selected cell
- **Arrow keys**: Navigate cells
- **Escape**: Clear selections

### Menu
- **New**: Generate puzzles of different difficulties
- **Mode**: Switch between Classic and Autocheck modes
- **Settings**: Configure API key and preferences

## Themes

The desktop application includes 9 built-in themes:
- **Classic Light**: Traditional light theme
- **Dark Mode**: Modern dark interface
- **Ocean Blue**: Calming blue tones
- **Warm Sunset**: Orange and warm colors
- **Purple Dream**: Rich purple palette
- **Botanica**: Dark green nature theme
- **Garden**: Light green botanical theme
- **Daydream**: Purple and pink fantasy
- **Cyber**: Neon green tech theme

## AI Assistant (Arlo)

### Features
- **Intelligent Hints**: Get specific move suggestions with explanations
- **Strategy Education**: Learn advanced Sudoku solving techniques
- **Interactive Chat**: Ask questions about the current puzzle
- **Context Awareness**: AI understands your current game state

### Requirements
- OpenAI API key
- Internet connection
- `solving_sudoku.pdf` file (included) for enhanced AI responses

## Troubleshooting

### Common Issues

**AI Features Not Working**
- Verify OpenAI API key is set correctly
- Check internet connection
- Ensure `solving_sudoku.pdf` is in the application directory

**Theme Not Applying**
- Restart the application
- Check settings file permissions
- Reset to default theme in Settings

**Performance Issues**
- Disable AI features if not needed
- Close other applications
- Check system requirements

### Dependencies Issues
```bash
# Reinstall dependencies
pip uninstall -r requirements_minimal.txt -y
pip install -r requirements_minimal.txt

# For AI features
pip install -r requirements_build.txt
```

## Development

### Code Style
- Follow PEP 8 guidelines
- Use type hints where applicable
- Maintain compatibility with PyQt6

### Testing
```bash
# Run the application in debug mode
python app.py
```

### Contributing
This is part of the larger Super Sudoku cross-platform project. See the main project README for contribution guidelines.

## Cross-Platform Integration

The desktop application can work alongside the web and mobile versions:

1. **Standalone Mode**: Full offline functionality (current default)
2. **API Mode**: Connect to Flask API backend for cross-platform features

To enable API mode, modify the configuration to point to your Flask API endpoint.

## License

This project is licensed under the MIT License. See the main project LICENSE file for details.

---

**Enjoy playing Super Sudoku! 🧩**