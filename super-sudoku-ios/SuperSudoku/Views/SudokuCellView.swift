import SwiftUI

struct SudokuCellView: View {
    let cell: SudokuCell
    let theme: UIThemeColors
    let onTap: (Int, Int) -> Void
    let onLongPress: (Int, Int) -> Void
    
    @State private var isPressed = false
    
    var body: some View {
        Rectangle()
            .fill(backgroundColor)
            .overlay(
                Text(cell.value == 0 ? "" : "\(cell.value)")
                    .font(.system(size: 20, weight: fontWeight, design: .default))
                    .foregroundColor(textColor)
            )
            .overlay(
                Rectangle()
                    .stroke(borderColor, lineWidth: borderWidth)
            )
            .scaleEffect(isPressed ? 0.95 : 1.0)
            .animation(.easeInOut(duration: 0.1), value: isPressed)
            .onTapGesture {
                onTap(cell.row, cell.col)
            }
            .onLongPressGesture(minimumDuration: 0.5) {
                onLongPress(cell.row, cell.col)
                
                // Haptic feedback
                let impactFeedback = UIImpactFeedbackGenerator(style: .medium)
                impactFeedback.impactOccurred()
            }
            .onLongPressGesture(minimumDuration: 0.0, maximumDistance: .infinity, pressing: { pressing in
                withAnimation(.easeInOut(duration: 0.1)) {
                    isPressed = pressing
                }
            }, perform: {})
    }
    
    private var backgroundColor: Color {
        if cell.isError {
            return theme.cellError
        } else if cell.isSelected {
            return theme.cellSelected
        } else if cell.isHighlighted {
            return theme.cellHighlighted
        } else if cell.isHint {
            return theme.cellHint
        } else {
            return theme.cellNormal
        }
    }
    
    private var textColor: Color {
        if cell.isError {
            return theme.textError
        } else if cell.isSelected {
            return theme.textSelected
        } else if cell.isHighlighted {
            return theme.textHighlighted
        } else if cell.isHint {
            return theme.textHint
        } else if cell.isGiven {
            return theme.textGiven
        } else {
            return theme.textUser
        }
    }
    
    private var fontWeight: Font.Weight {
        return cell.isGiven ? .bold : .semibold
    }
    
    private var borderColor: Color {
        // Thick borders for 3x3 box boundaries
        let isTopBoxBorder = cell.row % 3 == 0
        let isLeftBoxBorder = cell.col % 3 == 0
        let isBottomBoxBorder = cell.row % 3 == 2
        let isRightBoxBorder = cell.col % 3 == 2
        
        if cell.isSelected {
            return theme.borderThick
        } else if isTopBoxBorder || isLeftBoxBorder || isBottomBoxBorder || isRightBoxBorder {
            return theme.borderThick
        } else {
            return theme.borderThin
        }
    }
    
    private var borderWidth: CGFloat {
        let isBoxBorder = cell.row % 3 == 0 || cell.col % 3 == 0 || 
                         cell.row % 3 == 2 || cell.col % 3 == 2
        
        if cell.isSelected {
            return 3.0
        } else if isBoxBorder {
            return 2.0
        } else {
            return 1.0
        }
    }
}

#Preview {
    let theme = ThemeService.defaultThemes["classic"]!.colors_ui
    let sampleCell = SudokuCell(
        row: 0,
        col: 0,
        value: 5,
        isGiven: false,
        isSelected: false
    )
    
    SudokuCellView(
        cell: sampleCell,
        theme: theme,
        onTap: { _, _ in },
        onLongPress: { _, _ in }
    )
    .frame(width: 40, height: 40)
}