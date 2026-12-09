---
name: setup-rstack
description: >-
  Write rstack's standing rules into the user's agent file (CLAUDE.md, AGENTS.md, or GEMINI.md), after asking which ones they want. Use for /setup-rstack, when the user has just installed or updated rstack, or to turn its voice, TK, writing, question, or spelling rules on or off.
---

# Set up rstack

A standing rule is a short instruction the agent reads at the start of every session, such as "write American English". rstack has six. Each is a file in `rules/` beside this file, and `install.py`, also beside this file, writes the ones the user chooses into their agent file between two marker lines. Everything outside the markers stays as it was.

Run `install.py` by its full path with `python3`, or with `python` or `py` on a machine that has no `python3`.

When the user asks to remove the rules, run `install.py FILE --remove` on the file from step 2, tell them what it printed, and stop.

## 1. Check the install

List the skill folders beside this one. Each should be among the skills you can use in this session. Name any that is missing, tell the user to update the plugin and restart their agent, and carry on.

## 2. Find the agent file

The agent file is the one your own program reads at the start of every session, in every project.

| Agent | File |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Gemini CLI, Antigravity | `~/.gemini/GEMINI.md` |

For any other agent, ask the user which file it reads.

Cursor keeps its every-project rules in its settings, where a script cannot write. In Cursor, skip the file. After step 3, run `install.py --rules NAMES --show`, give the user the block it prints, and ask them to paste it into Cursor Settings, under Rules, as a user rule.

Run `install.py FILE`. It prints the rules the file holds now.

## 3. Ask

Send the six questions below in one message and keep their wording. Above them, name the file the rules will go into, say that nothing else in it changes, and say that replying "yes" takes every recommendation. When the file already holds rstack rules, say in each question which option is in force now.

> **1. Tired of fixing what speech-to-text got wrong?**
> Dictation turns "main branch" into "Maine branch". An agent that takes the words as typed stops to ask, or does the wrong thing. With this rule it works out what you meant, tells you in one line, and keeps working. You speak up only when it guessed wrong.
>
> - A. (recommended) Turn it on.
> - B. Skip it. You type everything.
>
> **2. Want to keep going when you don't have the answer yet?**
> Write TK where a fact is missing: "Customers leave in the first month because TK." The agent looks for the answer and fills it in. When it cannot find one, it leaves the TK in place, so a search for "TK" shows you every hole before you publish.
>
> - A. (recommended) Turn it on. It does nothing until you write TK.
> - B. Skip it.
>
> **3. Tired of writing that sounds like a chatbot?**
> Agents reach for em dashes, "delve", and lists of three, and a reader spots it in one sentence. With this rule the agent runs the deslop-writing skill on everything it writes for you, from a commit message to a long reply, before you see it. Without the rule, you have to ask each time.
>
> - A. (recommended) Turn it on.
> - B. Skip it, and call the skill yourself.
>
> **4. Tired of questions you can't answer without asking three more?**
> Agents ask "Should I apply this everywhere?" with no facts and no options, one question at a time. With this rule the agent decides the small things itself and sends the rest in one message, with numbered questions, lettered options, the facts you need, and its pick. You reply "1A 2B". These six questions are in that format.
>
> - A. (recommended) Turn it on.
> - B. Skip it.
>
> **5. Color or colour?**
> An agent copies the spelling of whatever it read last, so one document ends up with both. Pick one and the agent holds it everywhere.
>
> - A. (recommended) American.
> - B. British.
> - C. No rule.
>
> **6. Tired of waiting while most of your machine sits idle?**
> Agents run heavy jobs one at a time and ask before they spend a cent. With this rule the agent uses every core and the GPU, and the rstack-compute skill keeps several agent sessions from exhausting the machine's memory. Name the cloud accounts you already pay for, such as Modal or AWS, and it also rents compute there without asking whenever that saves more of your time than it costs, counting your hour at $300. It reports the spend afterwards.
>
> - A. (recommended) Turn it on for this machine only. It spends nothing.
> - B. Turn it on and name your cloud accounts, at $300 an hour or a figure you choose.
> - C. Skip it.

The answers map to rule names: 1A is `voice-transcription`, 2A is `tk`, 3A is `deslop-writing`, 4A is `questions`, 5A is `american-spelling`, 5B is `british-spelling`, and 6A and 6B are `rstack-compute`.

Before you ask question 6, check which cloud accounts this machine can reach, with the checks in step 1 of `rstack-compute/REMOTE.md`, and name the ones you found in option B.

## 4. Write

Run `install.py FILE --rules NAMES`, with the chosen names separated by commas. For 6A, add `--cloud none`. For 6B, add `--cloud` with the accounts as a phrase, such as `--cloud "Modal and AWS"`, and `--hourly` with the user's figure in whole dollars when they name one. A later run without these keeps what the file holds. When the user chose no rules, run `install.py FILE --remove`.

Follow what the script prints. It may name a section of the user's own that covers the same subject as a new rule, or marker lines it could not pair up, and it says what to do about each.

If no Python is installed, make the same edit by hand: a `<!-- rstack:start NAMES -->` line with the names separated by spaces, the chosen rule files copied whole in the order above, and a `<!-- rstack:end -->` line. In the rstack-compute rule, put the user's accounts where it says `{accounts}`, or leave that paragraph out when they named none.

## 5. Report

Show the user the block that is now in their file. Tell them it takes effect in their next session, and that running this skill again changes the rules or removes them. Tell them you can also write the same rules for one project only, or for another agent they use, if they ask.
