---
name: ds-component
description: Use when adding, changing, renaming or removing a design-system component or token in this app (the design-system folder in scripts/config.env), adding a variant or parameter, or when a screen needs a look the design system doesn't have yet. Covers native-first, one component per job, typed variants, previews, the gallery and migrating every consumer.
---

# Changing the design system

**Core rule:** every look is a typed parameter, every job has one component, and the change is visible in code,
previews and the gallery at the same time (AR-41 … AR-48). Figma is not maintained: code is the design system.

## 1. Do we need a component at all?

1. **Native first (AR-40).** Is there a SwiftUI control that does the job (`Button` with a style, `List`, `Form`,
   `LabeledContent`, `ContentUnavailableView`, `Gauge`, `ProgressView`, `Menu`, `DatePicker`)? Then wrap or style it
   through the design system; don't rebuild it.
2. **Search (AR-41).** `. scripts/config.env && grep -rn "struct DS" "$DS_DIR"` and look at `ds-gallery`. If something close exists, add a
   parameter to it; never a twin.
3. **Second use (AR-45).** A component appears when the same look is needed a second time. A one-off stays in its
   feature folder, built from tokens.

## 2. Shape of a component

```swift
/// <What it is for, one sentence.>
///
/// Коли використовувати: <…>
/// Коли не використовувати: <…>, use ``OtherComponent`` instead.
struct DSBadge: View {
    enum Tone { case neutral, success, warning, danger }   // typed look, closed set (AR-44)

    let text: LocalizedStringKey
    var tone: Tone = .neutral

    var body: some View {
        Text(text)
            .font(DS.Font.caption)
            .padding(.horizontal, DS.Space.s)
            .padding(.vertical, DS.Space.xxs)
            .foregroundStyle(foreground)
            .background(background, in: Capsule())
            .accessibilityElement(children: .combine)
    }
    // private computed `foreground` / `background` map Tone → DS.Color tokens
}
```

- Parameters take closed enums (`style`, `size`, `tone`), never a free `Color`, `Font`, `CGFloat` for looks.
- Spacing **between** components belongs to the container (`VStack(spacing: DS.Space.m)`), not to the component.
- Raw values exist only inside `$DS_DIR`, mostly in `DesignTokens.swift`, and in the asset catalog's colour sets.
- Accessibility inside the component: labels, traits, hit area ≥ 44 pt, Dynamic Type, Reduce Motion.

## 3. Tokens

- Names by role, not value (AR-47): `DS.Color.textSecondary`, not `gray500`.
- Colours are exposed through `DS.Color` in `DesignTokens.swift` (D-09). Own colours are colour sets in
  `Assets.xcassets/Colors/` with Any, Dark and High Contrast values, read by name inside `$DS_DIR` only; the rest are
  system semantic colours. Few own colours: background, text, accent (D-09). Screens never see the difference.
- Radii are for our own shapes only; system controls and sheets keep their Liquid Glass shapes (constitution III).
- A new token only when no existing role fits; say which role it serves in `DESIGN_SYSTEM.md`.

## 4. Previews and gallery (AR-46)

- `#Preview` shows every variant and state, in light and dark, and once at `.dynamicTypeSize(.accessibility3)`.
- Add the component to `DSGalleryView` (Debug only) with all variants and realistic text.

## 5. Migrate consumers (AR-17)

Find every place the old look or component is used and move it in the same task. If that doesn't fit the task, list
every place in the backlog with `/idea`. Removing or renaming: `grep` must find zero old uses at the end.

## 6. Done when

- `python3 scripts/ds_lint.py` and `scripts/check.sh` are green;
- previews and `ds-gallery` show the change (`scripts/shots.sh build/shots/ds ds-gallery`, looked at);
- `docs/design/DS_CHANGELOG.md` has a line (newest on top): date, what changed, what screens must change;
- `docs/design/DESIGN_SYSTEM.md` lists the component or token;
- `ds-check` quick mode passes;
- the change went through `quality-council` at tier 2 (new component) or tier 1 (changed variant).
