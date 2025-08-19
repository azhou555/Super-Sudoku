import Foundation

// MARK: - Core Data Models

struct SudokuBoard {
    var cells: [[Int]]
    var originalBoard: [[Int]]
    
    init(cells: [[Int]], originalBoard: [[Int]]? = nil) {
        self.cells = cells
        self.originalBoard = originalBoard ?? cells.map { $0.map { $0 } }
    }
    
    func isValidMove(row: Int, col: Int, value: Int) -> Bool {
        guard value >= 1 && value <= 9 else { return false }
        
        // Check row
        for c in 0..<9 {
            if c != col && cells[row][c] == value {
                return false
            }
        }
        
        // Check column
        for r in 0..<9 {
            if r != row && cells[r][col] == value {
                return false
            }
        }
        
        // Check 3x3 box
        let boxRow = (row / 3) * 3
        let boxCol = (col / 3) * 3
        
        for r in boxRow..<(boxRow + 3) {
            for c in boxCol..<(boxCol + 3) {
                if (r != row || c != col) && cells[r][c] == value {
                    return false
                }
            }
        }
        
        return true
    }
    
    func isComplete() -> Bool {
        return cells.allSatisfy { row in
            row.allSatisfy { $0 != 0 }
        }
    }
    
    func isCorrect() -> Bool {
        guard isComplete() else { return false }
        
        for row in 0..<9 {
            for col in 0..<9 {
                if !isValidMove(row: row, col: col, value: cells[row][col]) {
                    return false
                }
            }
        }
        return true
    }
}

struct SudokuCell {
    let row: Int
    let col: Int
    var value: Int
    let isGiven: Bool
    var isSelected: Bool = false
    var isHighlighted: Bool = false
    var isHint: Bool = false
    var isError: Bool = false
    
    var cellKey: String {
        return "\(row)-\(col)"
    }
}

// MARK: - API Models

struct SessionResponse: Codable {
    let userId: String
    let sessionCreated: Bool
    let aiAvailable: Bool
    
    enum CodingKeys: String, CodingKey {
        case userId = "user_id"
        case sessionCreated = "session_created"
        case aiAvailable = "ai_available"
    }
}

struct PuzzleResponse: Codable {
    let puzzle: [[Int]]
    let difficulty: Double
    let generatedAt: String
    
    enum CodingKeys: String, CodingKey {
        case puzzle
        case difficulty
        case generatedAt = "generated_at"
    }
}

struct HintData: Codable {
    let row: Int?
    let col: Int?
    let value: Int?
    let explanation: String
}

struct HintResponse: Codable {
    let hint: HintData
    let timestamp: String
}

struct ChatMessage: Codable, Identifiable {
    let id = UUID()
    let role: String
    let message: String
    let timestamp: String
    
    enum CodingKeys: String, CodingKey {
        case role, message, timestamp
    }
}

struct ChatResponse: Codable {
    let response: String
    let timestamp: String
}

struct ValidationResponse: Codable {
    let valid: Bool
    let row: Int
    let col: Int
    let value: Int
}

struct CompletionResponse: Codable {
    let complete: Bool
    let correct: Bool
}

struct UserSession: Codable {
    let userId: String
    let chatHistory: [ChatMessage]
    let currentPuzzle: [[Int]]?
    let currentSolution: [[Int]]?
    let puzzleState: [[Int]]?
    let theme: String
    let createdAt: String
    let lastActivity: String
    
    enum CodingKeys: String, CodingKey {
        case userId = "user_id"
        case chatHistory = "chat_history"
        case currentPuzzle = "current_puzzle"
        case currentSolution = "current_solution"
        case puzzleState = "puzzle_state"
        case theme
        case createdAt = "created_at"
        case lastActivity = "last_activity"
    }
}

// MARK: - Theme Models

struct ThemeColors {
    let mainBackground: String
    let widgetBackground: String
    let cellNormal: String
    let cellSelected: String
    let cellHighlighted: String
    let cellHint: String
    let cellError: String
    let textGiven: String
    let textUser: String
    let textSelected: String
    let textHighlighted: String
    let textHint: String
    let textError: String
    let borderThick: String
    let borderThin: String
    let successText: String
    let errorText: String
    let aiLabel: String
    let aiStatusNormal: String
    let aiStatusError: String
    let aiStatusSuccess: String
    let aiStatusWarning: String
    let buttonBackground: String
    let buttonText: String
    let buttonHover: String
    let inputBackground: String
    let inputText: String
    let inputBorder: String
}

struct Theme {
    let name: String
    let displayName: String
    let colors: ThemeColors
}

// MARK: - Game State

enum GameMode {
    case classic
    case autocheck
    
    var displayName: String {
        switch self {
        case .classic:
            return "Classic"
        case .autocheck:
            return "Autocheck"
        }
    }
}

enum GameDifficulty: Double, CaseIterable {
    case easy = 0.2
    case medium = 0.5
    case hard = 0.7
    case expert = 0.85
    
    var displayName: String {
        switch self {
        case .easy:
            return "Easy"
        case .medium:
            return "Medium"
        case .hard:
            return "Hard"
        case .expert:
            return "Expert"
        }
    }
}