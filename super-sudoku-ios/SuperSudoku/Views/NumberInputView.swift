import SwiftUI

struct NumberInputView: View {
    let selectedNumber: Int?
    let theme: UIThemeColors
    let onNumberSelected: (Int) -> Void
    let onClear: () -> Void
    
    private let numbers = Array(1...9)
    
    var body: some View {
        VStack(spacing: 12) {
            Text("Select Number")
                .font(.headline)
                .foregroundColor(theme.aiLabel)
            
            // Number buttons in a 3x3 grid
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 8), count: 3), spacing: 8) {
                ForEach(numbers, id: \.self) { number in
                    NumberButton(
                        number: number,
                        isSelected: selectedNumber == number,
                        theme: theme,
                        onTap: {
                            onNumberSelected(number)
                        }
                    )
                }
            }
            
            // Clear button
            Button(action: onClear) {
                HStack {
                    Image(systemName: "xmark")
                        .font(.system(size: 16, weight: .medium))
                    Text("Clear Selection")
                        .font(.system(size: 16, weight: .medium))
                }
                .foregroundColor(theme.errorText)
                .padding(.vertical, 12)
                .padding(.horizontal, 20)
                .background(
                    RoundedRectangle(cornerRadius: 8)
                        .fill(theme.cellError)
                        .overlay(
                            RoundedRectangle(cornerRadius: 8)
                                .stroke(theme.errorText, lineWidth: 1)
                        )
                )
            }
            .buttonStyle(PressableButtonStyle())
        }
        .padding()
        .background(theme.widgetBackground)
        .cornerRadius(12)
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(theme.borderThick, lineWidth: 2)
        )
    }
}

struct NumberButton: View {
    let number: Int
    let isSelected: Bool
    let theme: UIThemeColors
    let onTap: () -> Void
    
    var body: some View {
        Button(action: onTap) {
            Text("\(number)")
                .font(.system(size: 22, weight: .bold, design: .default))
                .foregroundColor(textColor)
                .frame(width: 50, height: 50)
                .background(
                    RoundedRectangle(cornerRadius: 8)
                        .fill(backgroundColor)
                        .overlay(
                            RoundedRectangle(cornerRadius: 8)
                                .stroke(borderColor, lineWidth: borderWidth)
                        )
                )
        }
        .buttonStyle(PressableButtonStyle())
    }
    
    private var backgroundColor: Color {
        if isSelected {
            return theme.cellSelected
        } else {
            return theme.cellNormal
        }
    }
    
    private var textColor: Color {
        if isSelected {
            return theme.textSelected
        } else {
            return theme.textUser
        }
    }
    
    private var borderColor: Color {
        if isSelected {
            return theme.borderThick
        } else {
            return theme.borderThin
        }
    }
    
    private var borderWidth: CGFloat {
        return isSelected ? 3.0 : 1.0
    }
}

struct PressableButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.95 : 1.0)
            .opacity(configuration.isPressed ? 0.8 : 1.0)
            .animation(.easeInOut(duration: 0.1), value: configuration.isPressed)
    }
}

#Preview {
    let theme = ThemeService.defaultThemes["classic"]!.colors_ui
    
    VStack(spacing: 20) {
        NumberInputView(
            selectedNumber: 5,
            theme: theme,
            onNumberSelected: { number in
                print("Selected number: \(number)")
            },
            onClear: {
                print("Clear selection")
            }
        )
        
        NumberInputView(
            selectedNumber: nil,
            theme: theme,
            onNumberSelected: { number in
                print("Selected number: \(number)")
            },
            onClear: {
                print("Clear selection")
            }
        )
    }
    .padding()
    .background(theme.mainBackground)
}