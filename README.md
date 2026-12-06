# rstack

Russell Newman's small, growing set of agent skills and standing rules for Claude Code and Cursor. Each one captures a habit I'd like my agents to have by default, so I don't have to explain it every session.

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack), [Theo's tstack](https://github.com/t3dotgg/tstack), and [Matt Pocock's skills](https://github.com/mattpocock/skills).

## Skills

| Skill                                                                  | What it does                                                                                                                                                                                                                                        |
| ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [how-to-ask-good-questions](skills/how-to-ask-good-questions/SKILL.md) | Decide the small stuff yourself. When a real decision needs the user, package every open question into one message with numbered questions, lettered options, the data needed to choose, and an inline recommendation. The user replies `1A 2B 3A`. |
| [deslop-figures](skills/deslop-figures/SKILL.md) (1.0) | Figures a reader understands in one second. A subject title, labels on the data, gray plus one accent, each number set against something the project already has, and a footer that says where the numbers came from. Ships a matplotlib module, `deslopfig`, that draws the house style and checks the render, fourteen model figures, and a [gallery](gallery/README.md) of before-and-after pairs. |
| [edit-with-me](skills/edit-with-me/SKILL.md) (draft) | Edit a document you wrote, in small rounds. The agent first asks who reads it, what it should do for them, and what bothers you about the draft. Each round it proposes a few numbered before-and-after edits with a reason, and writes in only the ones you approve. Pairs with `/unslop`. |

## Standing rules

[`AGENTS.md`](AGENTS.md) holds the always-on rules (`CLAUDE.md` is a symlink to it):

- **Voice transcription.** Treat odd words as speech-to-text errors, state the assumed meaning once, and keep going.
- **Unslop.** Run every piece of prose through pstack's `/unslop` before sending it.
- **How to ask questions.** Points at the skill above.

## Install

**Claude Code**

```
/plugin marketplace add RussReadsBooks/rstack
/plugin install rstack@rstack
```

**Cursor:** the repo includes a `.cursor-plugin/plugin.json`. Until rstack is listed on the Cursor marketplace, [install it as a local plugin](https://cursor.com/docs/plugins), or copy the `skills/` folders into `~/.cursor/skills/`.

**Anything else:** each skill is a plain `SKILL.md` in the [Agent Skills](https://agentskills.io) format, so you can copy it wherever your agent reads skills.


## License

[MIT](LICENSE)
