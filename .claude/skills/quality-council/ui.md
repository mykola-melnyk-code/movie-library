# UI craft council

Scores whether the parts of a screen are right. Unit: one screen, all its scenarios.

## Dimensions

| # | Dimension | Weight | Floor | What it asks (iOS) |
|---|---|---|---|---|
| H | Hierarchy | 15 | 7 | Is the P1 fact from the brief the most prominent thing on the small iPhone? One primary action? Levels read title → key fact → details → meta? |
| T | Typography | 12 | 6 | Only DS text styles; at most 4 sizes per screen; weights regular/medium/semibold (bold rare); numbers `monospacedDigit` in columns; no truncation of key data at `accessibility-large`; no ALL-CAPS tracked labels |
| C | Colour | 10 | 6 | Only DS colour tokens and system hierarchical styles; accent only for action, selection and focus; status colour always with a word or symbol; dark theme as good as light, not inverted |
| S | Spacing and rhythm | 10 | 6 | Only spacing tokens; related closer than unrelated; same gap for the same relation everywhere; rows comfortable, not cramped |
| L | Layout and alignment | 10 | 6 | Shared leading edges; safe areas respected (notch, Dynamic Island, home indicator); nothing clipped on the small iPhone; sensible line length on the large one; no horizontal scroll unless intended |
| K | Components and system | 10 | 6 | DS components used as they are (no restyling modifiers); system components where they fit (List, Form, sheet, Menu, DatePicker); no one-off copies; correct variants and sizes |
| ST | States and edge cases | 10 | 7 | Loading, empty, error, offline, one, many, longest text, permission denied; each designed, not default (AR-29) |
| W | Copy | 8 | 6 | Glossary words; verbs on buttons; errors say what happened and what to do; no trailing periods in one-liners; correct plurals and cases in the UI language |
| I | Icons and imagery | 5 | 5 | SF Symbols in one rendering mode and weight that matches the text; each symbol means one thing; no decorative noise or emoji |
| X | Interaction and feedback | 5 | 6 | Pressed and disabled states; the result of every action is visible; swipe actions and context menus where iOS users expect them; haptics only where they mean something; motion short, respects Reduce Motion |
| A | Accessibility | 5 | 7 | Contrast ≥ 4.5:1 (3:1 large text and controls); VoiceOver labels and order; hit areas ≥ 44×44 pt; works at the largest text size; the audit UI test passes |

Weights sum to 100. Total = Σ(score × weight) / 100, one decimal.

## Anchors (every dimension)

- **10:** nothing to fix; a senior iOS designer would ship it.
- **8:** two or three small nits, none visible at first glance.
- **6:** a visible flaw a person would notice, but the task still works.
- **4:** the flaw changes how the screen reads, or it breaks on one device, theme or text size.
- **2:** the dimension is mostly wrong (raw values throughout, no states).
- **0:** missing entirely (no error state at all).

Odd scores only between two anchors. Every score below 9 needs a finding with evidence: the screenshot file, where on
it, and why it matters to the person (AR-37).

## Blockers (fail regardless of total)

A crash or a dead end; wrong data shown; lost input; unreadable text; key content clipped or hidden at
`accessibility-large`; a control that cannot be reached with VoiceOver; content under the status bar or home indicator.

## Reviewers

| Tier | Reviewer | Dimensions |
|---|---|---|
| 1, 2 | `ui-craft-reviewer` | all 11 |
| 3 | `ui-craft-reviewer` | H, T, C, S, L, I, ST, X |
| 3 | `ds-keeper` | K, plus the token part of C and S (runs `python3 scripts/ds_lint.py`) |
| 3 | `copy-editor` | W |
| 3 | `a11y-reviewer` | A, plus contrast in C |
