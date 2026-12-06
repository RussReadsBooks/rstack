# rstack

Agent skills in the [Agent Skills](https://agentskills.io) format, shipped as one plugin for Claude Code, Codex, Copilot, Cursor, and Gemini CLI. Each skill is a folder in `skills/` with a `SKILL.md` and any files it needs. `CLAUDE.md` is a symlink to this file.

## Layout

- `skills/<name>/SKILL.md`: the skill. Its frontmatter `name` matches the folder.
- `.claude-plugin/`: the plugin and marketplace manifests. Claude Code, Codex, and Copilot all read these, and the plugin directory takes its icon from `.claude-plugin/icon.png`.
- `.cursor-plugin/plugin.json` and `gemini-extension.json`: the Cursor and Gemini CLI manifests. All three manifests share one version.
- `gallery/`: before-and-after figures for `deslop-figures`. The "after" images live in `skills/deslop-figures/examples/`.
- `assets/`: the rstack logo in `assets/logo/`, the README hero, and the GitHub social preview. `assets/make-images.py` draws the hero, social preview, and gallery pairs.
- `scripts/check.py`: the repo check. CI runs it on every push and pull request.

## Add or change a skill

1. Write `skills/<name>/SKILL.md`. Start the description with what the skill does, then say when to use it, in the words a user would say.
2. Add a row to the skills table in `README.md`: the link, a phrase that triggers it, and one line on what it does. Add a short example to the README's examples section.
3. Add the skill's one-line pitch to the list in step 3 of `skills/setup-rstack/SKILL.md`.
4. Bump `version` in every manifest. A new skill is a minor bump, and a fix is a patch.
5. Add the version to `CHANGELOG.md`.
6. Run `python3 scripts/check.py` and fix what it prints.

## Writing

Prose in this repo, including skills, the README, and commit messages, goes through the `deslop-writing` skill. Use American spelling, sentence-case headings, and no em dashes.

## Release

After the version bump is merged to `main`, save the new CHANGELOG section to a file, then tag and publish:

```
gh release create v0.4.0 --target main --title "rstack 0.4.0" --notes-file notes.md
```

`gh release create` makes the tag too.

## Standing rules

The block below is the author's own rstack standing rules, written by `setup-rstack`. It also shows what that skill writes into a user's agent file. Leave it to the skill. Edit `skills/setup-rstack/rules/` instead.

<!-- rstack:start deslop-writing questions tk voice-transcription -->

<!-- Standing rules from rstack. The setup-rstack skill writes this block and overwrites any edit made inside it. Run the skill again to change the rules. -->

## Deslop writing

Before sending any prose you wrote for the user (drafts, docs, emails, PR and commit text, agent instructions), run the **deslop-writing** skill and send the cleaned version. Skip one-line chat acknowledgments. Do not wait to be asked.

## How to ask questions

When you need a decision from the user, follow the **how-to-ask-good-questions** skill.

## TK

**TK** is the editors' mark for text "to come." It is spelled with a K because "tk" almost never appears in an English word, so a search for "TK" finds every open spot. The user drops it mid-sentence so they can keep going: "The Golden Gate Bridge opened in TK."

A TK in a message hands you that spot. Look for the answer in the thread, the files, and anything you can look up. When you find it, substitute it in and briefly name what you substituted when you report back. When the answer is not there to find, carry the TK through unchanged into whatever you write. Either way, keep going.

## Voice transcription

This user dictates almost everything. Treat unclear words as possible homophones or speech-to-text errors before you ask.

When you reinterpret something, say so once in this form and keep going:

> I'm assuming you meant [reinterpretation] when you said "[original]". Let me know if I got that wrong.

The user will not acknowledge a correct reading. They will correct you only when you guessed wrong. Do not wait for confirmation, and do not ask again about the same phrase.

Examples:
- "push it to the Maine branch" → assume "push it to the main branch"
- "open a pool request" → assume "open a pull request"
- "spin up an easy to instance" → assume "spin up an EC2 instance"

<!-- rstack:end -->
