# Super Sudoku Project Overview

## Main Features

- **Classic Sudoku Gameplay:** Play standard 9x9 Sudoku puzzles with varying difficulty levels.
- **Custom Puzzle Support:** Import or create your own Sudoku puzzles.
- **Hint System:** Get hints for possible moves without revealing the full solution.
- **Error Highlighting:** Automatically highlights incorrect entries.
- **Timer and Statistics:** Track your solving time and view performance stats.
- **Undo/Redo:** Easily revert or reapply moves.
- **Responsive UI:** Optimized for both desktop and mobile devices.

## Key Controls

- **Mouse Click:** Select a cell to enter a number.
- **Number Keys (1-9):** Input numbers into selected cells.
- **Delete/Backspace:** Clear the selected cell.
- **Hint Button:** Receive a hint for the current puzzle.
- **Undo/Redo Buttons:** Step backward or forward through your moves.
- **Menu:** Access puzzle selection, settings, and statistics.

## Overall Design

Super Sudoku is designed with a clean, intuitive interface focused on usability. The application separates game logic from the user interface, making it easy to extend or modify features. All interactions are accessible via both keyboard and mouse, ensuring a smooth experience for all users. The codebase follows modular principles, with clear separation between puzzle generation, validation, and UI rendering.

## Notes while Generating

Focus on keeping the minimalistic, clean, and fast layout of the app. 
The Flask API should handle all of the AI capabilities and place as little burden as possible on the user to download dependencies, be able to run the commands, etc. 
If an issue arrives or there are any design questions, stop generating and request information/clarification from me, the developer. 