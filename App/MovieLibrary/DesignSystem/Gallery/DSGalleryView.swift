#if DEBUG
    import SwiftUI

    /// The design-system catalog (D-09, rule AR-46). Open with `-screen ds-gallery`.
    /// Every token and every component, with all its variants, appears here.
    struct DSGalleryView: View {
        private let colors: [(String, Color)] = [
            ("background", DS.Color.background),
            ("backgroundGrouped", DS.Color.backgroundGrouped),
            ("surface", DS.Color.surface),
            ("textPrimary", DS.Color.textPrimary),
            ("textSecondary", DS.Color.textSecondary),
            ("separator", DS.Color.separator),
            ("accent", DS.Color.accent),
            ("success", DS.Color.success),
            ("warning", DS.Color.warning),
            ("danger", DS.Color.danger),
        ]
        private let fonts: [(String, Font)] = [
            ("largeTitle", DS.Font.largeTitle),
            ("title", DS.Font.title),
            ("headline", DS.Font.headline),
            ("body", DS.Font.body),
            ("callout", DS.Font.callout),
            ("footnote", DS.Font.footnote),
            ("caption", DS.Font.caption),
            ("number 1 234", DS.Font.number),
        ]
        private let spaces: [(String, CGFloat)] = [
            ("xxs", DS.Space.xxs), ("xs", DS.Space.xs), ("s", DS.Space.s), ("m", DS.Space.m),
            ("l", DS.Space.l), ("xl", DS.Space.xl), ("xxl", DS.Space.xxl),
        ]
        private let radii: [(String, CGFloat)] = [
            ("control", DS.Radius.control), ("card", DS.Radius.card),
        ]

        var body: some View {
            NavigationStack {
                List {
                    Section {
                        ForEach(colors, id: \.0) { name, color in
                            HStack(spacing: DS.Space.m) {
                                RoundedRectangle(cornerRadius: DS.Radius.control)
                                    .fill(color)
                                    .stroke(DS.Color.separator)
                                    .frame(width: 44, height: 44)
                                    .accessibilityHidden(true)
                                Text(verbatim: name).font(DS.Font.body)
                            }
                            // A List row is one accessibility element, so its frame takes in the swatch, and the audit
                            // measures the swatch against the row as text contrast. `.contain` keeps the name its own
                            // element. The same goes for the spacing and radius rows.
                            .accessibilityElement(children: .contain)
                        }
                    } header: {
                        header("Colour")
                    }
                    Section {
                        ForEach(fonts, id: \.0) { name, font in
                            Text(verbatim: name).font(font)
                        }
                    } header: {
                        header("Type")
                    }
                    Section {
                        ForEach(spaces, id: \.0) { name, value in
                            HStack(spacing: DS.Space.m) {
                                Text(verbatim: name).font(DS.Font.body)
                                Spacer()
                                Rectangle().fill(DS.Color.accent).frame(width: value * 4, height: DS.Space.s)
                                    .accessibilityHidden(true)
                            }
                            .accessibilityElement(children: .contain)
                        }
                    } header: {
                        header("Spacing")
                    }
                    Section {
                        ForEach(radii, id: \.0) { name, value in
                            HStack(spacing: DS.Space.m) {
                                RoundedRectangle(cornerRadius: value)
                                    .stroke(DS.Color.textSecondary)
                                    .frame(width: 88, height: 44)
                                    .accessibilityHidden(true)
                                Text(verbatim: name).font(DS.Font.body)
                            }
                            .accessibilityElement(children: .contain)
                        }
                    } header: {
                        header("Radius")
                    }
                    Section {
                        Text(verbatim: "No components yet: they are built on webinar 6 (D-16).")
                            .font(DS.Font.footnote)
                            .foregroundStyle(DS.Color.textSecondary)
                    } header: {
                        header("Components")
                    }
                }
                .navigationTitle(Text(verbatim: "Design system"))
            }
        }

        /// The system section header colour fails the contrast audit (see DS.Color.textSecondary).
        private func header(_ title: String) -> some View {
            Text(verbatim: title)
                .font(DS.Font.footnote.weight(.semibold))
                .foregroundStyle(DS.Color.textSecondary)
        }
    }

    #Preview {
        DSGalleryView()
    }
#endif
