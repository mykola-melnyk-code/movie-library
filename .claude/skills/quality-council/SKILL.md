---
name: quality-council
description: Use before calling any visible interface change done (screen, state, flow, design-system component), after fixing what a council found, and whenever Mykola asks how something looks, whether it is good, premium or AI-made, or asks for a score, a council, a usability test or a user simulation. Runs the UI craft, aesthetics and usability councils at the cheapest tier that covers the change and gates «готово» on the result.
---

# Quality councils

Three councils score the **built app in the simulator**, never the code or the plan:

| Council | File | Judges | Unit |
|---|---|---|---|
| UI craft | [ui.md](ui.md) | the parts are right: hierarchy, type, colour, spacing, layout, components, states, copy, icons, interaction, accessibility | screen |
| Aesthetics | [aesthetics.md](aesthetics.md) | the whole is beautiful and has its own character | screen |
| Usability | [usability.md](usability.md) | real people get their tasks done | flow |

**Gate for each council that ran:** total ≥ 8,0, no dimension under its floor, no Blocker; usability also needs no
failed task. Report them side by side: «Рівень 2 · UI 8,4 · Естетика 8,1 · Зручність 8,6 → ПРОЙШЛО». Never round up.

**Where this sits:** build → your own look at the screenshots → councils → fix → re-run what failed → `finish-task`.

## 1. Pick the tier (cost first)

One reviewer subagent costs roughly 100–150k tokens. Pick the lowest tier that covers the change and say which and why.

| Tier | When | What runs | Agents |
|---|---|---|---|
| **0 · Measure** | every edit while building | `scripts/check.sh fast` (ds-lint), `scripts/shots.sh` for the touched screens, your own look; the accessibility audit UI test | 0 |
| **1 · Quick** | copy fix, one component, bug fix, no layout change | UI craft only, changed screens, **one** `ui-craft-reviewer` covering all 11 dimensions | 1 |
| **2 · Change** | new screen or state, changed step in a flow, layout change, new DS component, new section, design-system foundation change | `ui-craft-reviewer` (all UI) + `art-director` (all aesthetics) on changed screens; usability on **changed flows only**, one `test-user` per affected person type | 2 + people |
| **3 · Full** | only before a TestFlight build (D-15), or when Mykola asks for it | every reviewer in every council (see each file), every person type, all screenshots | 6 + people |

**Escalate one tier, up to tier 2,** for deleting data, permission prompts (photos, notifications), privacy and the
first launch: mistakes there cost the most (constitution II). Tier 3 stays for TestFlight builds (D-15).
**No council** for changes with no visible effect (tests, tooling, docs).

**Saving rules**
- Measure before you convene. What a script finds (raw values, clipped text, contrast, small hit areas) is fixed first;
  a council is never spent on it.
- Shared inputs. Take the screenshots and the walks once; every reviewer gets the same files.
- Re-run only what failed: the failed dimensions, the changed screens, one agent.
- Reviewers run on Sonnet (their agent files say so); you, the chair, stay on your model. Reviewers only read, so they
  may run in parallel.

## 2. Inputs (prepare once)

1. **The brief** for each screen from the anchor (AR-25): role and moment, the one question, P1/P2/P3.
2. **Screenshots:** `scripts/shots.sh build/shots/<task> <screen> [<screen> …]`. Default matrix: small and large
   iPhone × light and dark × `large` and `accessibility-large` text × every scenario of the screen in
   `scripts/shots.list`. Tier 1 may narrow it with `DEVICES=small APPEARANCES=<the one you changed>`.
3. **Measure output:** `python3 scripts/ds_lint.py` and the accessibility audit result from `scripts/check.sh`.
4. **For aesthetics:** blurred and greyscale copies (`sips -s format png --resampleWidth 120 <in> --out <out>` gives a
   quick blur stand-in by downscaling; `sips -m "/System/Library/ColorSync/Profiles/Generic Gray Profile.icc" <in> --out <out>`
   gives greyscale) and one already-approved screen of the same kind as reference, if one exists.
5. **For usability:** the person types from `docs/context/product-brief.md` and three tasks each (see usability.md).

## 3. Convene

Brief each reviewer with its agent name and only what it needs:

> Ти `<agent>`. Рада: `<UI | естетика>`, рівень `<N>`. Виміри: `<list>`. Бриф екрана: `<…>`.
> Знімки: `<paths>`. Вимірювання: `<ds_lint and audit output>`. Оцінки від 0 до 10 за якорями з
> `.claude/skills/quality-council/<file>.md`. Кожна оцінка нижче 9 має доказ: знімок, місце на ньому, причину (AR-37).
> Поверни таблицю «вимір · оцінка · знахідка (доказ)» і список Blocker. Чужих оцінок ти не бачиш.

Reviewers score independently. Usability walks are described in usability.md.

## 4. Merge and gate (you are the chair)

- Where two reviewers scored the same dimension: take the lower score when they differ by 2 or more and both cite
  evidence; otherwise the average. Never change a score without new evidence.
- Total = Σ(score × weight) / 100, one decimal. Apply the floors and Blockers from each council's file.
- Fixes ordered by weight × (10 − score) across all councils that ran: the biggest gain first.

## 5. Report

Save `docs/design/councils/<YYYY-MM-DD>_<screen-or-flow>.md` (Ukrainian):

```
# <екран або потік> · рівень N · <дата>

Бриф: <роль · момент · одне питання>. Знімки: build/shots/<task>/ (не в git).

## UI · <total> · <ПРОЙШЛО | НЕ ПРОЙШЛО>
| Вимір | Оцінка | Вага | Знахідка (доказ) |
| Ієрархія | 8 | 15 | Сума конкурує із заголовком на SE (se_light_large_home_default.png, верх) |
…
Пороги: OK | <вимір нижче порогу>. Блокери: немає | <…>.

## Естетика · …
## Зручність · … (таблиця задач, потім таблиця вимірів)

## Що виправити (вага × втрачені бали)
1. …

## Повторний прогін
<до → після, лише змінені виміри>
```

Fix, re-run the failed dimensions, append the result under «Повторний прогін». **At most two re-runs.** If the gate
still fails, stop and report to Mykola in four lines (goal, scores, what blocks, options): polishing without end is the
rabbit hole this project avoids (AR-38). The line for `finish-task` is the summary:
«Рівень N · UI x,x · Естетика x,x · Зручність x,x → ПРОЙШЛО».
Write scores with a decimal comma: 8,4.
