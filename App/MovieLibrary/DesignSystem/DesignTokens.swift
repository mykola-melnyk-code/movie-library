import SwiftUI

/// Design tokens: the single source of truth for colour, spacing, radius, type and motion (D-09).
/// Own colours live in the asset catalog (Assets.xcassets/Colors: Any, Dark, High Contrast); this file names them by
/// role. Raw values live only in the design-system folder (rule AR-42). Docs: docs/design/DESIGN_SYSTEM.md.
enum DS {
    /// Colour tokens named by role (rule AR-47). Few own colours: under Liquid Glass the posters bring colour (D-09).
    /// The palette from the references changes values in the asset catalog, never on a screen.
    enum Color {
        static let background = SwiftUI.Color(uiColor: .systemBackground)
        static let backgroundGrouped = SwiftUI.Color(uiColor: .systemGroupedBackground)
        static let surface = SwiftUI.Color(uiColor: .secondarySystemGroupedBackground)
        static let textPrimary = SwiftUI.Color(uiColor: .label)
        /// Own colour: the system `secondaryLabel` stays near 3:1 on grouped backgrounds and fails the 4.5:1 of
        /// constitution V. About 6:1 in light and 7:1 in dark; stronger with Increase Contrast.
        static let textSecondary = SwiftUI.Color("TextSecondary")
        static let separator = SwiftUI.Color(uiColor: .separator)
        static let accent = SwiftUI.Color.accentColor
        static let success = SwiftUI.Color(uiColor: .systemGreen)
        static let warning = SwiftUI.Color(uiColor: .systemOrange)
        static let danger = SwiftUI.Color(uiColor: .systemRed)
    }

    /// Spacing scale in points (rule AR-32). Related things sit closer than unrelated ones.
    enum Space {
        static let xxs: CGFloat = 2
        static let xs: CGFloat = 4
        static let s: CGFloat = 8
        static let m: CGFloat = 12
        static let l: CGFloat = 16
        static let xl: CGFloat = 24
        static let xxl: CGFloat = 32
    }

    /// Corner radii for our own shapes only. System buttons, bars and sheets keep their Liquid Glass shapes
    /// (constitution III). In nested shapes the inner radius is the outer radius minus the padding between them.
    enum Radius {
        static let control: CGFloat = 10
        static let card: CGFloat = 16
    }

    /// Text styles (rule AR-48). Built on system styles, so they scale with Dynamic Type.
    /// A licensed font goes here as `.custom("Name", size: 17, relativeTo: .body)`, never on a screen (D-09).
    enum Font {
        static let largeTitle = SwiftUI.Font.largeTitle.weight(.bold)
        static let title = SwiftUI.Font.title2.weight(.semibold)
        static let headline = SwiftUI.Font.headline
        static let body = SwiftUI.Font.body
        static let callout = SwiftUI.Font.callout
        static let footnote = SwiftUI.Font.footnote
        static let caption = SwiftUI.Font.caption
        static let number = SwiftUI.Font.title.weight(.semibold).monospacedDigit()
    }

    /// Motion tokens (rule AR-35): short, eased, and only to explain a change.
    enum Motion {
        static let quick = Animation.easeOut(duration: 0.15)
        static let standard = Animation.easeInOut(duration: 0.25)
        static let emphasized = Animation.spring(duration: 0.35, bounce: 0.1)

        /// The animation to use, or none when the person turned on Reduce Motion.
        /// `@Environment(\.accessibilityReduceMotion) var reduceMotion`, then
        /// `withAnimation(DS.Motion.animation(DS.Motion.standard, reduceMotion: reduceMotion)) { … }`.
        static func animation(_ animation: Animation, reduceMotion: Bool) -> Animation? {
            reduceMotion ? nil : animation
        }
    }
}
