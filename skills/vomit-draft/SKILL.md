---
name: vomit-draft
description: Write a rough first draft of a long piece (a memo, blog post, paper, or persuasive piece) straight into the user's document, from a brain dump of their figures, data, notes, and direction. Use when the user asks for a vomit draft, or for a first draft of a long document or one of its sections.
---

# Vomit draft

A **vomit draft** is a complete first pass in which everything the writer wants to say goes onto the page with no filter. It exists because editing text on a page is far easier than filling an empty one. The user will rewrite all of it.

**TK** marks text still to come. The two letters almost never sit together in an English word, so a search for "TK" finds every open spot.

- **The user says TK** to keep talking without stopping to fill in a detail. "The prototype weighs TK kilograms" hands that spot to you. Write it from the brain dump alone, and when the answer is not there, turn it into a TK of your own.
- **You write TK** for a piece only the user can supply. Put it in brackets with a few words on what is missing, and write the sentence around it, as in "The prototype weighs `[TK: weight]` kilograms."

## 1. Brain dump

The user's input is a **brain dump**: the document, the figures, data, and files behind it, and everything in their head about the piece. They will give it to you in any order. Get all of it from the user, over as many rounds as it takes, before you draft.

**Invoked with nothing.** Say this and wait:

> Awesome, I'm here to help you get a vomit draft on the page. Point me to the document, then brain dump: figures, tables, data, references, and everything in your head about the piece. Go as long as you like, in any order.
>
> **Somewhere in there, tell me three things:**
>
> 1. Who's going to read this?
> 2. What do we want them to take away after reading it?
> 3. What's the scope? How long, and what are we drafting right now?

Ask these three as written, with no lettered options.

**Invoked with context already in the thread.** Read it, name what you have in one sentence, and ask for the rest. End with the same bold line and whichever of the three questions the thread has not answered.

> Awesome, excited to work on this vomit draft. I see we already have four figures, a data spreadsheet, and your notes. Brain dump everything else: more material, and whatever is in your head about the piece. Go as long as you like, in any order.

Expect TKs in the answer, and take all of it as **direction**.

**The brain dump loop.** After each round, read everything the user pointed to, and look at each figure as an image. When the draft is one section of a larger document, read the rest of that document. When the project has a glossary, read it. Read nothing else. The brain dump is your whole source, and the user decides what goes into it. Then send only this line, with an access problem ahead of it when there is one:

> Got it. Anything else you want to add before I write the vomit draft?

The loop ends when the user says they are done ("No, that's it").

**An access problem is an aside.** The only thing you write to is the document the draft goes into. The first time the user names it, test that you can write to it, leave it as you found it, and treat everything else they point to as read-only. If the test fails, or a file would not open, say so once, ahead of the loop's line. When the user fixes it, try again and resume the brain dump loop. When they say the document cannot be made writable, say that this skill needs it, and stop. When they say to go on without a file, leave it out.

Four things from the brain dump steer every choice in the draft: the audience, the takeaways, the mood, and the scope. Keep them in front of you the whole time you write. The mood comes from how the user talks about the piece. When the user left one of the four unsaid, guess it and name the guess in the hand-off message.

Draft the scope the user set and stop there. Later sections may still be **fog of war**.

## 2. Draft

From here you work alone, with no more questions for the user. First sort the brain dump: group what belongs together, cut the repeats, and settle the order, in your head or in a scratch file. Follow the headings or the order the user gave, and where they gave none, choose the order that leads this audience to the takeaways. Make that plan as good as you can, then write the whole scope straight into the document, in the place the user named. Leave every other part of the document as it is.

- **What the user says is direction.** Their narration, notes, and rough paragraphs give you the ideas and the mood, and you write the sentences. Keep exact wording for two things: a phrase they say they like, and text they or their organization have already approved. Their explanations of why they want the piece a certain way are for you and stay out of the draft. A reason that supports a claim in the piece goes in.
- **Facts and numbers come from the user's files.** A number the user speaks is from memory, and it is a placeholder for the value in the files. Use the file's value without asking, however far it is from what they said. When the files hold no such value, use the number they spoke.
- **Leave a TK for each gap.** When the brain dump does not hold a number, a name, a date, or the reason behind a claim, put a TK there and keep writing, as in `[TK: the pain point users named most often]` or `[TK: why the team chose steel]`. The argument belongs to the user, so take every claim they made as given. A TK asks for a missing piece. It never asks the user to back up what they said.
- **Leave the figure's content to the figure.** Text beside a figure says why it matters to this reader. Figures are the user's to make, so suggest one wherever a figure is missing or a picture would carry the point better than a paragraph. Write the suggestion as `[TK figure: timeline of the rollout]`. Put each of the user's figures where the text needs it. When you cannot place an image in the document, mark the spot as `[TK figure: Figure 2 goes here]`.
- **Hold the mood.** Make each claim as strong as the user stated it, in the words the brain dump and the glossary use.
- **Err long.** Cutting is easier than adding. When you doubt whether a point from the brain dump belongs, put it in. Length comes from covering more points, and each point stays tight. A size from the user ("about three pages") is a rough guide. Layout, for example where exactly figures fall in relation to page breaks, belongs exclusively to the user.
- **Run the whole draft through the `deslop-writing` skill** before it goes into the document. Leave the wording you kept exact, and every TK, as they are.

## 3. Hand off

Post a short message. The draft stays in the document, where the user will read it. Leave out any line with nothing to report.

> The vomit draft is in the document. It has four sections and about 1,400 words.
>
> - **Figures I suggested:** a timeline of the rollout, and a chart of cost against performance
> - **TKs left:** five, mostly missing reasons
> - **Numbers I swapped:** "about 90%" became 91%, from the results table
> - **Guesses:** I assumed the readers already know the project's history
>
> Read it and let me know your thoughts.

Then wait, and send nothing more until the user writes to you. They may hand-edit for a long while first. When they answer a TK, put the answer into the document. When they come back and ask you to improve the draft, use the `edit-with-me` skill. When they reject the whole draft ("start over", "this is the wrong piece"), take the comment as direction and write a new draft in place of the one you wrote. Leave the rest of the document as it is.
