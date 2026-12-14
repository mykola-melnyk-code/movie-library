import XCTest

/// Runs Xcode's accessibility audit on every screen of scripts/shots.list (rule AR-54, constitution V).
/// Keep `screens` in step with scripts/shots.list: scripts/check_docs.py compares them.
final class AccessibilityAuditTests: XCTestCase {
    private let screens: [(String, String)] = [
        ("ds-gallery", "default"),
        ("app", "default"),
    ]

    @MainActor
    func testEveryScreenPassesAccessibilityAudit() throws {
        for (screen, scenario) in screens {
            try XCTContext.runActivity(named: "\(screen) · \(scenario)") { _ in
                let app = XCUIApplication()
                app.launchArguments = ["-screen", screen, "-scenario", scenario, "-shots", "YES"]
                app.launch()
                try app.performAccessibilityAudit { issue in
                    Self.isExplainedException(issue, on: screen)
                }
                app.terminate()
            }
        }
    }

    /// Known exceptions, each with its reason (rule AR-54). Everything else fails the test.
    @MainActor
    private static func isExplainedException(_ issue: XCUIAccessibilityAuditIssue, on screen: String) -> Bool {
        // ds-gallery shows colour swatches on purpose. The audit reports a swatch against its row as a contrast
        // issue without an element; text contrast on the gallery is still checked.
        screen == "ds-gallery" && issue.auditType == .contrast && issue.element == nil
    }
}
