import SwiftUI

@main
struct SuperSudokuApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
                .preferredColorScheme(nil) // Allow system color scheme
        }
    }
}