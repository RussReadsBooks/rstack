# Show, not tell

Visual-first engineering communication for `rstack-design`. Humans do not have a million-token context window. When a reader has to parse prose and re-derive geometry or numbers to understand a recommendation, the review failed.

## 1. Open with an establishing shot

Never refer to opaque labels (`Card 15`, `Option A/D/E/F`, `Seal #2`) until the reader has a visual map showing what each option is and where the feature sits in the assembly.

- **Concept comparisons.** Put all active options on one comparative overview picture (notional 1:1 physical cross-section or layout) so clutter, size, and difficulty are obvious in one second.
- **Component decisions.** Before asking about a seal, bolt, O-ring, or sub-part, show an establishing shot of the whole assembly with that exact part highlighted.

## 2. Put the decisive graphic and bottom line at the top

Structure every review and decision message like a brief to a busy chief engineer:

1. **Bottom line and primary link first.** State the takeaway in one or two sentences and put the "open this" link or primary figure at the very top.
2. **Decisive figures next, in priority order.** Best single graphic first, second-best graphic next.
3. **Commentary and reference files at the bottom.** Put detailed pros, cons, derivations, and secondary file links below the fold so the reader can decide or buy from the top ten lines.

Never bury key tables or plots inside repo files without showing them directly in the reply.

## 3. Justify added complexity visually, side by side

Whenever a design adds a part, feature, or constraint (a spring, snubber, extra mirror, filter, or circuit stage), prove why it is needed with a side-by-side before-and-after picture.

- Show the system without the part beside the system with the part on identical scales.
- Never justify added parts by prose assertion alone. If a picture makes the case obvious, skip the paragraph.

## 4. Match the visual artifact to the job

Pick the artifact that lets a human inspect the real engineering truth with the least friction:

- **Trade-study downselects.** Use one-page landscape scorecards combining a notional physical cross-section, a standard schematic or P&ID, key raw metrics, and a small behavior inset.
- **Multi-metric tables.** Turn dense Markdown tables into visual data-bar tables (`deslop-figures`). Orient rows and columns along the natural scan axis (candidates as rows, products or metrics as columns), sort rows by the primary metric, draw vertical zero lines, and aggregate repetitive metrics (such as nine nearly identical wavelength rows) into physically meaningful summary quantities.
- **Trade-space plots.** Orient axes so the good direction is unmistakable, and label the good corner directly. Never invent fake yardsticks or clutter plots with redundant watermarks when status is already clear.
- **Internal routing and assemblies.** Use translucent 3D "ant-hill" views with color-coded internal paths (for example, distinct colors for supply, pilot, and chamber volumes) and true-scale animations. Never exaggerate mechanical displacement in an animation; exaggerated throw hides or fakes physical collisions.
- **Spatial layout and UI tuning.** Build lightweight interactive HTML or WebGL applets viewable inside T3 Code and on mobile instead of handing the user raw STEP files.
- **Bench work and parts orders.** Package physical build or measurement steps as printable PDFs. Always include direct clickable supplier links and exact landed prices in shopping lists.

## 5. Decouple visual iteration from heavy engineering checks

Do not re-run full netlist checks, FEA, or simulation pipelines just to nudge silkscreen placement, adjust labels, or generate concept pictures. Separate fast visual canvases from heavy engineering verification so the user gets options in minutes.

## 6. Write clean-sheet evergreen docs

Do not clutter current reviews or READMEs with "old vs. new" comparisons. Show the latest design cleanly on a fresh sheet and let Git hold the history.

## 7. Verify visual health before sending

Open and inspect every rendered figure or HTML view before handing it to the user:

- Confirm every image loads, every link resolves, and text has clean contrast in both light and dark themes.
- Check physical validity: mirrors must reflect rays at valid angles, parts must not float or clip, and layouts must not add fake components just to satisfy an arbitrary orientation.
- Never let AI image generators hallucinate real UIs or hardware details; composite the real UI or CAD geometry onto the render.
