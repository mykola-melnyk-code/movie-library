import Foundation

/// Launch arguments for screenshots, councils and the accessibility audit (rule AR-50).
///
/// `-screen <name> -scenario <name> -shots YES` land in the argument domain of `UserDefaults`.
/// Release builds ignore them.
enum LaunchOptions {
    static var screen: String? {
        #if DEBUG
            UserDefaults.standard.string(forKey: "screen")
        #else
            nil
        #endif
    }

    static var scenario: String {
        #if DEBUG
            UserDefaults.standard.string(forKey: "scenario") ?? "default"
        #else
            "default"
        #endif
    }

    /// True while scripts/shots.sh or a UI test drives the app: animations off, fixed data.
    static var isAutomated: Bool {
        #if DEBUG
            UserDefaults.standard.bool(forKey: "shots")
        #else
            false
        #endif
    }
}
