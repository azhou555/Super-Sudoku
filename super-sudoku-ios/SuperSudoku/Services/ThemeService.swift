import Foundation
import SwiftUI
import Combine

class ThemeService: ObservableObject {
    static let shared = ThemeService()
    
    @Published var currentTheme: Theme = ThemeService.defaultThemes["classic"]!
    @Published var availableThemes: [Theme] = []
    
    private var cancellables = Set<AnyCancellable>()
    
    private init() {
        self.availableThemes = Array(ThemeService.defaultThemes.values)
        
        // Load saved theme
        let savedTheme = UserDefaults.standard.string(forKey: "super_sudoku_theme") ?? "classic"
        if let theme = ThemeService.defaultThemes[savedTheme] {
            self.currentTheme = theme
        }
    }
    
    func setTheme(_ themeName: String) {
        guard let theme = ThemeService.defaultThemes[themeName] else {
            return
        }
        
        currentTheme = theme
        UserDefaults.standard.set(themeName, forKey: "super_sudoku_theme")
    }
    
    static let defaultThemes: [String: Theme] = [
        "classic": Theme(
            name: "classic",
            displayName: "Classic Light",
            colors: ThemeColors(
                mainBackground: "#f0f0f0",
                widgetBackground: "#f0f0f0",
                cellNormal: "#ffffff",
                cellSelected: "#E3F2FD",
                cellHighlighted: "#FFF3E0",
                cellHint: "#E8F5E8",
                cellError: "#FFEBEE",
                textGiven: "#1976D2",
                textUser: "#424242",
                textSelected: "#1976D2",
                textHighlighted: "#F57C00",
                textHint: "#2E7D32",
                textError: "#D32F2F",
                borderThick: "#555555",
                borderThin: "#999999",
                successText: "#2E7D32",
                errorText: "#C62828",
                aiLabel: "#333333",
                aiStatusNormal: "#808080",
                aiStatusError: "#FF0000",
                aiStatusSuccess: "#00FF00",
                aiStatusWarning: "#FFA500",
                buttonBackground: "#e0e0e0",
                buttonText: "#333333",
                buttonHover: "#d0d0d0",
                inputBackground: "#ffffff",
                inputText: "#333333",
                inputBorder: "#cccccc"
            )
        ),
        "dark": Theme(
            name: "dark",
            displayName: "Dark Mode",
            colors: ThemeColors(
                mainBackground: "#2b2b2b",
                widgetBackground: "#2b2b2b",
                cellNormal: "#3c3c3c",
                cellSelected: "#1e3a5f",
                cellHighlighted: "#4a3728",
                cellHint: "#4a2d4a",
                cellError: "#4a2828",
                textGiven: "#64b5f6",
                textUser: "#e0e0e0",
                textSelected: "#90caf9",
                textHighlighted: "#ffb74d",
                textHint: "#ce93d8",
                textError: "#f48fb1",
                borderThick: "#888888",
                borderThin: "#666666",
                successText: "#4CAF50",
                errorText: "#F44336",
                aiLabel: "#e0e0e0",
                aiStatusNormal: "#bbbbbb",
                aiStatusError: "#f48fb1",
                aiStatusSuccess: "#81c784",
                aiStatusWarning: "#ffb74d",
                buttonBackground: "#404040",
                buttonText: "#e0e0e0",
                buttonHover: "#505050",
                inputBackground: "#3c3c3c",
                inputText: "#e0e0e0",
                inputBorder: "#666666"
            )
        ),
        "ocean": Theme(
            name: "ocean",
            displayName: "Ocean Blue",
            colors: ThemeColors(
                mainBackground: "#e0f2f1",
                widgetBackground: "#e0f2f1",
                cellNormal: "#ffffff",
                cellSelected: "#b2dfdb",
                cellHighlighted: "#e0f7fa",
                cellHint: "#ffebcc",
                cellError: "#ffcdd2",
                textGiven: "#00695c",
                textUser: "#37474f",
                textSelected: "#004d40",
                textHighlighted: "#0097a7",
                textHint: "#e65100",
                textError: "#c62828",
                borderThick: "#00838f",
                borderThin: "#4dd0e1",
                successText: "#2E7D32",
                errorText: "#C62828",
                aiLabel: "#00695c",
                aiStatusNormal: "#607d8b",
                aiStatusError: "#c62828",
                aiStatusSuccess: "#2e7d32",
                aiStatusWarning: "#f57c00",
                buttonBackground: "#b2dfdb",
                buttonText: "#00695c",
                buttonHover: "#80cbc4",
                inputBackground: "#ffffff",
                inputText: "#37474f",
                inputBorder: "#80cbc4"
            )
        )
    ]
}

// MARK: - SwiftUI Color Extensions

extension Theme {
    var colors_ui: UIThemeColors {
        return UIThemeColors(colors: self.colors)
    }
}

struct UIThemeColors {
    let mainBackground: Color
    let widgetBackground: Color
    let cellNormal: Color
    let cellSelected: Color
    let cellHighlighted: Color
    let cellHint: Color
    let cellError: Color
    let textGiven: Color
    let textUser: Color
    let textSelected: Color
    let textHighlighted: Color
    let textHint: Color
    let textError: Color
    let borderThick: Color
    let borderThin: Color
    let successText: Color
    let errorText: Color
    let aiLabel: Color
    let aiStatusNormal: Color
    let aiStatusError: Color
    let aiStatusSuccess: Color
    let aiStatusWarning: Color
    let buttonBackground: Color
    let buttonText: Color
    let buttonHover: Color
    let inputBackground: Color
    let inputText: Color
    let inputBorder: Color
    
    init(colors: ThemeColors) {
        self.mainBackground = Color(hex: colors.mainBackground)
        self.widgetBackground = Color(hex: colors.widgetBackground)
        self.cellNormal = Color(hex: colors.cellNormal)
        self.cellSelected = Color(hex: colors.cellSelected)
        self.cellHighlighted = Color(hex: colors.cellHighlighted)
        self.cellHint = Color(hex: colors.cellHint)
        self.cellError = Color(hex: colors.cellError)
        self.textGiven = Color(hex: colors.textGiven)
        self.textUser = Color(hex: colors.textUser)
        self.textSelected = Color(hex: colors.textSelected)
        self.textHighlighted = Color(hex: colors.textHighlighted)
        self.textHint = Color(hex: colors.textHint)
        self.textError = Color(hex: colors.textError)
        self.borderThick = Color(hex: colors.borderThick)
        self.borderThin = Color(hex: colors.borderThin)
        self.successText = Color(hex: colors.successText)
        self.errorText = Color(hex: colors.errorText)
        self.aiLabel = Color(hex: colors.aiLabel)
        self.aiStatusNormal = Color(hex: colors.aiStatusNormal)
        self.aiStatusError = Color(hex: colors.aiStatusError)
        self.aiStatusSuccess = Color(hex: colors.aiStatusSuccess)
        self.aiStatusWarning = Color(hex: colors.aiStatusWarning)
        self.buttonBackground = Color(hex: colors.buttonBackground)
        self.buttonText = Color(hex: colors.buttonText)
        self.buttonHover = Color(hex: colors.buttonHover)
        self.inputBackground = Color(hex: colors.inputBackground)
        self.inputText = Color(hex: colors.inputText)
        self.inputBorder = Color(hex: colors.inputBorder)
    }
}

// MARK: - Color Hex Extension

extension Color {
    init(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        Scanner(string: hex).scanHexInt64(&int)
        let a, r, g, b: UInt64
        switch hex.count {
        case 3: // RGB (12-bit)
            (a, r, g, b) = (255, (int >> 8) * 17, (int >> 4 & 0xF) * 17, (int & 0xF) * 17)
        case 6: // RGB (24-bit)
            (a, r, g, b) = (255, int >> 16, int >> 8 & 0xFF, int & 0xFF)
        case 8: // ARGB (32-bit)
            (a, r, g, b) = (int >> 24, int >> 16 & 0xFF, int >> 8 & 0xFF, int & 0xFF)
        default:
            (a, r, g, b) = (1, 1, 1, 0)
        }

        self.init(
            .sRGB,
            red: Double(r) / 255,
            green: Double(g) / 255,
            blue: Double(b) / 255,
            opacity: Double(a) / 255
        )
    }
}