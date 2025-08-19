import Foundation
import Combine

class APIService: ObservableObject {
    static let shared = APIService()
    
    private let baseURL = "http://localhost:5000/api"
    private let session = URLSession.shared
    private var cancellables = Set<AnyCancellable>()
    
    @Published var userId: String? = nil
    @Published var isConnected: Bool = false
    @Published var aiAvailable: Bool = false
    
    private init() {
        // Load saved user ID
        self.userId = UserDefaults.standard.string(forKey: "super_sudoku_user_id")
        
        // Perform health check
        healthCheck()
    }
    
    // MARK: - Network Request Helper
    
    private func makeRequest<T: Codable>(
        endpoint: String,
        method: HTTPMethod = .GET,
        body: Data? = nil,
        responseType: T.Type
    ) -> AnyPublisher<T, APIError> {
        guard let url = URL(string: "\(baseURL)/\(endpoint)") else {
            return Fail(error: APIError.invalidURL)
                .eraseToAnyPublisher()
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = method.rawValue
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        if let body = body {
            request.httpBody = body
        }
        
        return session.dataTaskPublisher(for: request)
            .tryMap { data, response in
                guard let httpResponse = response as? HTTPURLResponse else {
                    throw APIError.invalidResponse
                }
                
                guard 200...299 ~= httpResponse.statusCode else {
                    if let errorData = try? JSONDecoder().decode(ErrorResponse.self, from: data) {
                        throw APIError.serverError(errorData.error)
                    } else {
                        throw APIError.serverError("HTTP \(httpResponse.statusCode)")
                    }
                }
                
                return data
            }
            .decode(type: responseType, decoder: JSONDecoder())
            .mapError { error in
                if let apiError = error as? APIError {
                    return apiError
                } else if error is DecodingError {
                    return APIError.decodingError
                } else {
                    return APIError.networkError(error.localizedDescription)
                }
            }
            .eraseToAnyPublisher()
    }
    
    // MARK: - Session Management
    
    func createSession() -> AnyPublisher<SessionResponse, APIError> {
        return makeRequest(endpoint: "session", method: .POST, responseType: SessionResponse.self)
            .handleEvents(receiveOutput: { [weak self] response in
                DispatchQueue.main.async {
                    self?.userId = response.userId
                    self?.aiAvailable = response.aiAvailable
                    UserDefaults.standard.set(response.userId, forKey: "super_sudoku_user_id")
                }
            })
            .eraseToAnyPublisher()
    }
    
    func getSession(userId: String) -> AnyPublisher<UserSession, APIError> {
        return makeRequest(endpoint: "session/\(userId)", responseType: UserSession.self)
    }
    
    // MARK: - Puzzle Operations
    
    func generatePuzzle(difficulty: Double) -> AnyPublisher<PuzzleResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = [
            "user_id": userId,
            "difficulty": difficulty
        ] as [String: Any]
        
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "puzzle/new",
            method: .POST,
            body: jsonData,
            responseType: PuzzleResponse.self
        )
    }
    
    func validateMove(row: Int, col: Int, value: Int, board: [[Int]]) -> AnyPublisher<ValidationResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = [
            "user_id": userId,
            "row": row,
            "col": col,
            "value": value,
            "board": board
        ] as [String: Any]
        
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "puzzle/validate",
            method: .POST,
            body: jsonData,
            responseType: ValidationResponse.self
        )
    }
    
    func checkCompletion(board: [[Int]]) -> AnyPublisher<CompletionResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = [
            "user_id": userId,
            "board": board
        ] as [String: Any]
        
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "puzzle/check-completion",
            method: .POST,
            body: jsonData,
            responseType: CompletionResponse.self
        )
    }
    
    // MARK: - AI Features
    
    func getHint() -> AnyPublisher<HintResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = ["user_id": userId]
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "hint",
            method: .POST,
            body: jsonData,
            responseType: HintResponse.self
        )
    }
    
    func sendChatMessage(_ message: String) -> AnyPublisher<ChatResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = [
            "user_id": userId,
            "message": message
        ] as [String: Any]
        
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "chat",
            method: .POST,
            body: jsonData,
            responseType: ChatResponse.self
        )
    }
    
    func getChatHistory() -> AnyPublisher<ChatHistoryResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        return makeRequest(endpoint: "chat/history/\(userId)", responseType: ChatHistoryResponse.self)
    }
    
    func clearChatHistory() -> AnyPublisher<ClearHistoryResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        return makeRequest(
            endpoint: "chat/clear/\(userId)",
            method: .POST,
            responseType: ClearHistoryResponse.self
        )
    }
    
    // MARK: - Theme Management
    
    func getAvailableThemes() -> AnyPublisher<ThemesResponse, APIError> {
        return makeRequest(endpoint: "themes", responseType: ThemesResponse.self)
    }
    
    func getUserTheme() -> AnyPublisher<UserThemeResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        return makeRequest(endpoint: "theme/\(userId)", responseType: UserThemeResponse.self)
    }
    
    func setUserTheme(_ theme: String) -> AnyPublisher<SetThemeResponse, APIError> {
        guard let userId = userId else {
            return Fail(error: APIError.noSession)
                .eraseToAnyPublisher()
        }
        
        let requestBody = [
            "user_id": userId,
            "theme": theme
        ] as [String: Any]
        
        let jsonData = try! JSONSerialization.data(withJSONObject: requestBody)
        
        return makeRequest(
            endpoint: "theme",
            method: .POST,
            body: jsonData,
            responseType: SetThemeResponse.self
        )
    }
    
    // MARK: - Health Check
    
    func healthCheck() {
        makeRequest(endpoint: "health", responseType: HealthResponse.self)
            .receive(on: DispatchQueue.main)
            .sink(
                receiveCompletion: { [weak self] completion in
                    switch completion {
                    case .finished:
                        self?.isConnected = true
                    case .failure:
                        self?.isConnected = false
                    }
                },
                receiveValue: { [weak self] response in
                    self?.aiAvailable = response.aiAvailable
                }
            )
            .store(in: &cancellables)
    }
}

// MARK: - Supporting Types

enum HTTPMethod: String {
    case GET = "GET"
    case POST = "POST"
    case PUT = "PUT"
    case DELETE = "DELETE"
}

enum APIError: LocalizedError {
    case invalidURL
    case noSession
    case invalidResponse
    case networkError(String)
    case serverError(String)
    case decodingError
    
    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL"
        case .noSession:
            return "No active session"
        case .invalidResponse:
            return "Invalid response"
        case .networkError(let message):
            return "Network error: \(message)"
        case .serverError(let message):
            return "Server error: \(message)"
        case .decodingError:
            return "Failed to decode response"
        }
    }
}

struct ErrorResponse: Codable {
    let error: String
}

struct HealthResponse: Codable {
    let status: String
    let aiAvailable: Bool
    let timestamp: String
    
    enum CodingKeys: String, CodingKey {
        case status
        case aiAvailable = "ai_available"
        case timestamp
    }
}

struct ChatHistoryResponse: Codable {
    let chatHistory: [ChatMessage]
    let userId: String
    
    enum CodingKeys: String, CodingKey {
        case chatHistory = "chat_history"
        case userId = "user_id"
    }
}

struct ClearHistoryResponse: Codable {
    let cleared: Bool
}

struct ThemesResponse: Codable {
    let themes: [String: String]
}

struct UserThemeResponse: Codable {
    let theme: String
    let userId: String
    
    enum CodingKeys: String, CodingKey {
        case theme
        case userId = "user_id"
    }
}

struct SetThemeResponse: Codable {
    let theme: String
    let updated: Bool
}