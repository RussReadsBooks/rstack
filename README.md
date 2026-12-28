<h1><img src="assets/logo/rstack-logo.svg" alt="rstack agent skills" width="320"></h1>

[![check](https://github.com/RussReadsBooks/rstack/actions/workflows/check.yml/badge.svg)](https://github.com/RussReadsBooks/rstack/actions/workflows/check.yml)

Agent skills that make your agent write like a person, draw figures a reader gets in one second, ask you questions you can answer in one reply, and run an autonomous local-and-cloud compute orchestrator in the background. They work in Claude Code, Codex, GitHub Copilot, Gemini CLI, Cursor, and any agent that reads [Agent Skills](https://agentskills.io).

rstack includes [deslop-figures](skills/deslop-figures/SKILL.md) (the first Edward Tufte-inspired agent skill on GitHub with bundled IBM Plex Sans fonts, a drop-in matplotlib library, and an automated render checker) and [rstack-compute](skills/rstack-compute/README.md) (an autonomous local and cloud compute orchestrator with universal Python tools, stage-by-stage checklists, three-tier parity gates, and clone-ready starter templates).

I'm an aerospace engineer, and I use these every day on memos, papers, and design reviews. Each one captures a habit I want my agents to have by default, so I don't have to explain it every session.

![A cluttered propellant scatter plot with a legend and redundant numbers, beside the same rocket propellants redrawn as an Ashby plot with deslop-figures](assets/hero.png)

## Skills

| Skill | Say | What it does |
| --- | --- | --- |
| [deslop-figures](skills/deslop-figures/SKILL.md) | (automatic for any figure) | The first Edward Tufte-inspired agent skill on GitHub that bundles IBM Plex Sans fonts, a drop-in matplotlib library (`deslopfig`), and an automated render checker (`fs.check`) for plots, tables, and diagrams a reader understands in one second. [Gallery](gallery/README.md), [Influences](skills/deslop-figures/influences.md) |
| [slop-figures](skills/slop-figures/SKILL.md) | `/slop-figures` (manual only) | Anti-Tufte and anti-Few chart-crime skill that turns ordinary matplotlib plots, tables, and diagrams into unreadable chartjunk, with a Python module (`slopfig`) that enforces the clutter and an inverted render checker (`sf.check`). [Gallery](skills/slop-figures/examples/README.md), [Influences](skills/slop-figures/influences.md) |
| [deslop-writing](skills/deslop-writing/SKILL.md) | "deslop this" | Cuts the habits that mark text as AI-written: em dashes, filler, inflated words, and vague claims. |
| [vomit-draft](skills/vomit-draft/SKILL.md) | "vomit draft" | Writes a rough first draft of a long piece into your document from a brain dump of your figures, data, and notes, and marks every gap with TK. |
| [edit-with-me](skills/edit-with-me/SKILL.md) | "edit with me" | Edits your document with you, in rounds of numbered before-and-after changes you approve one at a time. |
| [how-to-ask-good-questions](skills/how-to-ask-good-questions/SKILL.md) | (automatic before any question) | Makes the agent decide small things itself and send every real decision in one message you answer with "1A 2B". |
| [rstack-compute](skills/rstack-compute/SKILL.md) | "rstack compute" (automatic with standing rule) | Runs an autonomous local and cloud compute orchestrator in an isolated worktree (Sprint Mode for finite jobs, Endurance Mode for swarms): hunts for dedicated libraries and submodels, attacks math, kernels, GPU graphs, and cloud fan-out behind three-tier parity gates, auto-lands verified speedups, and keeps your design thread clean. [Overview](skills/rstack-compute/README.md), [72 Success Stories](skills/rstack-compute/SUCCESS-STORIES.md), [Field Leaderboard](skills/rstack-compute/FIELD-LEADERBOARD.md), [Checklists](skills/rstack-compute/CHECKLISTS.md), [Examples](skills/rstack-compute/examples/README.md) |
| [setup-rstack](skills/setup-rstack/SKILL.md) | "set up rstack" | Asks six questions, then writes the standing rules you pick into your agent file. Run it once after you install. |

## Install

Run `setup-rstack` after any of these: ask your agent to "set up rstack".

<details open>
<summary><strong>Claude Code</strong></summary>

```
/plugin install rstack --marketplace RussReadsBooks/rstack
```

On an older Claude Code, use two steps:

```
/plugin marketplace add RussReadsBooks/rstack
/plugin install rstack@rstack
```

To update, run `/plugin marketplace update rstack`, or turn on auto-update for rstack under **/plugin → Marketplaces**.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add RussReadsBooks/rstack
codex plugin add rstack@rstack
```

To update, run `codex plugin marketplace upgrade rstack`.

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI and VS Code)</summary>

```bash
copilot plugin marketplace add RussReadsBooks/rstack
copilot plugin install rstack@rstack
```

To update, run `copilot plugin update rstack`. In VS Code, run **Chat: Install Plugin from Source** and enter `https://github.com/RussReadsBooks/rstack`.

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

```bash
gemini extensions install https://github.com/RussReadsBooks/rstack --auto-update
```

</details>

<details>
<summary><strong>Cursor</strong></summary>

Until rstack is listed on the Cursor marketplace, clone the repo into `~/.cursor/plugins/local/`:

```bash
git clone https://github.com/RussReadsBooks/rstack ~/.cursor/plugins/local/rstack
```

To update, run `git pull` in that folder.

</details>

<details>
<summary><strong>Any other agent</strong> (skills.sh)</summary>

```bash
npx skills add RussReadsBooks/rstack
```

It asks which skills and which agents. Pass `-a claude-code`, `-a codex`, or another agent to skip the question. This copies the skills into your project, so you edit them freely and update with `npx skills update`. Pick this or a plugin install for each agent, not both, or you get every skill twice.

</details>

<details>
<summary><strong>Ask your agent to do it</strong></summary>

Paste this into any agent:

```
Install the rstack agent skills from https://github.com/RussReadsBooks/rstack using the install steps in its README for the agent you are, then run the setup-rstack skill.
```

</details>

**Requirements:** `deslop-figures` and `slop-figures` need Python 3 and matplotlib. `setup-rstack` needs Python 3, or it makes the same edit by hand.

## Gallery

https://github.com/user-attachments/assets/1d670a4d-5224-4b33-8317-5c3547eb2025

More figures as an AI agent first drew them, then redrawn with `deslop-figures` so a reader understands the subject in one second and draws a sound conclusion in the next. Every figure uses the bundled IBM Plex Sans fonts, the drop-in `deslopfig` matplotlib library, and the automated `fs.check` render checker. The rules follow Edward Tufte's data-ink principles, dot plots over bar charts, and direct labeling.

![Twilight sky spectrum, before and after](gallery/pairs/01-sky-spectrum.png)

![Forward model against a real radiometer, before and after](gallery/pairs/08-model-against-measurement.png)

![Six radiometer concepts against their goals, before and after](gallery/pairs/12-verdict-grid.png)

See all sixteen in the [gallery](gallery/README.md).

## What each skill does

<details open>
<summary><strong>deslop-figures</strong>: the first Tufte-inspired matplotlib skill on GitHub with bundled fonts, a drop-in library, and a render checker</summary>

`deslop-figures` compresses over forty years of Edward Tufte-inspired graphical design and technical presentation, plus fifteen years of aerospace hardware reviews, into one skill that draws publication-quality matplotlib plots, Ashby plots, data-bar tables, and box-and-arrow diagrams on the first shot. A reader understands what the figure is about in one second and draws a sound conclusion in the next.

Unlike prompt-only Tufte skills that leave an agent to rewrite styling boilerplate and hope labels do not collide, `deslop-figures` is the first Edward Tufte-inspired agent skill on GitHub that bundles all three parts in one package:

- **Bundled fonts.** Ships `IBM Plex Sans` (`IBMPlexSans-Regular.ttf` and `IBMPlexSans-Bold.ttf`, SIL Open Font License) and registers the font inside `fs.use()`, so figures keep the same typography and line breaks on macOS, Linux, Windows, and CI without system font installs.
- **Drop-in matplotlib library (`deslopfig`).** Pairs `deslopfig/__init__.py` and `deslopfig.mplstyle` with helpers for direct end-label fanning, translucent uncertainty bands, real wavelength colors, zero-centered residual axes, Cleveland-style dot plots with row guides, Ashby plot family domains, shaded regions, merit arrows, suitability marks, two-hairline data-bar tables, box-and-arrow diagrams, twelve source basis tags, and `PROVISIONAL` or `NOTIONAL` watermarks.
- **Automated render checker (`fs.check`).** Runs on every `fs.save()` call to catch overlapping text, clipped labels, wrapped titles, wasted margins, crammed data, wrong aspect ratios, and missing provenance tags before you see the plot. The agent then opens and inspects the PNG itself.

The rules come from Edward Tufte's *The Visual Display of Quantitative Information*, *Envisioning Information*, *Visual Explanations*, *Beautiful Evidence*, *Seeing with Fresh Eyes*, *Visual and Statistical Thinking*, and *The Cognitive Style of PowerPoint*, alongside Stephen Few's *Show Me the Numbers*, Darrell Huff's *How to Lie with Statistics*, Gerald Everett Jones's *How to Lie with Charts*, William S. Cleveland's *The Elements of Graphing Data*, Claus O. Wilke's *Fundamentals of Data Visualization*, Cole Nussbaumer Knaflic's *Storytelling with Data*, Alberto Cairo's *How Charts Lie*, and Michael F. Ashby's *Materials Selection in Mechanical Design*.

See all sixteen in the [gallery](gallery/README.md), the sixteen runnable model scripts in [examples](skills/deslop-figures/examples/README.md), and the rule-by-rule reading list and FAQ in [influences.md](skills/deslop-figures/influences.md).

Needs Python 3 and matplotlib.

</details>

<details>
<summary><strong>slop-figures</strong>: anti-Tufte matplotlib chart crimes a reader cannot understand in ten minutes</summary>

From the maker of `deslop-figures`, this manual-only evil-twin skill (`disable-model-invocation: true`, invoke with `/slop-figures`) takes ordinary scientific and engineering figures in Python and matplotlib and ruins their presentation while keeping the underlying data real. Titles shout in ALL CAPS Papyrus inside yellow boxes, paired with Comic Sans subtitles and Courier New numbers. Direct labels move into opaque shadowed legends parked over the data. Clean dot plots become cross-hatched fake-3D rainbow bar charts, budget shares become tilted 3D exploded rainbow pies, linear trends become scaled 3D snowmen, Ashby plots become neon hatched blobs with yellow starbursts, and dark dashed gridlines sit on top of every curve.

The 30 numbered rules systematically invert Edward Tufte's *The Visual Display of Quantitative Information*, *Envisioning Information*, *Visual Explanations*, *Beautiful Evidence*, *Seeing with Fresh Eyes*, and *The Cognitive Style of PowerPoint*, alongside Stephen Few's *Show Me the Numbers*, Darrell Huff's *How to Lie with Statistics*, Gerald Everett Jones's *How to Lie with Charts*, William S. Cleveland's *The Elements of Graphing Data*, Claus O. Wilke's *Fundamentals of Data Visualization*, Cole Nussbaumer Knaflic's *Storytelling with Data*, Alberto Cairo's *How Charts Lie*, and Michael F. Ashby's *Materials Selection in Mechanical Design*. Unlike prompt-only bad-chart skills, it ships `slopfig`, a drop-in matplotlib module and style sheet that enforces the clutter and runs an inverted `sf.check` to catch accidental readability before you see the plot.

![Honest linear growth beside scaled snowmen](skills/slop-figures/examples/pairs/01-snowman-pair.png)

See all eleven before-and-after pairs in the [gallery](skills/slop-figures/examples/README.md) and the rule-by-rule reading list and FAQ in [influences.md](skills/slop-figures/influences.md).

Needs Python 3 and matplotlib.

</details>

<details>
<summary><strong>deslop-writing</strong>: 27 rules for text that reads like a person wrote it</summary>

Before:

> Great question! In today's fast-paced landscape, our new release serves as a testament to our commitment to quality, delivering builds that are not just faster, but 3x faster. Additionally, it's important to note that this update could potentially enhance productivity across teams.

After:

> Builds in the new release take a third as long.

Each rule has a number, a bad phrase, and its fix, so you can say "rule 9" and the agent knows what you mean. Adapted from the `unslop` skill in Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack).

</details>

<details>
<summary><strong>vomit-draft</strong>: a rough first draft from a brain dump</summary>

You point the agent at your document and brain dump: figures, data, notes, and whatever is in your head, in any order. It asks who reads the piece, what they should take away, and how much to draft. Then it works alone and writes the whole draft into your document. Where your notes don't hold a piece it needs, it leaves a marker you can search for:

> We built the second prototype in steel because `[TK: why the team chose steel]`. It weighs `[TK: weight]` kilograms.

It ends with a short note on what it wrote:

> The vomit draft is in the document. It has four sections and about 1,400 words.
>
> - **TKs left:** five, mostly missing reasons
> - **Numbers I swapped:** "about 90%" became 91%, from the results table

It marks a gap and keeps writing, so nothing in the draft is made up. It also takes the numbers in your files over the ones you said from memory. When you want the draft improved, say "edit with me".

</details>

<details>
<summary><strong>edit-with-me</strong>: edit a whole document in small, approved rounds</summary>

The agent first asks who reads the document, what it should do for them, and what bothers you about the draft. Then it works in rounds. Each round it proposes a few numbered changes like this one:

> ### 1. Tighten the opening paragraph
>
> **Before:**
> > This memo is intended to provide an overview of the options that are available to us for the purpose of reducing the cost of the bracket.
>
> **After (13 words, was 26):**
> > This memo compares three ways to cut the bracket's cost and recommends one.
>
> **Why:** The reader learns the purpose and that a recommendation is coming.

You reply "1 good, 2 give me another, 3 no". The agent writes in only what you approved, reads the document again, and proposes the next round. It stops when it has nothing left worth changing. Every change goes through `deslop-writing` first.

</details>

<details>
<summary><strong>how-to-ask-good-questions</strong>: questions you answer with "1A 2B"</summary>

The agent decides the small things itself. Everything that needs you arrives in one message, with the facts you need and a recommendation:

> **1. Which ADC (analog-to-digital converter) should the photometer use?**
> At full dark, a 16-bit ADC sees only a few counts, so precision drops to about ±0.3 mag/arcsec². A 24-bit ADC holds about ±0.02 for about $9 more per unit. This is a one-way door once boards are ordered.
>
> - A. Keep 16-bit and accept ±0.3 at full dark.
> - B. (recommended) Go to 24-bit now. Full-dark accuracy is the main goal, and a later respin costs 3+ weeks.
> - C. Keep 16-bit and add switchable gain.

You reply `1B`.

</details>

<details open>
<summary><strong>rstack-compute</strong>: autonomous local and cloud compute orchestrator with universal tools, three-tier parity gates, and cloneable examples</summary>

`rstack-compute` turns your agent into a Level 4 compute orchestrator that works in an isolated git worktree without cluttering your design thread. Distilled from roughly twenty-five real engineering runs across physics simulations, radiative transfer, ray tracing, fluid-valve sweeps, and multi-GPU RL training, it routinely delivers **10x to 300x local speedups** (and up to **50,000x** with cloud GPU fan-out) behind strict three-tier verification gates:

- **Auto-starts, auto-restarts, and resumes across weeks.** With the `rstack-compute` standing rule enabled, any design thread runs `tools/state.py check` on start, resume, or after new commits, launching or restarting the background optimizer automatically and printing only a one-line status update:
  > Compute optimizer active in background (last win: 2.3x faster solver step, 129/129 tests passing).
- **Attacks the math, not just the parallelism.** Works down a fine-tooth-comb ladder: delete dead work, replace iterative and trig loops with closed-form expressions or lookup tables, switch AoS to SoA, gate FP32/BF16 precision, compile C99/C++20/Accelerate/SIMD kernels, tune PyTorch CUDA Graphs, and scale out to Modal or AWS with detached `.spawn()` and speculative canary gating.
- **Universal Python tools and clone-ready templates.** Ships twelve zero-dependency stdlib tools (`doctor.py`, `preflight.py`, `price.py`, `profile.py`, `telemetry.py`, `modal_telemetry.py`, `land.py`, `guard.py`, `state.py`, `ab_bench.py`, `parity.py`, `audit.py`) plus `modal_driver.py` (invoked ephemerally via `uv run --with modal`), a 33-symptom [diagnosis matrix](skills/rstack-compute/DIAGNOSIS.md), seven gate-enforced [checklists](skills/rstack-compute/CHECKLISTS.md), and sanitized starter templates plus **38 battle-tested optimization patterns** in [examples](skills/rstack-compute/examples/README.md).

See the full write-up and FAQ in [skills/rstack-compute/README.md](skills/rstack-compute/README.md), all **72 measured wins** in [skills/rstack-compute/SUCCESS-STORIES.md](skills/rstack-compute/SUCCESS-STORIES.md), the community **Field Leaderboard** in [skills/rstack-compute/FIELD-LEADERBOARD.md](skills/rstack-compute/FIELD-LEADERBOARD.md), and the Seven Levels hierarchy in [docs/GLOSSARY.md](docs/GLOSSARY.md).

Needs Python 3.9+ (Windows, Linux, and macOS; `guard.py` uses macOS/Linux POSIX locks or WSL on Windows).

</details>

<details>
<summary><strong>setup-rstack</strong>: turn on the standing rules</summary>

A standing rule is a short instruction your agent reads at the start of every session. rstack has five, and each is optional. `setup-rstack` asks which ones you want and writes them into your agent file, such as `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`, between two marker lines. Everything else in the file stays as it was. Run it again to change them or take them out.

- **Deslop writing.** Run every piece of prose through `deslop-writing` before sending it.
- **How to ask questions.** Use the `how-to-ask-good-questions` format for every decision.
- **TK.** Write TK mid-sentence to leave a blank. The agent fills it when it can find the answer, leaves TK when it cannot, and keeps going.
- **Voice transcription.** Treat odd words as speech-to-text errors, state the assumed meaning once, and keep going.
- **Spelling.** Write American or British English throughout, whichever you choose.

Needs Python 3.

</details>

## Make them yours

These are starting points. Fork the repo and edit the skills, or put your own preferences in your agent file so updates don't overwrite them. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version. To hear about new skills, watch the repo and pick "Releases".

Inspired by Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack), Theo's [tstack](https://github.com/t3dotgg/tstack), and [Matt Pocock's skills](https://github.com/mattpocock/skills).

## License

[MIT](LICENSE)
