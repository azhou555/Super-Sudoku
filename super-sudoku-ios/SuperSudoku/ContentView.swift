import SwiftUI
import Combine

struct ContentView: View {
    @StateObject private var apiService = APIService.shared
    @StateObject private var themeService = ThemeService.shared
    @State private var gameState = GameState()
    @State private var showingSettings = false
    @State private var showingAIAssistant = false
    
    private var cancellables = Set<AnyCancellable>()
    
    var body: some View {
        NavigationView {
            GeometryReader { geometry in
                VStack(spacing: 0) {
                    // Status Bar
                    statusBar
                    
                    if geometry.size.width > geometry.size.height {
                        // Landscape layout
                        landscapeLayout
                    } else {
                        // Portrait layout
                        portraitLayout
                    }
                }
                .background(themeService.currentTheme.colors_ui.mainBackground)
                .onAppear {
                    initializeApp()
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Menu {
                        difficultyMenu
                        Divider()
                        gameModeMenu
                    } label: {
                        Label("New Game", systemImage: "plus.circle")
                    }
                }
                
                ToolbarItem(placement: .navigationBarTrailing) {
                    HStack {
                        Button(action: { showingAIAssistant.toggle() }) {
                            Label("AI Assistant", systemImage: "bubble.left.and.bubble.right")
                        }
                        
                        Button(action: { showingSettings.toggle() }) {
                            Label("Settings", systemImage: "gear")
                        }
                    }
                }
            }
            .sheet(isPresented: $showingSettings) {
                SettingsView(themeService: themeService)
            }
            .sheet(isPresented: $showingAIAssistant) {
                NavigationView {
                    AIAssistantView(theme: themeService.currentTheme.colors_ui)
                        .navigationTitle("AI Assistant")
                        .navigationBarTitleDisplayMode(.inline)
                        .toolbar {
                            ToolbarItem(placement: .navigationBarTrailing) {
                                Button("Done") {
                                    showingAIAssistant = false
                                }
                            }
                        }
                }
            }
        }
        .navigationViewStyle(StackNavigationViewStyle())
    }
    
    // MARK: - Layout Views
    
    private var statusBar: some View {
        HStack {
            Text(gameState.statusMessage)
                .font(.caption)
                .foregroundColor(themeService.currentTheme.colors_ui.aiLabel)
            
            Spacer()
            
            if let completionTime = gameState.completionTime {
                Text("Time: \(formatTime(completionTime))")
                    .font(.caption)
                    .foregroundColor(themeService.currentTheme.colors_ui.aiLabel)
            }
        }
        .padding(.horizontal)
        .padding(.vertical, 8)
        .background(themeService.currentTheme.colors_ui.widgetBackground)
        .overlay(
            Rectangle()
                .fill(themeService.currentTheme.colors_ui.borderThin)
                .frame(height: 1),
            alignment: .bottom
        )
    }
    
    private var portraitLayout: some View {
        VStack(spacing: 16) {
            Spacer()
            
            // Sudoku Grid
            sudokuGrid
                .padding(.horizontal)
            
            // Number Input
            NumberInputView(
                selectedNumber: gameState.selectedNumber,
                theme: themeService.currentTheme.colors_ui,
                onNumberSelected: selectNumber,
                onClear: clearNumberSelection
            )
            .padding(.horizontal)
            
            Spacer()
        }
    }
    
    private var landscapeLayout: some View {
        HStack(spacing: 16) {
            VStack {
                Spacer()
                
                // Sudoku Grid
                sudokuGrid
                
                Spacer()
            }
            
            VStack(spacing: 16) {
                // Number Input
                NumberInputView(
                    selectedNumber: gameState.selectedNumber,
                    theme: themeService.currentTheme.colors_ui,
                    onNumberSelected: selectNumber,
                    onClear: clearNumberSelection
                )
                
                Spacer()
            }
            .frame(maxWidth: 250)
        }
        .padding()
    }
    
    private var sudokuGrid: some View {
        SudokuGridView(
            board: gameState.currentBoard,
            selectedCell: gameState.selectedCell,
            selectedNumber: gameState.selectedNumber,
            hintCells: gameState.hintCells,
            errorCells: gameState.errorCells,
            theme: themeService.currentTheme.colors_ui,
            onCellTap: onCellTap,
            onCellLongPress: onCellLongPress
        )
    }
    
    // MARK: - Menu Views
    
    private var difficultyMenu: some View {
        Group {
            ForEach(GameDifficulty.allCases, id: \.self) { difficulty in
                Button(action: {
                    generatePuzzle(difficulty: difficulty)
                }) {
                    Label(difficulty.displayName, systemImage: "doc.badge.plus")
                }
                .disabled(gameState.isLoading)
            }
        }
    }
    
    private var gameModeMenu: some View {
        Group {
            Button(action: {
                gameState.gameMode = .classic
            }) {
                Label("Classic", systemImage: gameState.gameMode == .classic ? "checkmark" : "")
            }
            
            Button(action: {
                gameState.gameMode = .autocheck
            }) {
                Label("Autocheck", systemImage: gameState.gameMode == .autocheck ? "checkmark" : "")
            }
        }
    }
    
    // MARK: - Game Actions
    
    private func initializeApp() {
        if !apiService.hasActiveSession {
            createSession()
        } else {
            generatePuzzle(difficulty: .medium)
        }
    }
    
    private func createSession() {
        gameState.isLoading = true
        gameState.statusMessage = "Initializing session..."
        
        apiService.createSession()
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    if case .failure(let error) = completion {
                        gameState.isLoading = false
                        gameState.statusMessage = "Failed to create session: \(error.localizedDescription)"
                    }
                },
                receiveValue: { response in
                    gameState.statusMessage = "Session created. AI \(response.aiAvailable ? "available" : "unavailable")."
                    generatePuzzle(difficulty: .medium)
                }
            )
            .store(in: &gameState.cancellables)
    }
    
    private func generatePuzzle(difficulty: GameDifficulty) {
        gameState.isLoading = true
        gameState.statusMessage = "Generating \(difficulty.displayName.lowercased()) puzzle..."
        gameState.resetPuzzle()
        
        apiService.generatePuzzle(difficulty: difficulty.rawValue)
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    gameState.isLoading = false
                    if case .failure(let error) = completion {
                        gameState.statusMessage = "Failed to generate puzzle: \(error.localizedDescription)"
                    }
                },
                receiveValue: { response in
                    gameState.currentBoard = SudokuBoard(
                        cells: response.puzzle,
                        originalBoard: response.puzzle
                    )
                    gameState.startTime = Date()
                    gameState.statusMessage = "New \(difficulty.displayName.lowercased()) puzzle generated."
                }
            )
            .store(in: &gameState.cancellables)
    }
    
    private func onCellTap(row: Int, col: Int) {
        // If in number selection mode, try to enter the number
        if let selectedNumber = gameState.selectedNumber {
            let originalValue = gameState.currentBoard.originalBoard[row][col]
            let cellKey = "\(row)-\(col)"
            
            // Only allow input in empty cells or user-filled cells
            if originalValue == 0 && !gameState.hintCells.contains(cellKey) {
                updateCell(row: row, col: col, value: selectedNumber)
            }
        } else {
            // Select or deselect cell
            if gameState.selectedCell?.row == row && gameState.selectedCell?.col == col {
                gameState.selectedCell = nil
            } else {
                gameState.selectedCell = (row: row, col: col)
                gameState.selectedNumber = nil
            }
        }
    }
    
    private func onCellLongPress(row: Int, col: Int) {
        let originalValue = gameState.currentBoard.originalBoard[row][col]
        let cellKey = "\(row)-\(col)"
        
        // Only allow clearing user-entered cells
        if originalValue == 0 && !gameState.hintCells.contains(cellKey) {
            updateCell(row: row, col: col, value: 0)
        }
    }
    
    private func updateCell(row: Int, col: Int, value: Int) {
        gameState.currentBoard.cells[row][col] = value
        
        let cellKey = "\(row)-\(col)"
        gameState.errorCells.remove(cellKey)
        
        // In autocheck mode, validate the move
        if gameState.gameMode == .autocheck && value != 0 {
            apiService.validateMove(row: row, col: col, value: value, board: gameState.currentBoard.cells)
                .receive(on: DispatchQueue.main)
                .sink(
                    receiveCompletion: { _ in },
                    receiveValue: { response in
                        if !response.valid {
                            gameState.errorCells.insert(cellKey)
                        }
                    }
                )
                .store(in: &gameState.cancellables)
        }
        
        // Check for completion
        checkPuzzleCompletion()
    }
    
    private func selectNumber(_ number: Int) {
        if gameState.selectedNumber == number {
            clearNumberSelection()
        } else {
            gameState.selectedNumber = number
            gameState.selectedCell = nil
        }
    }
    
    private func clearNumberSelection() {
        gameState.selectedNumber = nil
    }
    
    private func checkPuzzleCompletion() {
        guard gameState.currentBoard.isComplete() else { return }
        
        apiService.checkCompletion(board: gameState.currentBoard.cells)
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { _ in },
                receiveValue: { response in
                    if response.correct {
                        gameState.completionTime = Date().timeIntervalSince(gameState.startTime ?? Date())
                        gameState.statusMessage = "Congratulations! Puzzle solved correctly!"
                    } else {
                        gameState.statusMessage = "Puzzle complete but has errors. Please review."
                    }
                    
                    // Show completion animation
                    if let gridView = sudokuGrid as? SudokuGridView {
                        gridView.showCompletionAnimation(isCorrect: response.correct)
                    }
                }
            )
            .store(in: &gameState.cancellables)
    }
    
    private func formatTime(_ timeInterval: TimeInterval) -> String {
        let minutes = Int(timeInterval) / 60
        let seconds = Int(timeInterval) % 60
        return String(format: "%d:%02d", minutes, seconds)
    }
}

// MARK: - Game State

class GameState: ObservableObject {
    @Published var currentBoard = SudokuBoard(
        cells: Array(repeating: Array(repeating: 0, count: 9), count: 9),
        originalBoard: Array(repeating: Array(repeating: 0, count: 9), count: 9)
    )
    @Published var selectedCell: (row: Int, col: Int)?
    @Published var selectedNumber: Int?
    @Published var hintCells = Set<String>()
    @Published var errorCells = Set<String>()
    @Published var gameMode: GameMode = .classic
    @Published var isLoading = false
    @Published var statusMessage = "Welcome to Super Sudoku"
    @Published var completionTime: TimeInterval?
    @Published var startTime: Date?
    
    var cancellables = Set<AnyCancellable>()
    
    func resetPuzzle() {
        selectedCell = nil
        selectedNumber = nil
        hintCells.removeAll()
        errorCells.removeAll()
        completionTime = nil
        startTime = nil
    }
}

// MARK: - Settings View

struct SettingsView: View {
    @ObservedObject var themeService: ThemeService
    @Environment(\.presentationMode) var presentationMode
    
    var body: some View {
        NavigationView {
            Form {
                Section(header: Text("Theme")) {
                    ForEach(themeService.availableThemes, id: \.name) { theme in
                        Button(action: {
                            themeService.setTheme(theme.name)
                        }) {
                            HStack {
                                Text(theme.displayName)
                                    .foregroundColor(.primary)
                                Spacer()
                                if themeService.currentTheme.name == theme.name {
                                    Image(systemName: "checkmark")
                                        .foregroundColor(.accentColor)
                                }
                            }
                        }
                    }
                }
                
                Section(header: Text("About")) {
                    HStack {
                        Text("Version")
                        Spacer()
                        Text("1.0.0")
                            .foregroundColor(.secondary)
                    }
                }
            }
            .navigationTitle("Settings")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Done") {
                        presentationMode.wrappedValue.dismiss()
                    }
                }
            }
        }
    }
}

#Preview {
    ContentView()
}