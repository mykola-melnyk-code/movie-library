# Aesthetics council

The UI council checks that the parts are right. This one checks whether the whole is beautiful: whether it looks
designed by a person with taste for this product, not assembled or generated. It judges the built screen on both
iPhones, in light and dark, with realistic data.

## Dimensions

| # | Dimension | Weight | Floor | What it asks |
|---|---|---|---|---|
| CH | Character | 15 | 6 | Does it look like this app (see `docs/context/product-brief.md` and D-09), not a template or an AI default? With the name hidden, could you name three things that make it ours? |
| HA | Harmony | 12 | 7 | Do colour, type, corner radii, materials and symbols feel like one family, and like iOS? Nothing from another visual language |
| BA | Balance and visual weight | 12 | 6 | Is weight placed on purpose? The P1 element is the heaviest; no corner heavy or empty by accident |
| PR | Proportion and scale | 10 | 6 | Do sizes relate (type to spacing, card to content, symbol to text)? Nothing oversized to fill or shrunk to fit |
| RH | Rhythm and whitespace | 10 | 6 | Whitespace groups and breathes; vertical rhythm is steady; density right for the moment of use |
| RE | Restraint | 10 | 7 | Nothing decorative without a job (AR-31): no gradients, glows, blobs, emoji, badges for show, more than one accent moment per screen. System materials (bars, sheets) are platform, not decoration |
| DE | Detail and finish | 10 | 6 | Optical alignment of symbols and text; concentric corner radii in nested shapes; crisp separators; aligned numbers; considered empty states; no stray hairlines |
| IM | Imagery and illustration | 7 | 5 | Icons, illustrations, photos and charts are intentional and one style; no stock-like or placeholder imagery (score 8 when a screen rightly has none) |
| MO | Motion feel | 7 | 5 | Transitions short, eased, explain change; no bounce or pulse for show; Reduce Motion respected (score 8 for a static screen) |
| BR | Brand fit | 7 | 6 | App icon, launch, screens, App Store screenshots feel like one product; brand colour only where the design system says |

Weights sum to 100. Total = Σ(score × weight) / 100.

## Anchors

- **10:** you'd put it in a portfolio; nothing to change.
- **8:** looks designed and calm; small refinements possible.
- **6:** correct but plain or slightly off; reads as a template.
- **4:** visibly assembled: parts don't agree, or there's decoration for its own sake.
- **2:** AI-default signs throughout (list below).
- **0:** broken visual (overlaps, collapsed layout).

Every score below 9 cites evidence: the screenshot, the exact spot, or a side-by-side with the reference.

## How to judge without guessing

1. **Squint test.** Look at the downscaled copy. Is the heaviest blob the P1 element? Is there a reading order? (BA, PR)
2. **Grey test.** Look at the greyscale copy. Does the hierarchy hold without colour? (HA, RE)
3. **Name-off test.** Could this be any app? Name three things that make it ours. (CH, BR)
4. **Side by side.** Next to an approved screen of ours of the same kind and one well-crafted App Store app of the same
   genre. Where is ours weaker?
5. **Zoom.** Corners, symbol/text baselines, separators, number columns. (DE)
6. **Theme flip.** Is dark as good as light? (HA, DE)
7. **AI-default signs.** Each one costs at least 1 point in RE or CH: purple-blue gradients; glow and heavy shadows;
   everything in identical rounded cards; a symbol in front of every row; emoji in UI; centred everything; giant
   corner radii; generic hero illustration; exclamation marks in copy; bouncy springs on everything; several competing
   accent colours; glass effects on content (not bars and sheets).

## Gate

Total ≥ 8.0; no dimension below its floor; no AI-default signs left.

## Reviewers

| Tier | Reviewer | Dimensions |
|---|---|---|
| 2 | `art-director` | all 10 |
| 3 | `art-director` | CH, BR, IM, MO, RE |
| 3 | `ui-craft-reviewer` (aesthetics brief) | HA, BA, PR, RH, DE |

Report like the UI council, plus three crops named in the report: the strongest detail, the weakest detail, and the
side by side with the reference.
