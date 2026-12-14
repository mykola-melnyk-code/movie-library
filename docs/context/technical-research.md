# Технічне дослідження

*Факти, на яких тримаються рішення. Перевірено 06–08.12.2026. Якщо факт впливає на реалізацію — перевір актуальність за джерелом.*

## Платформа і пристрої

- **iOS 27** (вийшла у вересні 2026) підтримує ті самі iPhone, що й iOS 26: iPhone 11 і новіші, iPhone SE 2-го покоління і новіші. iOS 26 не отримали iPhone XS / XS Max / XR. — [MacRumors, 09.09.2026](https://www.macrumors.com/2026/09/09/which-iphones-support-every-ios-27-feature/), [TechRadar](https://www.techradar.com/phones/ios/ios-27-and-siri-ai-compatibility-explained)
- **Поширення:** у червні 2026 iOS 26 стояла на 86% iPhone, випущених за останні чотири роки. — [9to5Mac, 10.06.2026](https://9to5mac.com/2026/06/10/ios-26-adoption-grows-but-still-lags-slightly-behind-ios-18/)
- **Apple Intelligence** (потрібна для моделі Apple): iPhone 15 Pro / Pro Max, усі iPhone 16 і 17. — [Tom's Guide](https://www.tomsguide.com/uk/phones/iphones/ios-27-supported-devices-see-which-iphones-did-and-didnt-make-the-cut)

## Foundation Models (модель Apple)

- З iOS 26: доступ до моделі на пристрої, керована генерація (`@Generable`) — модель гарантовано повертає дані у форматі Swift-типу. Потрібна iOS 26, пристрій з Apple Intelligence, увімкнена Apple Intelligence. — [Apple Developer](https://developer.apple.com/documentation/foundationmodels), [Cult of Mac](https://www.cultofmac.com/news/apple-foundation-models-framework)
- **iOS 27 (WWDC26):**
  - мультимодальні промпти — зображення разом із текстом; інструменти Vision (OCR, штрихкоди) модель може викликати сама, на пристрої; — [WWDC26: Apple Intelligence](https://developer.apple.com/wwdc26/guides/apple-intelligence/), [сесія 237](https://developer.apple.com/videos/play/wwdc2026/237)
  - протокол Language Model: той самий API для моделей Apple і хмарних (Claude, Gemini тощо); — [WWDC26: Machine Learning](https://developer.apple.com/wwdc26/guides/machine-learning/)
  - Private Cloud Compute безкоштовно для учасників App Store Small Business Program із застосунками до 2 млн завантажень;
  - фреймворк Evaluations для перевірки ШІ-функцій.
- **Обмеження мови:** розробники повідомляють, що фреймворк недоступний, якщо мова системи не з підтримуваних. Української в офіційному списку немає (неофіційно модель обробляє український текст). **Перевірити на пристрої з українською мовою в перший тиждень.** — [Apple Developer Forums 805378](https://developer.apple.com/forums/thread/805378), [тест 54 мов](https://dev.to/twe4k/i-tested-apples-on-device-model-in-54-languages-3bd8)

## Vision (розпізнавання тексту)

- `RecognizeTextRequest` / `VNRecognizeTextRequest` працює на пристрої, без мережі. Ревізія 3 (з iOS 16) — та, що стоїть за Live Text. — [WWDC22 10024](https://developer.apple.com/videos/play/wwdc2022/10024), [документація](https://developer.apple.com/documentation/vision/recognizetextrequest)
- **Кирилиця / українська:** не підтверджено документально в рамках дослідження. Перевірити через `supportedRecognitionLanguages` і на реальних скрінах.

## TMDB

- Безкоштовно для некомерційних проєктів за умови атрибуції. — [TMDB FAQ](https://developer.themoviedb.org/docs/faq)
- **Атрибуція:** схвалений логотип TMDB (без змін), менш помітний за логотип застосунку; напис "This product uses the TMDB API but is not endorsed or certified by TMDB."; у розділі «Про застосунок» / «Подяки»; посилання на themoviedb.org; називати тільки «TMDB» або «The Movie Database». — [TMDB FAQ](https://developer.themoviedb.org/docs/faq), [логотипи](https://www.themoviedb.org/about/logos-attribution)
- **Пошук** шукає за оригінальними, перекладеними й альтернативними назвами; є окремі пошуки фільмів, серіалів і загальний (multi — фільми, серіали, люди). — [Search Movie](https://developer.themoviedb.org/reference/search-movie)
- **Ліміт:** жорсткий ліміт 40 запитів / 10 с знято у 2019; зараз орієнтовно ~40 запитів/с, може змінюватися. На 429 — пауза. — [довідка](https://lorenzopant-tmdb-docs.vercel.app/docs/getting-started/options/rate-limiting)

## Вебпошук (чому не використовуємо)

- Google Custom Search JSON API закрито для нових клієнтів, вимикається 01.01.2027. — [Google Developers](https://developers.google.com/custom-search/v1/overview)
- Bing Search API Microsoft закрила 11.08.2025. — [Firecrawl](https://www.firecrawl.dev/blog/google-search-json-api-alternative)
- Лишаються платні посередники — для пошуку фільмів не кращі за TMDB.

## SwiftData + CloudKit

- Приватна база користувача; місце — в iCloud користувача.
- Вимоги до схеми: усі властивості з типовими значеннями або необов'язкові; зв'язки необов'язкові; без `@Attribute(.unique)`.
- Після розгортання схеми в продакшн (TestFlight теж працює з продакшн-середовищем) — тільки додавання полів.
- Можна мати кілька `ModelConfiguration`: одна з CloudKit (бібліотека), одна без (Вхідні).

## Spec Driven Development

- **GitHub Spec Kit** — інструментарій SDD; підтримує Claude Code; команди `/speckit.constitution`, `/speckit.specify`, `/speckit.clarify`, `/speckit.plan`, `/speckit.tasks`, `/speckit.implement`. Стабільний реліз v1.0.6 (вересень 2026). — [Spec Kit](https://github.github.com/spec-kit/), [практичний гайд](https://www.augmentcode.com/guides/github-spec-kit-practical-guide-sdd-workflow)
- Встановлення: `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`, ініціалізація в наявній папці: `specify init --here --ai claude`.

## Xcode і агент

- З Xcode 26.3 Xcode має власний MCP-сервер для зовнішніх агентів. Увімкнути: Xcode → Settings → Intelligence → дозволити зовнішнім агентам користуватися інструментами Xcode; підключити до Claude Code: `claude mcp add --transport stdio xcode -- xcrun mcpbridge`. Дає агенту збірку, діагностику, пошук у документації, превʼю SwiftUI. — [Apple: Giving external agents access to Xcode](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode)
- Альтернатива / доповнення — відкритий XcodeBuildMCP: збірка, тести, симулятор, налагодження без відкритого Xcode. — [GitHub](https://github.com/getsentry/XcodeBuildMCP)
- **Збирати iOS-застосунок можна тільки на Mac.** Claude Code має працювати локально на Mac (термінал або десктоп-застосунок), а не в хмарній сесії.

## Відкриті питання

Відкриті питання тепер ведуться в [docs/questions.md](../questions.md) (D-15); тут — історія.


1. ~~Чи доступна модель Apple з українською мовою системи?~~ **Так**, на обох пристроях автора (D-12).
2. ~~Чи читає Vision кирилицю?~~ **Live Text виділяє кирилицю коректно** (D-12). Якість на еталонному наборі — виміряти на вебінарі 4 (Q-001).
3. Як працює `PhotosPicker` з фільтром скріншотів на iOS 26 і чи віддає ідентифікатор фото без повного доступу (потрібно для видалення оригіналів)? → Q-002
4. Чи не виглядає сітка строкатою з українськими й оригінальними постерами? → Q-003
