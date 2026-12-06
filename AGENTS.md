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
