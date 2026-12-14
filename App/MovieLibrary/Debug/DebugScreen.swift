#if DEBUG
    import SwiftUI

    /// Opens one screen with one data scenario, chosen by launch arguments (rule AR-50).
    /// Every new screen gets a case here and its pairs in scripts/shots.list.
    struct DebugScreen: View {
        let screen: String
        let scenario: String

        var body: some View {
            switch screen {
            case "ds-gallery":
                DSGalleryView()
            case "app":
                // The whole app from its root view. The Library and Inbox tabs get their own cases when they exist.
                ContentView()
            default:
                Text(verbatim: "No debug screen \"\(screen)\": add it to DebugScreen.swift and scripts/shots.list")
                    .padding()
            }
        }
    }
#endif
