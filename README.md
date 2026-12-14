# Бібліотека фільмів зі скрінів

iOS-застосунок, який перетворює скріни з рекомендаціями фільмів на особисту бібліотеку. Кидаєш скріни — застосунок розпізнає фільми й серіали, ти підтверджуєш, вони потрапляють у бібліотеку.

Проєкт будується публічно на вебінарах курсу **Mobile Apps Design** у Projector (грудень 2026 — березень 2027). Кожен вебінар — тег у Git: `wNN-start` / `wNN-end`. Щоб побачити стан проєкту на будь-якому вебінарі:

```bash
git checkout w05-end
```

## Як влаштовано

- **SwiftUI, iOS 26+, тільки iPhone.** Розпізнавання тексту — Vision, на пристроях з Apple Intelligence — модель Apple. Дані про фільми — TMDB.
- **Spec Driven Development** з [GitHub Spec Kit](https://github.github.com/spec-kit/): специфікації в `specs/`, принципи проєкту — `.specify/memory/constitution.md`.
- **Відкритий процес:** рішення — `docs/decisions.md`, план — `docs/plan.md`, беклог — `BACKLOG.md`, лог роботи — `docs/worklog/`, записи вебінарів — `docs/devlog/`.
- **Як працює ШІ-агент:** правила — `CLAUDE.md` і `docs/rules/`, поточна задача з метою й прогресом — `docs/tasks/CURRENT.md`, перевірки — `scripts/check.sh`, дизайн-система в коді — `docs/design/DESIGN_SYSTEM.md` (D-15).

## Запуск

1. Xcode 26 або новіший.
2. Отримай власний безкоштовний ключ API на [themoviedb.org](https://www.themoviedb.org/settings/api) (розділ API у налаштуваннях акаунта).
3. Скопіюй `Config/Secrets.example.xcconfig` у `Config/Secrets.xcconfig` і впиши ключ. Цей файл не потрапляє в Git.
4. Відкрий `App/` в Xcode і запусти на iPhone або симуляторі.

## Атрибуція

This product uses the TMDB API but is not endorsed or certified by TMDB.
