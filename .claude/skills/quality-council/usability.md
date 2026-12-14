# Usability council

Scores **flows, not screens**. Simulated people do real tasks in the running app in the simulator, and the council
rates what happened. Opinions without a walk don't count.

## 1. The walk (evidence first)

For each flow, take the person types from `docs/context/product-brief.md` («Для кого») that use it. For each, write **3 tasks** in the
person's own words: the main job, an edge case, an error case. Example: «Додати вчорашню пробіжку, яку забув записати»,
«Знайти, чому серія обнулилась», «Скасувати запис, який зберіг помилково».

Each task is walked by a `test-user` subagent in the simulator, from the app's start screen, with no hints:
- it drives the app with the iOS simulator control tool (`screenshot`, `tap`, `swipe`, `text`);
- it gets only the person brief and the tasks: no code, no spec, no anchor, so it behaves like a newcomer;
- walks run **one at a time** on `SIM_SMALL` from `scripts/config.env`. No clones: the guard forbids deleting
  simulators, so a clone could never be removed (AR-22).

**Before each walk the chair prepares the device** (the `test-user` never sees these commands):

```bash
. scripts/config.env
xcodebuild -project "$PROJECT" -scheme "$SCHEME" -destination "generic/platform=iOS Simulator" \
  -derivedDataPath build/DerivedData build              # or reuse the build from scripts/shots.sh
APP=$(find build/DerivedData/Build/Products/Debug-iphonesimulator -maxdepth 1 -name "*.app" ! -name "*-Runner.app" | head -1)
BUNDLE=$(/usr/libexec/PlistBuddy -c "Print CFBundleIdentifier" "$APP/Info.plist")
# boot SIM_SMALL if it is off (remember to shut it down afterwards), then:
xcrun simctl install <UDID> "$APP"
xcrun simctl launch --terminate-running-process <UDID> "$BUNDLE" -scenario <scenario>
```

`-scenario` without `-screen` runs the whole app on that scenario's data (SETUP.md, step 7), so every walk starts from a
known state. Name the scenario and the device in the `test-user` brief.

Record per task:
- **Outcome:** done, done with help, failed.
- **Steps:** taps and inputs taken, against the shortest path.
- **Detours:** going back, wrong taps, menus opened and closed.
- **Hesitations:** where the next step wasn't obvious, with the screenshot and the reason.
- **Errors:** what went wrong, whether the app prevented it, whether the person could recover.
- **Words:** labels the person had to guess.

Walk at the default text size on the small iPhone; repeat one task per person at `accessibility-large`.

**No simulator control tool in this session?** Say so, and run a cognitive walkthrough on the shots instead (the chair
steps through screenshots task by task). Mark the report «без проходу в симуляторі»: it cannot pass tier 3.

## 2. Dimensions

| # | Dimension | Weight | Floor | Scored from |
|---|---|---|---|---|
| TS | Task success | 20 | 8 | Share of tasks done without help (10 = all, 8 = one with help, 5 = one failed) |
| EF | Efficiency | 12 | 6 | Steps against the shortest path (10 ≤ 1.2×, 8 ≤ 1.5×, 6 ≤ 2×, 4 > 2×), plus detours |
| CL | Clarity of next step | 12 | 7 | Hesitations (10 = none, 8 = one minor, 6 = two, or one at a decision point) |
| FB | Feedback and status | 10 | 7 | After every action the result and the new state are visible |
| ER | Error prevention and recovery | 10 | 7 | Destructive actions confirmed or undoable; errors say what happened and what to do; input never lost |
| CT | Control and freedom | 8 | 6 | Cancel, back, swipe-to-dismiss and undo where expected; no dead ends; drafts kept |
| CO | Consistency | 8 | 6 | The same action looks and is called the same everywhere; iOS conventions followed (navigation, sheets, swipe actions) |
| RR | Recognition over recall | 8 | 6 | Options visible; context carried; nothing to remember between screens |
| CG | Cognitive load | 6 | 6 | One decision per step; good defaults; no wall of fields; progressive disclosure |
| PF | Person fit | 6 | 7 | Each person type sees what it needs at its moment of use (one hand, on the move, at night) |

Weights sum to 100.

## 3. Council

| Reviewer | Does |
|---|---|
| `test-user`, one per person type | walks its 3 tasks; scores TS, EF, CL for its walks |
| the chair (you) as usability lead | scores FB, ER, CT, CO, RR, CG, PF from all walks and checks every claim against the screenshots |

Brief for a `test-user`:

> Ти `test-user`. Ти — <опис людини з product-brief.md: хто, коли й де користується, що їй треба>. Застосунок відкритий у
> симуляторі <назва пристрою>. Зроби три задачі: 1) … 2) … 3) …. Код і документи не читай. Після кожного кроку роби
> знімок. Поверни таблицю: задача · результат · кроки · вагання (знімок, причина) · помилки · слова, які довелось вгадувати.

## 4. Gate

Total ≥ 8.0; no dimension below its floor; **no task failed**; no Blocker (lost input, wrong data, dead end, an action
with no visible result).

## 5. Report

Per flow: the task table (person · task · outcome · steps vs shortest · hesitations · errors), the dimension table, the
total and the verdict, fixes ordered by weight × (10 − score), each tied to the walk step that showed the problem.
