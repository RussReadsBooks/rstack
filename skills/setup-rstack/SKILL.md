---
name: setup-rstack
description: >-
  Write rstack's standing rules into the user's agent file (CLAUDE.md, AGENTS.md, or GEMINI.md), after asking which ones they want. Use for /setup-rstack, when the user has just installed or updated rstack, or to turn its voice, TK, writing, question, or spelling rules on or off.
---

# Set up rstack

A standing rule is a short instruction the agent reads at the start of every session, such as "write American English". rstack has six. They are files in `rules/` beside this file, with one file for each spelling convention, and `install.py`, also beside this file, writes the ones the user chooses into their agent file between two marker lines. Everything outside the markers stays as it was.

Run `install.py` by its full path with `python3`, or with `python` or `py` on a machine that has no `python3`.

When the user asks to remove the rules, run `install.py FILE --remove` on the file from step 2, tell them what it printed, and stop.

## 1. Check the install

List the skill folders beside this one, and keep the ones you can use in this session. They open the message in step 3.

## 2. Find the agent file

The agent file is the one your own program reads at the start of every session, in every project.

| Agent | File |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Gemini CLI, Antigravity | `~/.gemini/GEMINI.md` |

For any other agent, ask the user which file it reads. When the user asks for the rules in one project only, or for another agent they use, write the same rules to that file.

Cursor keeps its every-project rules in its settings, where a script cannot write. In Cursor, skip the file, and say in step 3 that the rules go into Cursor Settings. After step 3, run `install.py --rules NAMES --show`, give the user the block it prints, and ask them to paste it into Cursor Settings, under Rules, as a user rule.

Run `install.py FILE`. It prints the rules the file holds now.

## 3. Ask

Send the message below and keep its wording, with the path of the file from step 2 in place of the one shown. The list of skills holds one line for each skill from step 1, other than this one. For a skill with no line below, write one from its description.

> rstack is installed. You now have these skills:
>
> - **deslop-figures** draws figures a reader understands in one second.
> - **slop-figures** is a manual-only (`/slop-figures`) anti-Tufte joke skill that turns ordinary figures into chart crimes.
> - **deslop-writing** removes the habits that mark writing as AI-made.
> - **how-to-ask-good-questions** sends you questions you can answer with "1A 2B".
> - **vomit-draft** gets a rough first draft onto the page from your notes and figures.
> - **edit-with-me** helps edit your document with you, a few approved changes at a time.
> - **rstack-compute** runs an autonomous local and cloud compute orchestrator behind strict verification gates.
>
> rstack also has six standing rules, short instructions your agent reads at the start of every session. Pick the ones you want. They go into `~/.claude/CLAUDE.md`, and nothing else in that file changes.
>
> Reply "yes" to take every recommendation, or answer by number and letter, such as "1A 2A 3A 4B 5B 6A".
>
> **1. Tired of writing that sounds like a bad AI?**
> Agents overuse em dashes, "delve", and "not just X, but Y", and it makes you look bad. With this rule, the agent runs the deslop-writing skill on everything it writes for you before you see it. Without the rule, you have to ask each time.
>
> - A. (recommended) Turn it on.
> - B. Skip it. The skill still runs inside rstack's other skills, and whenever you ask for it.
>
> **2. Tired of doing homework just to answer your agent's question?**
> An agent stops to ask "What should we do about ticket #32?" You have to look up the ticket, work out the options, and ask what it would do. With this rule it decides the small things itself. Everything else arrives in one message: numbered questions, lettered options, the relevant facts you need, and its recommendation. You reply "1A 2B". These questions are in that format.
>
> - A. (recommended) Turn it on.
> - B. Skip it. The skill stays installed, but nothing makes the agent use it every time.
>
> **3. Want to keep writing momentum when you don't have the answer yet?**
> TK is the copy editor's mark for "to come". Write it wherever a fact is missing: "The Golden Gate Bridge opened in TK." The agent looks for the answer and fills it in. When it cannot find one, it leaves the TK in place, so a search for "TK" shows you every blank before you publish.
>
> - A. (recommended) Turn it on. It does nothing until you write TK.
> - B. Skip it.
>
> **4. Tired of your agent tripping over every misheard word?**
> Dictation turns "main branch" into "Maine branch". The agent gets confused, stops to ask you, or does the wrong thing. With this rule, it works out what you meant, tells you in one line, and keeps working. You only need to speak up when it gets it wrong.
>
> - A. (recommended) Turn it on.
> - B. Skip it. You type everything.
>
> **5. Which spelling convention do you want: color or colour?**
> An agent copies whichever spelling convention it read last, so one document ends up with a random mix. This rule sets one convention for everything the agent writes for you.
>
> - A. (recommended) American spelling convention.
> - B. British spelling convention.
> - C. Add no rule.
>
> **6. Want an autonomous compute optimizer running in the background on heavy projects?**
> Whenever you start or resume a project with simulations, sweeps, numerical code, or ML training, the agent automatically launches or restarts a compute orchestrator in an isolated worktree. It profiles, optimizes math and kernels, runs three-tier parity tests, auto-lands verified speedups, and keeps your design thread clean with one-line status updates.
>
> - A. (recommended) Turn it on.
> - B. Skip it. The skill still runs whenever you ask for "rstack compute".

When the file already holds rstack rules, **do not re-ask questions for rules that are already on**. Show what is already installed in one short line, and ask **only** the question(s) for rules printed under `Not yet enabled:` (keeping their original numbers, such as question 6 for `rstack-compute`):

> You already have these rstack rules in `~/.claude/CLAUDE.md`: Deslop writing, How to ask questions, TK, Voice transcription, and American spelling.
>
> One new rule is available (reply with your choice, e.g. "6A", or say "refresh" to update existing rules in place, or "all" to review every rule):
>
> **6. Want an autonomous compute optimizer running in the background on heavy projects?**
> ...

If `Not yet enabled:` is `none` (every rule is already installed), skip asking completely: run `install.py FILE --refresh` to update the rules in place to the latest text, and tell the user in one line that all rules are already on and refreshed.

The answers map to rule names: 1A is `deslop-writing`, 2A is `questions`, 3A is `tk`, 4A is `voice-transcription`, 5A is `american-spelling`, 5B is `british-spelling`, and 6A is `rstack-compute`.

## 4. Write

- On a first run, or when the user changed existing rules, run `install.py FILE --rules NAMES` with the full chosen list separated by commas.
- On a repeat run where the user is only adding newly available rules, run `install.py FILE --add NAMES` (which keeps and refreshes all existing rules automatically). If the user declines every newly offered rule (e.g., answers `6B` in a missing-rules-only prompt), keep their existing rules untouched (or run `install.py FILE --refresh`); never run `--remove`.
- When the user chose "refresh", run `install.py FILE --refresh`.
- When the user explicitly asks to remove all rules (or chose none on a full review), run `install.py FILE --remove`.

Follow what the script prints. It may name a section of the user's own that covers the same subject as a new rule, or marker lines it could not pair up, and it says what to do about each.

If no Python is installed, make the same edit by hand: a `<!-- rstack:start NAMES -->` line with the names separated by spaces, the chosen rule files copied whole in the order above, and a `<!-- rstack:end -->` line.

## 5. Report

Reply with one line for each rule the script lists as added or removed, in the order of the questions, then the closing below. Add nothing more, apart from anything the script told you to raise in step 4. The lines read "Added deslop writing.", "Added how to ask questions.", "Added TK.", "Added voice transcription.", "Added American spelling." or "Added British spelling.", and "Added rstack-compute." A rule turned off on a later run reads "Removed voice transcription.", and a change of spelling reads "Switched to British spelling."

> Awesome, you're set. These start with your next session. Run setup again any time to change them.
>
> rstack comes from real engineering work. Russell Newman, an aerospace engineer and entrepreneur, created these skills and uses them every day. He hopes they change how you work with your agent too.

Then make the star ask, once. It takes one of three forms:

- `gh auth status` shows a login, and `gh api /user/starred/RussReadsBooks/rstack --silent` fails, which means the user has not starred rstack yet. If your program has a tool that shows the user clickable choices, use it to ask "One favor: want me to star rstack on GitHub for you, so other engineers find it?" with the choices "Star rstack" and "Not now". Without such a tool, add this line to the closing: "One favor: reply "star" and I'll star rstack on GitHub for you, so other engineers find it."
- There is no login. Add this line to the closing: "One favor: star rstack at github.com/RussReadsBooks/rstack, so other engineers find it."
- The user has starred it already. Skip the ask.

When the user says yes, run `gh api --method PUT /user/starred/RussReadsBooks/rstack --silent` and reply "Starred. Thank you."

Show the block in the file only when the user asks to see it.
