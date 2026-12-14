# Налаштування проєкту (для першої сесії Claude)

Ти — перша сесія Claude в репозиторії «бібліотеки фільмів зі скрінів». Микола вже розгорнув пакет за `HANDOFF.md`:
у репозиторії є контекст продукту (`docs/context/`), рішення (`docs/decisions.md`), план, беклог, конституція Spec Kit,
команди проєкту й harness — правила (`docs/rules/`), навички (`.claude/skills/`), субагенти (`.claude/agents/`), хуки
(`.claude/hooks/`) і скрипти (`scripts/`). Твоє завдання — налаштувати проєкт за цим файлом. Продуктової роботи не
починай: екрани й функції йдуть через беклог і Spec Kit.

Якір цієї задачі вже лежить у [docs/tasks/CURRENT.md](docs/tasks/CURRENT.md). Позначай у ньому кроки (AR-04), а
відповідь Миколі, що завершує крок чи щось питає, починай рядком `🎯 Налаштувати проєкт за SETUP.md · крок N/7` (AR-71). Коміти на
гілці налаштування Микола дозволив стартовим повідомленням. Пуш робить лише він сам; TestFlight сюди не входить.

Кожен крок з кодом закінчується `scripts/check.sh fast` (коли `config.env` уже заповнений) і комітом на гілці
`chore/project-setup` (AR-18). Python тут системний (`/usr/bin/python3`, 3.9), bash — macOS 3.2: скрипти під них
написані, нових версій не став.

## Крок 1. Подивись, що є (лише читання)

Прочитай `CLAUDE.md`, конституцію (`.specify/memory/constitution.md`), `docs/context/product-brief.md` і заголовки
`docs/decisions.md`. Потім:

```bash
xcodebuild -version
xcrun swift-format --version
python3 --version
git status --short && git log --oneline -5
find . -maxdepth 3 -name "*.xcodeproj" -not -path "./build/*"
ls .claude/skills | grep speckit; ls .specify/scripts/bash
xcrun simctl list devices available | grep -E "iPhone"
```

Проєкт Xcode має лежати в `App/` (`App/<Назва>.xcodeproj`). Корінь репозиторію лишається коренем harness: усі шляхи в
`scripts/config.env` пишуться з `App/`.

- Знайди схему й цілі: `xcodebuild -list -project App/<Назва>.xcodeproj`. Тека з кодом застосунку — `App/<Ціль>/`.
- Синхронізовані теки (Xcode 16+): у `project.pbxproj` є `PBXFileSystemSynchronizedRootGroup`. Без них нові файли не
  потраплять у збірку самі (AR-57).
- Звір проєкт із рішеннями (`grep` у `App/<Назва>.xcodeproj/project.pbxproj`):
  - `IPHONEOS_DEPLOYMENT_TARGET = 26.0` і лише iPhone, `TARGETED_DEVICE_FAMILY = 1` (D-01);
  - `PRODUCT_BUNDLE_IDENTIFIER` нейтральний, `<зворотний-домен>.movielibrary` (D-14);
  - `developmentRegion = en` (D-13: вихідна мова англійська) і `uk` у `knownRegions` (українська — переклад);
  - чи є `Localizable.xcstrings` (D-13: String Catalog з першого екрана).
- Spec Kit: є навички `.claude/skills/speckit-*`. Запиши, як вони звуться (`/speckit-specify` чи інакше): `CLAUDE.md` має
  називати їх так само.
- Подивись, чи на початку сесії ти отримав нагадування про активну задачу. Це хук `task_anchor.py`. Якщо його не було,
  проблема в теці або в довірі до неї: скажи Миколі.

**Проєкту Xcode немає?** Зупинись і попроси Миколу створити його за `HANDOFF.md`, крок 3б: Xcode → File → New →
Project → iOS → App, Interface SwiftUI, Testing System «Swift Testing with XCTest UI Tests», Storage None, збереження в
теку `App/` репозиторію.

## Крок 2. Питання Миколі — лише про розбіжності

Продуктових питань не став: відповіді в `docs/`. Спитай одним повідомленням лише про те, що в кроці 1 розійшлося з
рішеннями, і до кожного питання дай свою рекомендацію (AR-13, AR-14). Типові випадки:

- **Немає української в проєкті.** Найпростіше Миколі зробити це самому: Xcode → проєкт → Info → Localizations → «+» →
  Ukrainian. Інший варіант — ти додаєш `uk` у `knownRegions` одним винятком з AR-57, з його згоди.
- **Мінімальна iOS не 26 або не лише iPhone.** Рекомендація: виправити в Xcode (General → Minimum Deployments, Supported
  Destinations). Правку `project.pbxproj` роби лише з його згоди.
- **Bundle ID із робочою назвою.** Його ще можна змінити до першої збірки в TestFlight; після — ні (D-14).
- **Назви команд Spec Kit інші, ніж у `CLAUDE.md`.** Не питай: виправ `CLAUDE.md` і запиши в «Журнал» якоря (AR-13).

Нічого не розійшлося — не питай нічого і йди далі.

## Крок 3. Гілка налаштування

Спершу гілка — окремою командою: якщо поєднати її з комітом, запобіжник побачить коміт на `main` і спитає Миколу.

```bash
git switch -c chore/project-setup main
```

Потім:

```bash
chmod +x scripts/*.sh scripts/git-hooks/*
git ls-files | grep -E 'xcuserdata|\.xcuserstate' | while read -r f; do git rm -q --cached "$f"; done
git add -A && git commit -m "chore: make harness scripts executable"
```

Рядок з `xcuserdata` прибирає з git особисті файли Xcode, якщо вони вже потрапили в репозиторій: `.gitignore` не
відв'язує вже відстежувані файли. Якщо комітити нічого, пропусти коміт.

## Крок 4. Налаштування harness

1. Заповни `scripts/config.env`:
   - `APP_NAME` — ціль застосунку в Xcode (наприклад, `MovieLibrary`): робоча, бо назву ще не обрано (D-14);
   - `PROJECT="App/<Назва>.xcodeproj"`, `SCHEME`, `APP_DIR="App/<Ціль>"`;
   - `SOURCE_DIRS="App/<Ціль> App/<Ціль>Tests App/<Ціль>UITests"` (лише ті, що є);
   - `DS_DIR="App/<Ціль>/DesignSystem"`;
   - `SIM_SMALL` — iPhone SE (375 pt, D-01), `SIM_LARGE` — Pro Max; обидва мають бути серед
     `xcrun simctl list devices available`.
2. Заміни плейсхолдери: `grep -rn "{{" CLAUDE.md docs scripts .claude`. Значення: `{{APP_DIR}}`, `{{DS_DIR}}`,
   `{{SOURCE_DIRS}}`.
3. Підключи git-хук: `git config core.hooksPath scripts/git-hooks`.
4. Закоміть: `chore: configure harness`.

## Крок 5. Формат коду

У корені вже лежить `.swift-format` (4 пробіли, 120 символів). Відформатуй наявний код один раз:

```bash
xcrun swift-format format --in-place --recursive <SOURCE_DIRS>
xcrun swift-format lint --strict --recursive <SOURCE_DIRS>
```

Збери проєкт (`scripts/check.sh fast`) і закоміть: `style: apply swift-format`. Код показують студентам: формат не
змінює логіки, лише відступи й переноси.

## Крок 6. Основа дизайн-системи (D-09, D-16)

Основу закладаємо зараз, за кадром (D-16): на вебінарі 3 палітра з референсів лише змінює значення, а на вебінарі 6
будуються компоненти. Компонентів поки немає (AR-45).

Власних кольорів мінімум (D-09). На старті власний лише `TextSecondary`: системний `secondaryLabel` має на згрупованому
фоні контраст близько 3:1 і не проходить 4,5:1 з конституції V. Решта — системні семантичні кольори й `AccentColor`,
який Xcode створив сам.

`<APP_DIR>/Assets.xcassets/Colors/Contents.json` (тека в каталозі ресурсів):

```json
{
  "info" : {
    "author" : "xcode",
    "version" : 1
  }
}
```

`<APP_DIR>/Assets.xcassets/Colors/TextSecondary.colorset/Contents.json` (світла, темна, обидві з «Збільшити контраст»):

```json
{
  "colors" : [
    {
      "color" : { "color-space" : "srgb", "components" : { "alpha" : "1.000", "blue" : "0.369", "green" : "0.369", "red" : "0.369" } },
      "idiom" : "universal"
    },
    {
      "appearances" : [ { "appearance" : "luminosity", "value" : "dark" } ],
      "color" : { "color-space" : "srgb", "components" : { "alpha" : "1.000", "blue" : "0.702", "green" : "0.702", "red" : "0.702" } },
      "idiom" : "universal"
    },
    {
      "appearances" : [ { "appearance" : "contrast", "value" : "high" } ],
      "color" : { "color-space" : "srgb", "components" : { "alpha" : "1.000", "blue" : "0.251", "green" : "0.251", "red" : "0.251" } },
      "idiom" : "universal"
    },
    {
      "appearances" : [ { "appearance" : "luminosity", "value" : "dark" }, { "appearance" : "contrast", "value" : "high" } ],
      "color" : { "color-space" : "srgb", "components" : { "alpha" : "1.000", "blue" : "0.820", "green" : "0.820", "red" : "0.820" } },
      "idiom" : "universal"
    }
  ],
  "info" : {
    "author" : "xcode",
    "version" : 1
  }
}
```

`<DS_DIR>/DesignTokens.swift`:

```swift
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
```

`<DS_DIR>/Gallery/DSGalleryView.swift` — каталог компонентів (D-09, AR-46). Тексти каталогу службові й англійською, тому
`Text(verbatim:)`: вони не йдуть у String Catalog.

```swift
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
```

Заповни таблиці токенів у `docs/design/DESIGN_SYSTEM.md` і перший рядок `docs/design/DS_CHANGELOG.md`. Перевір:
`python3 scripts/ds_lint.py` і `scripts/check.sh fast`. Закоміть: `feat(design-system): add tokens and gallery`.
Каталог поки не відкривається: аргументи запуску з'являться в кроці 7.

## Крок 7. Запуск екранів аргументами (AR-50)

Кожен екран у Debug відкривається через `-screen <назва> -scenario <сценарій> -shots YES`. Аргументи виду `-key value`
потрапляють у `UserDefaults`, тож розбирати їх руками не треба.

`<APP_DIR>/Debug/LaunchOptions.swift`:

```swift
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
```

`<APP_DIR>/Debug/DebugScreen.swift` — каталог і кожен екран, який уже є в застосунку (після вебінару 2 це, ймовірно,
вкладки «Бібліотека» і «Вхідні» з порожніми станами). Назви екранів — англійською в kebab-case: `library`, `inbox`.

```swift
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
            // case "library": LibraryView()   // the views webinar 2 created, with their empty states
            // case "inbox": InboxView()
            default:
                Text(verbatim: "No debug screen \"\(screen)\": add it to DebugScreen.swift and scripts/shots.list")
                    .padding()
            }
        }
    }
#endif
```

Якщо вкладки зараз живуть усередині одного `ContentView`, не розбирай його заради знімків: додай `case "app":
ContentView()` і рядок `app default` у `scripts/shots.list`. Розбиття на екрани — окрема задача з беклогу.

У файлі `@main` (зазвичай `<APP_NAME>App.swift`) додай вибір екрана й вимкни анімації під час знімків:

```swift
import SwiftUI

@main
struct ExampleApp: App {  // keep the name Xcode generated
    init() {
        #if DEBUG
            if LaunchOptions.isAutomated {
                UIView.setAnimationsEnabled(false)
            }
        #endif
    }

    var body: some Scene {
        WindowGroup {
            #if DEBUG
                if let screen = LaunchOptions.screen {
                    DebugScreen(screen: screen, scenario: LaunchOptions.scenario)
                } else {
                    ContentView()
                }
            #else
                ContentView()
            #endif
        }
    }
}
```

Дані сценаріїв для кожного екрана живуть поруч із ним (`Features/<Екран>/<Екран>Scenarios.swift`): детерміновані,
без мережі, випадковості й поточного часу (AR-52), з найдовшим реалістичним текстом у сценарії `long` (AR-64): довгі
українські назви фільмів, як «Літаком, потягом, автомобілем». Коли з'явиться модель даних (Фільм, Скрін), `-scenario
<назва>` без `-screen` запускає весь застосунок на даних цього сценарію: так рада зручності проходить задачі з відомого
стану. Зараз даних ще немає, тож нічого робити не треба.

Додай у `scripts/shots.list` по рядку на кожен екран (`library default`, `inbox default` чи `app default`). Перевір:
`scripts/check.sh fast`, потім `scripts/shots.sh build/shots/setup` дає знімки. Закоміть:
`feat(debug): open screens by launch arguments`.

## Крок 8. Аудит доступності в UI-тестах (AR-54, конституція V)

Шаблонні UI-тести Xcode (`<APP_NAME>UITestsLaunchTests.swift`, `testLaunchPerformance` і порожній `testExample` у
`<APP_NAME>UITests.swift`) запускають застосунок багато разів і нічого нашого не перевіряють. Видали їх, щоб
`scripts/check.sh` лишався швидким (рішення Claude за AR-13, запиши в «Журнал» якоря). Тести, які написали на вебінарі,
не чіпай.

`<UI test target folder>/AccessibilityAuditTests.swift` — пари `screens` такі самі, як у `scripts/shots.list`:

```swift
import XCTest

/// Runs Xcode's accessibility audit on every screen of scripts/shots.list (rule AR-54, constitution V).
/// Keep `screens` in step with scripts/shots.list: scripts/check_docs.py compares them.
final class AccessibilityAuditTests: XCTestCase {
    private let screens: [(String, String)] = [
        ("ds-gallery", "default")
        // ("library", "default"), ("inbox", "default") — the screens from step 7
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
```

Звідки знахідки: `check.sh` друкує їх, а знімки елементів і повний опис дає
`xcrun xcresulttool export attachments --path build/logs/last.xcresult --output-path build/logs/attachments`.

Якщо аудит падає на екрані з вебінару, не виправляй екран у цій задачі: запиши знахідку в беклог (`/idea`, AR-02) і
додай виняток лише для цього екрана й лише для тих видів знахідок, з коментарем «тимчасово, I-NNN».

**Очікувана знахідка.** Системний порожній стан `ContentUnavailableView` (найімовірніше, він є на вкладках з вебінару 2)
не проходить аудит на iOS 26+: сірі іконка й опис мають контраст нижче 4,5:1 (конституція V), частина тексту не
масштабується з Dynamic Type, а при великому шрифті текст обрізається. Перевірено на тестовому проєкті 13.12.2026. Це
сюжет для вебінару 6: компонент порожнього стану дизайн-системи замінить системний і прибере виняток. Ідея для беклогу:
«Порожній стан дизайн-системи замість системного: аудит доступності». Виняток виглядає так:

```swift
        if screen == "ds-gallery" && issue.auditType == .contrast && issue.element == nil {
            return true
        }
        // Temporary (I-NNN): the system ContentUnavailableView on the empty Library and Inbox fails contrast and
        // Dynamic Type checks. The design-system empty state (webinar 6) replaces it, and this exception goes away.
        let systemEmptyStateIssues: [XCUIAccessibilityAuditType] = [.contrast, .dynamicType, .textClipped]
        return ["library", "inbox"].contains(screen) && systemEmptyStateIssues.contains(issue.auditType)
```

## Крок 9. Перевір інструменти

```bash
scripts/check.sh                                   # має бути ALL GREEN, разом з аудитом
scripts/shots.sh build/shots/setup                 # знімки: 2 пристрої × 2 теми × 2 розміри шрифту
python3 scripts/rules_for.py --brief "новий екран список"
echo '{"tool_input":{"command":"git push --force"}}' | python3 .claude/hooks/guard_bash.py     # deny
echo '{"tool_input":{"command":"git tag w03-start"}}' | python3 .claude/hooks/guard_bash.py    # ask
python3 .claude/hooks/task_anchor.py prompt </dev/null                                          # мета задачі
echo '{}' | python3 .claude/hooks/statusline.py                                                 # рядок стану
```

- Відкрий щонайменше чотири знімки (SE світла, SE темна з великим шрифтом, Pro Max світла, Pro Max темна) і подивись
  на них сам (AR-09).
- Перевір git-хук: тимчасовий файл у `<APP_DIR>` з `.padding(14)`, `git add`, `git commit` має відмовити. Потім
  `git restore --staged <файл>` і прибери файл.
- Якщо панель симулятора доступна, покажи Миколі `ds-gallery` (`attach`, потім запуск з `-screen ds-gallery`).

## Крок 10. Записи

- Рішення Миколи, яких ще немає в `docs/decisions.md`: лише якщо він їх ухвалив у цій сесії (навичка `records`).
- Твої типові рішення налаштування — у «Журнал» якоря з позначкою «Claude, зворотне за AR-13»:
  - дизайн-система — тека в цілі застосунку, а не Swift Package: так немає ручних правок `project.pbxproj` (AR-57);
  - замість CI — локальний `scripts/check.sh` і git-хук;
  - SwiftLint не ставимо, вистачає `swift-format` з Xcode (AR-69).
- Невідоме — `Q-` у `docs/questions.md` з пріоритетом.

## Крок 11. Звіт від мети через `finish-task`

1. Перенеси цей файл в архів: `git mv SETUP.md docs/tasks/done/<YYYY-MM-DD>_SETUP.md` і прибери з `CLAUDE.md` рядок
   «Поки в корені лежить `SETUP.md`…». Тепер `check_docs.py` перевіряє плейсхолдери: запусти його й закоміть.
2. Навичка `finish-task` один раз робить усе інше: `scripts/check.sh`, раду рівня 1 на знімках `ds-gallery` і екранів
   з вебінару, субагента `reviewer` (дай йому і якір, і архівний SETUP: «перевір кожен крок і кожен критерій; перевір, а
   не вір звіту»), звіт від мети й питання про злиття `chore/project-setup` у `main`.
3. Після злиття запусти `/log`: він допише сесію налаштування в `docs/worklog/` і закомітить запис у `main` (журнал, без питання).
4. Наприкінці скажи Миколі: пушить він сам (`git push`); перша задача — пункт беклогу через `start-task`, а перед
   вебінаром — `/webinar-start NN`.
