import SwiftUI

struct SudokuGridView: View {
    let board: SudokuBoard
    let selectedCell: (row: Int, col: Int)?
    let selectedNumber: Int?
    let hintCells: Set<String>
    let errorCells: Set<String>
    let theme: UIThemeColors
    
    let onCellTap: (Int, Int) -> Void
    let onCellLongPress: (Int, Int) -> Void
    
    @State private var showCompletionAnimation = false
    @State private var animationType: CompletionAnimationType?
    
    enum CompletionAnimationType {
        case success
        case error
    }
    
    var body: some View {
        VStack(spacing: 2) {
            ForEach(0..<3) { boxRow in
                HStack(spacing: 2) {
                    ForEach(0..<3) { boxCol in
                        VStack(spacing: 1) {
                            ForEach(0..<3) { cellRow in
                                HStack(spacing: 1) {
                                    ForEach(0..<3) { cellCol in
                                        let row = boxRow * 3 + cellRow
                                        let col = boxCol * 3 + cellCol
                                        let cell = createCell(row: row, col: col)
                                        
                                        SudokuCellView(
                                            cell: cell,
                                            theme: theme,
                                            onTap: onCellTap,
                                            onLongPress: onCellLongPress
                                        )
                                        .aspectRatio(1, contentMode: .fit)
                                    }
                                }
                            }
                        }
                        .background(theme.borderThin)
                        .padding(1)
                    }
                }
            }
        }
        .background(theme.borderThick)
        .padding(2)
        .background(theme.widgetBackground)
        .cornerRadius(8)
        .overlay(
            // Completion animation overlay
            completionOverlay
                .opacity(showCompletionAnimation ? 1.0 : 0.0)
                .animation(.easeInOut(duration: 0.3), value: showCompletionAnimation)
        )
    }
    
    private func createCell(row: Int, col: Int) -> SudokuCell {
        let value = board.cells[row][col]
        let isGiven = board.originalBoard[row][col] != 0
        let cellKey = "\(row)-\(col)"
        
        let isSelected = selectedCell?.row == row && selectedCell?.col == col
        let isHighlighted = selectedNumber != nil && value == selectedNumber && value != 0
        let isHint = hintCells.contains(cellKey)
        let isError = errorCells.contains(cellKey)
        
        return SudokuCell(
            row: row,
            col: col,
            value: value,
            isGiven: isGiven,
            isSelected: isSelected,
            isHighlighted: isHighlighted,
            isHint: isHint,
            isError: isError
        )
    }
    
    @ViewBuilder
    private var completionOverlay: some View {
        if showCompletionAnimation {
            Rectangle()
                .fill(overlayBackgroundColor)
                .overlay(
                    VStack {
                        Text(overlayTitle)
                            .font(.title)
                            .fontWeight(.bold)
                            .foregroundColor(overlayTextColor)
                        
                        Text(overlayMessage)
                            .font(.body)
                            .foregroundColor(overlayTextColor)
                            .opacity(0.9)
                    }
                    .padding()
                )
                .cornerRadius(8)
        }
    }
    
    private var overlayBackgroundColor: Color {
        switch animationType {
        case .success:
            return theme.successText.opacity(0.1)
        case .error:
            return theme.errorText.opacity(0.1)
        case .none:
            return Color.clear
        }
    }
    
    private var overlayTextColor: Color {
        switch animationType {
        case .success:
            return theme.successText
        case .error:
            return theme.errorText
        case .none:
            return Color.clear
        }
    }
    
    private var overlayTitle: String {
        switch animationType {
        case .success:
            return "🎉 Puzzle Completed!"
        case .error:
            return "❌ Puzzle has errors"
        case .none:
            return ""
        }
    }
    
    private var overlayMessage: String {
        switch animationType {
        case .success:
            return "Congratulations on solving the puzzle!"
        case .error:
            return "Please review your entries"
        case .none:
            return ""
        }
    }
    
    func showCompletionAnimation(isCorrect: Bool) {
        animationType = isCorrect ? .success : .error
        
        withAnimation(.easeInOut(duration: 0.3)) {
            showCompletionAnimation = true
        }
        
        // Auto-hide after 2 seconds
        DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
            withAnimation(.easeInOut(duration: 0.3)) {
                showCompletionAnimation = false
            }
            
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
                animationType = nil
            }
        }
        
        // Haptic feedback
        if isCorrect {
            let feedbackGenerator = UINotificationFeedbackGenerator()
            feedbackGenerator.notificationOccurred(.success)
        } else {
            let feedbackGenerator = UINotificationFeedbackGenerator()
            feedbackGenerator.notificationOccurred(.error)
        }
    }
}

#Preview {
    let sampleBoard = SudokuBoard(
        cells: Array(repeating: Array(repeating: 0, count: 9), count: 9),
        originalBoard: Array(repeating: Array(repeating: 0, count: 9), count: 9)
    )
    
    let theme = ThemeService.defaultThemes["classic"]!.colors_ui
    
    SudokuGridView(
        board: sampleBoard,
        selectedCell: nil,
        selectedNumber: nil,
        hintCells: Set<String>(),
        errorCells: Set<String>(),
        theme: theme,
        onCellTap: { _, _ in },
        onCellLongPress: { _, _ in }
    )
    .padding()
    .background(theme.mainBackground)
}