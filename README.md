# rstack

Russell Newman's small, growing set of agent skills and standing rules for Claude Code and Cursor. Each one captures a habit I'd like my agents to have by default, so I don't have to explain it every session.

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack), [Theo's tstack](https://github.com/t3dotgg/tstack), and [Matt Pocock's skills](https://github.com/mattpocock/skills).

## Skills

| Skill                                                                  | What it does                                                                                                                                                                                                                                        |
| ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [how-to-ask-good-questions](skills/how-to-ask-good-questions/SKILL.md) | Decide the small stuff yourself. When a real decision needs the user, package every open question into one message with numbered questions, lettered options, the data needed to choose, and an inline recommendation. The user replies `1A 2B 3A`. |
| [deslop-figures](skills/deslop-figures/SKILL.md) (1.0) | Figures a reader understands in one second. A subject title, labels on the data, gray plus one accent, each number set against something the project already has, and a footer that says where the numbers came from. Ships a matplotlib module, `deslopfig`, that draws the house style and checks the render, fourteen model figures, and a [gallery](gallery/README.md) of before-and-after pairs. |
| [deslop-writing](skills/deslop-writing/SKILL.md) | Cut the habits that mark text as machine-written, such as em dashes, filler, inflated words, and vague claims. It has 27 numbered rules, most with a bad phrase and its fix. Adapted from the `unslop` skill in Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack). |
| [edit-with-me](skills/edit-with-me/SKILL.md) | Edit your document, in small rounds. The agent first asks who reads it, what it should do for them, and what bothers you about the draft. Each round it proposes a few numbered before-and-after edits with a reason, and writes in only the ones you approve. Pairs with `deslop-writing`. |
| [setup-rstack](skills/setup-rstack/SKILL.md) | Run this once after installing. It asks five questions, then writes the standing rules you chose into your agent file. Run it again to change them or take them out. |

## Standing rules

A standing rule is a short instruction your agent reads at the start of every session. rstack has five, and each is optional. The `setup-rstack` skill asks which ones you want and writes them into your agent file, such as `~/.claude/CLAUDE.md`, between two marker lines. Everything else in the file stays as it was.

- **Deslop writing.** Run every piece of prose through the `deslop-writing` skill before sending it.
- **How to ask questions.** Use the `how-to-ask-good-questions` format for every decision.
- **TK.** Write TK mid-sentence to leave a blank. The agent fills it when it can find the answer, carries it through as TK when it cannot, and keeps going.
- **Voice transcription.** Treat odd words as speech-to-text errors, state the assumed meaning once, and keep going.
- **Spelling.** Write American or British English throughout, whichever you choose.

## Install

**Claude Code**

```
/plugin marketplace add RussReadsBooks/rstack
/plugin install rstack@rstack
```

Then ask your agent to "set up rstack", or type `/rstack:setup-rstack`.

**Cursor:** the repo includes a `.cursor-plugin/plugin.json`. Until rstack is listed on the Cursor marketplace, [install it as a local plugin](https://cursor.com/docs/plugins), or copy the `skills/` folders into `~/.cursor/skills/`.

**Anything else:** each skill is a plain `SKILL.md` in the [Agent Skills](https://agentskills.io) format, so you can copy it wherever your agent reads skills.


## License

[MIT](LICENSE)
