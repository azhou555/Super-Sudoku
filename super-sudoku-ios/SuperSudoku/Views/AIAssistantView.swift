import SwiftUI
import Combine

struct AIAssistantView: View {
    @StateObject private var apiService = APIService.shared
    @State private var chatMessages: [ChatMessage] = []
    @State private var messageText = ""
    @State private var isLoadingHint = false
    @State private var isLoadingChat = false
    @State private var scrollProxy: ScrollViewReader?
    
    let theme: UIThemeColors
    
    var body: some View {
        VStack(spacing: 0) {
            // Header
            VStack(alignment: leading, spacing: 8) {
                Text("Arlo - Your Sudoku Assistant")
                    .font(.headline)
                    .fontWeight(.bold)
                    .foregroundColor(theme.aiLabel)
                
                HStack {
                    Circle()
                        .fill(statusColor)
                        .frame(width: 8, height: 8)
                    
                    Text(statusText)
                        .font(.caption)
                        .foregroundColor(statusColor)
                }
            }
            .padding()
            .background(theme.widgetBackground)
            .overlay(
                Rectangle()
                    .fill(theme.borderThin)
                    .frame(height: 1),
                alignment: .bottom
            )
            
            // Chat Messages
            ScrollViewReader { proxy in
                ScrollView {
                    LazyVStack(alignment: .leading, spacing: 12) {
                        ForEach(chatMessages) { message in
                            ChatMessageView(message: message, theme: theme)
                                .id(message.id)
                        }
                        
                        if isLoadingHint {
                            TypingIndicatorView(
                                message: "Arlo is analyzing the puzzle...",
                                theme: theme
                            )
                        }
                        
                        if isLoadingChat {
                            TypingIndicatorView(
                                message: "Arlo is thinking...",
                                theme: theme
                            )
                        }
                    }
                    .padding()
                }
                .onAppear {
                    scrollProxy = proxy
                }
                .onChange(of: chatMessages.count) { _ in
                    scrollToBottom()
                }
                .onChange(of: isLoadingHint) { _ in
                    scrollToBottom()
                }
                .onChange(of: isLoadingChat) { _ in
                    scrollToBottom()
                }
            }
            
            // Input Area
            VStack(spacing: 12) {
                // Message Input
                HStack(spacing: 12) {
                    TextField("Ask Arlo...", text: $messageText, axis: .vertical)
                        .textFieldStyle(PlainTextFieldStyle())
                        .padding(12)
                        .background(theme.inputBackground)
                        .foregroundColor(theme.inputText)
                        .cornerRadius(8)
                        .overlay(
                            RoundedRectangle(cornerRadius: 8)
                                .stroke(theme.inputBorder, lineWidth: 1)
                        )
                        .lineLimit(1...3)
                        .disabled(isLoadingChat || isLoadingHint)
                    
                    Button(action: sendMessage) {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.system(size: 28))
                            .foregroundColor(canSendMessage ? theme.textSelected : theme.aiStatusNormal)
                    }
                    .disabled(!canSendMessage)
                }
                
                // Action Buttons
                HStack(spacing: 12) {
                    Button(action: getHint) {
                        HStack {
                            if isLoadingHint {
                                ProgressView()
                                    .scaleEffect(0.8)
                                    .progressViewStyle(CircularProgressViewStyle(tint: theme.buttonText))
                            } else {
                                Image(systemName: "lightbulb")
                            }
                            Text(isLoadingHint ? "Getting Hint..." : "Get Hint")
                        }
                        .font(.system(size: 14, weight: .medium))
                        .foregroundColor(theme.buttonText)
                        .padding(.vertical, 8)
                        .padding(.horizontal, 16)
                        .background(theme.buttonBackground)
                        .cornerRadius(8)
                    }
                    .disabled(isLoadingHint || isLoadingChat || !hasActiveSession)
                    .buttonStyle(PressableButtonStyle())
                    
                    Spacer()
                    
                    Button(action: clearHistory) {
                        HStack {
                            Image(systemName: "trash")
                            Text("Clear")
                        }
                        .font(.system(size: 14, weight: .medium))
                        .foregroundColor(theme.errorText)
                        .padding(.vertical, 8)
                        .padding(.horizontal, 16)
                        .background(theme.cellError)
                        .cornerRadius(8)
                    }
                    .buttonStyle(PressableButtonStyle())
                }
            }
            .padding()
            .background(theme.widgetBackground)
            .overlay(
                Rectangle()
                    .fill(theme.borderThin)
                    .frame(height: 1),
                alignment: .top
            )
        }
        .background(theme.widgetBackground)
        .cornerRadius(12)
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(theme.borderThick, lineWidth: 2)
        )
        .onAppear {
            loadChatHistory()
        }
    }
    
    // MARK: - Computed Properties
    
    private var hasActiveSession: Bool {
        return apiService.userId != nil
    }
    
    private var canSendMessage: Bool {
        return hasActiveSession && !messageText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !isLoadingChat && !isLoadingHint
    }
    
    private var statusText: String {
        if !apiService.isConnected {
            return "Connection failed"
        } else if !hasActiveSession {
            return "No session"
        } else if apiService.aiAvailable {
            return "Arlo ready"
        } else {
            return "AI features unavailable"
        }
    }
    
    private var statusColor: Color {
        if !apiService.isConnected || !hasActiveSession {
            return theme.aiStatusError
        } else if apiService.aiAvailable {
            return theme.aiStatusSuccess
        } else {
            return theme.aiStatusWarning
        }
    }
    
    // MARK: - Actions
    
    private func sendMessage() {
        guard canSendMessage else { return }
        
        let message = messageText.trimmingCharacters(in: .whitespacesAndNewlines)
        messageText = ""
        isLoadingChat = true
        
        // Add user message immediately
        let userMessage = ChatMessage(
            role: "user",
            message: message,
            timestamp: ISO8601DateFormatter().string(from: Date())
        )
        chatMessages.append(userMessage)
        
        apiService.sendChatMessage(message)
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    isLoadingChat = false
                    if case .failure(let error) = completion {
                        let errorMessage = ChatMessage(
                            role: "system",
                            message: "Error: \(error.localizedDescription)",
                            timestamp: ISO8601DateFormatter().string(from: Date())
                        )
                        chatMessages.append(errorMessage)
                    }
                },
                receiveValue: { response in
                    let assistantMessage = ChatMessage(
                        role: "assistant",
                        message: response.response,
                        timestamp: response.timestamp
                    )
                    chatMessages.append(assistantMessage)
                }
            )
            .store(in: &cancellables)
    }
    
    private func getHint() {
        guard hasActiveSession && !isLoadingHint && !isLoadingChat else { return }
        
        isLoadingHint = true
        
        apiService.getHint()
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    isLoadingHint = false
                    if case .failure(let error) = completion {
                        let errorMessage = ChatMessage(
                            role: "system",
                            message: "Error: \(error.localizedDescription)",
                            timestamp: ISO8601DateFormatter().string(from: Date())
                        )
                        chatMessages.append(errorMessage)
                    }
                },
                receiveValue: { response in
                    let hintMessage = ChatMessage(
                        role: "assistant",
                        message: "**Hint:** \(response.hint.explanation)",
                        timestamp: response.timestamp
                    )
                    chatMessages.append(hintMessage)
                    
                    // If hint includes a specific move, add that info
                    if let row = response.hint.row,
                       let col = response.hint.col,
                       let value = response.hint.value {
                        let moveMessage = ChatMessage(
                            role: "system",
                            message: "Applied to row \(row + 1), column \(col + 1): \(value)",
                            timestamp: response.timestamp
                        )
                        chatMessages.append(moveMessage)
                    }
                }
            )
            .store(in: &cancellables)
    }
    
    private func loadChatHistory() {
        guard hasActiveSession else { return }
        
        apiService.getChatHistory()
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    if case .failure(let error) = completion {
                        print("Failed to load chat history: \(error.localizedDescription)")
                    }
                },
                receiveValue: { response in
                    chatMessages = response.chatHistory
                }
            )
            .store(in: &cancellables)
    }
    
    private func clearHistory() {
        apiService.clearChatHistory()
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { completion in
                    if case .failure(let error) = completion {
                        print("Failed to clear history: \(error.localizedDescription)")
                    }
                },
                receiveValue: { response in
                    if response.cleared {
                        chatMessages.removeAll()
                    }
                }
            )
            .store(in: &cancellables)
    }
    
    private func scrollToBottom() {
        guard let lastMessage = chatMessages.last else { return }
        
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {
            withAnimation(.easeOut(duration: 0.3)) {
                scrollProxy?.scrollTo(lastMessage.id, anchor: .bottom)
            }
        }
    }
    
    @State private var cancellables = Set<AnyCancellable>()
}

// MARK: - Supporting Views

struct ChatMessageView: View {
    let message: ChatMessage
    let theme: UIThemeColors
    
    var body: some View {
        VStack(alignment: messageAlignment, spacing: 4) {
            HStack {
                if message.role == "user" {
                    Spacer()
                }
                
                VStack(alignment: .leading, spacing: 4) {
                    Text(senderName)
                        .font(.caption)
                        .fontWeight(.semibold)
                        .foregroundColor(senderColor)
                    
                    Text(message.message.formatMarkdown())
                        .font(.body)
                        .foregroundColor(textColor)
                        .multilineTextAlignment(messageAlignment == .leading ? .leading : .trailing)
                    
                    Text(formatTime(message.timestamp))
                        .font(.caption2)
                        .foregroundColor(theme.aiStatusNormal)
                        .opacity(0.7)
                }
                .padding(12)
                .background(backgroundColor)
                .cornerRadius(16)
                .overlay(
                    RoundedRectangle(cornerRadius: 16)
                        .stroke(borderColor, lineWidth: 1)
                )
                
                if message.role != "user" {
                    Spacer()
                }
            }
        }
    }
    
    private var messageAlignment: HorizontalAlignment {
        return message.role == "user" ? .trailing : .leading
    }
    
    private var backgroundColor: Color {
        switch message.role {
        case "user":
            return theme.cellSelected
        case "assistant":
            return theme.cellHighlighted
        default:
            return theme.cellHint
        }
    }
    
    private var textColor: Color {
        switch message.role {
        case "user":
            return theme.textSelected
        case "assistant":
            return theme.textHighlighted
        default:
            return theme.textHint
        }
    }
    
    private var borderColor: Color {
        return theme.borderThin
    }
    
    private var senderName: String {
        switch message.role {
        case "user":
            return "You"
        case "assistant":
            return "Arlo"
        default:
            return "System"
        }
    }
    
    private var senderColor: Color {
        switch message.role {
        case "user":
            return theme.textSelected
        case "assistant":
            return theme.textHighlighted
        default:
            return theme.textHint
        }
    }
    
    private func formatTime(_ timestamp: String) -> String {
        let formatter = ISO8601DateFormatter()
        guard let date = formatter.date(from: timestamp) else { return "" }
        
        let timeFormatter = DateFormatter()
        timeFormatter.timeStyle = .short
        return timeFormatter.string(from: date)
    }
}

struct TypingIndicatorView: View {
    let message: String
    let theme: UIThemeColors
    
    var body: some View {
        HStack(spacing: 8) {
            TypingDotsView(theme: theme)
            Text(message)
                .font(.body)
                .foregroundColor(theme.textHint)
                .italic()
        }
        .padding(12)
        .background(theme.cellHint)
        .cornerRadius(16)
        .overlay(
            RoundedRectangle(cornerRadius: 16)
                .stroke(theme.borderThin, lineWidth: 1)
        )
    }
}

struct TypingDotsView: View {
    let theme: UIThemeColors
    @State private var animationPhase = 0.0
    
    var body: some View {
        HStack(spacing: 4) {
            ForEach(0..<3) { index in
                Circle()
                    .fill(theme.textHint)
                    .frame(width: 6, height: 6)
                    .scaleEffect(scale(for: index))
                    .animation(
                        Animation.easeInOut(duration: 0.6)
                            .repeatForever(autoreverses: false)
                            .delay(Double(index) * 0.2),
                        value: animationPhase
                    )
            }
        }
        .onAppear {
            animationPhase = 1.0
        }
    }
    
    private func scale(for index: Int) -> Double {
        let normalizedPhase = (animationPhase + Double(index) * 0.33).truncatingRemainder(dividingBy: 1.0)
        return 0.5 + 0.5 * sin(normalizedPhase * .pi * 2)
    }
}

// MARK: - String Extensions

extension String {
    func formatMarkdown() -> String {
        var formatted = self
        
        // Convert **bold** to attributed string representation
        formatted = formatted.replacingOccurrences(
            of: "\\*\\*(.*?)\\*\\*",
            with: "$1",
            options: .regularExpression
        )
        
        // Convert bullet points
        formatted = formatted.replacingOccurrences(of: "^- ", with: "• ", options: .regularExpression)
        
        return formatted
    }
}

#Preview {
    let theme = ThemeService.defaultThemes["classic"]!.colors_ui
    
    AIAssistantView(theme: theme)
        .padding()
        .background(theme.mainBackground)
}