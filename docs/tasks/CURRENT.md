# Задача: Налаштувати проєкт за SETUP.md

- **Статус:** активна
- **Гілка:** chore/project-setup
- **Специфікація:** —
- **Беклог:** —
- **Почато:** 2026-12-15
- **Де:** файли й теки, які називає SETUP.md (`scripts/config.env`, `docs/design/`, `docs/tasks/`, `CLAUDE.md`, теки `App/` застосунку й тестів; з дозволу Миколи — AR-57 у `docs/rules/ios.md`)
- **Бюджет:** до 3 спроб на одну проблему; кожну невдалу спробу — рядком у «Журнал» (AR-03)

## Мета (словами Миколи)

> Я буду працювати в соло. Це буде нативний iOS застосунок. … Почни з розумних налаштувань.

## Готово, коли

- [x] `scripts/config.env` заповнений шляхами з `App/`, плейсхолдерів `{{…}}` не лишилось
- [x] каталог `ds-gallery` і кожен екран з вебінару відкриваються аргументами `-screen … -scenario …`, `scripts/shots.sh` дає знімки, і їх переглянуто
- [x] основа дизайн-системи є: `DesignTokens.swift`, колір `TextSecondary` в Asset Catalog, каталог; `ds_lint` зелений
- [x] `scripts/check.sh` зелений, разом з аудитом доступності
- [x] хуки працюють: запобіжник git, нагадування мети, рядок стану, git-хук перед комітом
- [ ] розбіжності з рішеннями (iOS 26, Bundle ID, українська) з'ясовано з Миколою, невідоме — `Q-`, рецензент перевірив

## Поза межами

- екрани продукту й продуктові рішення: вони йдуть через беклог і Spec Kit після налаштування
- палітра з референсів (вебінар 3) і компоненти (вебінар 6)
- пуш, теги вебінарів, TestFlight

## Кроки

- [x] 1. Подивитись, що є, і звірити з рішеннями (SETUP, кроки 1–2)
- [x] 2. Гілка, `config.env`, git-хук, формат коду (кроки 3–5)
- [x] 3. Основа дизайн-системи (крок 6)
- [x] 4. Запуск екранів аргументами (крок 7)
- [x] 5. Аудит доступності й перевірка інструментів (кроки 8–9)
- [x] 6. Записи (крок 10)
- [ ] 7. Звіт від мети, злиття, `/log` (крок 11) ← зараз

## Правила

AR-01, AR-03, AR-04, AR-05, AR-08, AR-13, AR-18, AR-21, AR-42, AR-47, AR-50, AR-54, AR-56, AR-57, AR-58, AR-71

## Журнал

- 2026-12-15 · почато. Xcode 27.2 зберіг проєкт у `App/MovieLibrary.xcodeproj/project.xcproj` (JSON) замість
  `project.pbxproj`: звіряю в ньому (вказівка Миколи). Збігається з рішеннями: `IPHONEOS_DEPLOYMENT_TARGET` 26.0,
  `TARGETED_DEVICE_FAMILY` 1 (D-01); Bundle ID `ua.mykolamelnyk.movielibrary` (D-14); `localizations.development` `en`,
  `supported` `uk` (D-13); цілі — синхронізовані теки (`"kind": "folder"`, AR-57). Навички Spec Kit звуться `speckit-*`,
  як у `CLAUDE.md`: правка не потрібна. Хук `task_anchor.py` нагадав мету на старті.
- 2026-12-15 · розбіжності, відповіді Миколи: (1) каркаса вкладок з вебінару 2 немає, лише шаблон Xcode → реєструю шаблон
  як екран `app`, каркас — ідеєю в беклог; (2) AR-57 називає лише `project.pbxproj` → виправити в цій задачі («Де»
  доповнено); (3) `Localizable.xcstrings` немає → Микола створює String Catalog у Xcode сам.
- 2026-12-15 · крок 3 SETUP: скрипти вже виконувані, `xcuserdata` у git немає — коміт «make harness scripts executable»
  пропущено. `config.env` заповнено, плейсхолдери замінено, `core.hooksPath` = `scripts/git-hooks`.
- 2026-12-15 · крок 5 SETUP: `swift-format` змінив лише порядок імпортів у `MovieLibraryTests.swift`; `check.sh fast` зелений.
- 2026-12-15 · крок 6 SETUP: `DesignTokens.swift`, `Colors/TextSecondary`, `DSGalleryView` — дослівно за SETUP; `ds_lint` і
  `check.sh fast` зелені. Контраст `TextSecondary` пораховано за WCAG: 5,8:1 і вище у світлій, 6,7:1 і вище в темній.
  Стовпці «Коли» в таблицях токенів `DESIGN_SYSTEM.md` — мої типові підказки (Claude, зворотне за AR-13).
- 2026-12-15 · крок 7 SETUP: `LaunchOptions`, `DebugScreen` (`ds-gallery`, `app` — шаблонний `ContentView`), вибір екрана в
  `MovieLibraryApp`; у `shots.list` — `ds-gallery default`, `app default`. `shots.sh build/shots/setup` дав 16 знімків;
  переглянуто SE світла, SE темна з великим шрифтом, Pro Max світла (каталог) і Pro Max темна (`app`): обрізань немає.
- 2026-12-15 · крок 8 SETUP: шаблонний `MovieLibraryUITests.swift` (лише `testExample` і `testLaunchPerformance`) видалено,
  щоб `check.sh` лишався швидким (Claude, зворотне за AR-13); `AccessibilityAuditTests` перевіряє `ds-gallery` і `app`.
- 2026-12-15 · спроба 1 (`check.sh`): аудит упав на `ds-gallery` — три знахідки контрасту, прив'язані до тексту рядків
  `backgroundGrouped`, `separator`, `accent`. Причина: рядок `List` — один елемент доступності, його рамка охоплює
  квадратик кольору, і аудит міряє квадратик проти фону рядка; виняток із SETUP (`element == nil`) цього не покриває.
  Виправлення в каталозі: `.accessibilityElement(children: .contain)` на рядках із фігурами (колір, відступи, радіуси) —
  текст стає окремим елементом. Аудит пройшов, `check.sh` повний — ALL GREEN (Claude, зворотне за AR-13).
- 2026-12-15 · крок 9 SETUP: `rules_for.py` дає список; `guard_bash.py`: `push --force` → deny, `tag` → ask;
  `task_anchor.py` і `statusline.py` показують крок 5/7; git-хук відхилив коміт файлу з `.padding(14)`, файл прибрано.
- 2026-12-15 · Микола створив `Localizable.xcstrings` у Xcode (вихідна мова `en`). Xcode сам додав у `project.xcproj`
  один рядок — `SWIFT_EMIT_LOC_STRINGS = YES` на рівні проєкту: це пояснення правки файлу проєкту за AR-57.
- 2026-12-15 · крок 9 SETUP: каталог показано в панелі симулятора (iPhone 17 Pro, `-screen ds-gallery`).
- 2026-12-15 · крок 10 SETUP, типові рішення налаштування (Claude, зворотне за AR-13, Микола може переглянути):
  дизайн-система — тека в цілі застосунку, а не Swift Package: так файл проєкту не правиться руками (AR-57); замість CI —
  локальний `scripts/check.sh` і git-хук; SwiftLint не ставимо, вистачає `swift-format` з Xcode (AR-69).
- 2026-12-15 · записи: AR-57 називає `project.xcproj` і `project.pbxproj` (погоджено з Миколою); I-010 отримав уточнення
  замість нової ідеї-дубля; нові питання Q-004 (перевірка на iOS 26) і Q-005 (альбомна орієнтація). Нових рішень `D-`
  у сесії не ухвалено.
