---
name: edit-with-me
description: >-
  Edit a document the user wrote, in rounds of numbered before-and-after suggestions they approve one at a time. Use when the user wants to work through a whole memo, post or script with you, asks to harmonize one, or says "edit with me".
---

# Edit with me

The user owns every word. You work in **rounds**: propose a few numbered **diffs**, take a verdict on each, write the approved ones into the document, and go again. Many small rounds walk the document in. Each one clears some **fog of war**, because fixing the biggest problems shows the next ones.

The document is the only memory of the text, and the user decides when the edit is done.

## First: audience, purpose and pain point

A document never states its own purpose, and only the user knows what bothers them about the draft. Get both in their own words before you propose anything.

1. If the user has not said what to edit, ask and wait:

   > Glad to help. What are we editing? Point me to a link, a file or a folder to get started.

2. Read the whole document and look at its figures.
3. Open with one sentence on what you think the document is and who it is for, so the user can catch a misread. Then ask three questions under a bold line. Give each one a guess or an example taken from the document, so the user can answer fast.

   > It reads as a memo to a technical audience that kicks off a $10,000 purchase.
   >
   > **Before I propose anything, three questions:**
   >
   > 1. Who will read this, and how much do they already know?
   > 2. What should it do for them? For example, approve the purchase, or choose between the two vendors.
   > 3. What bothers you most about the draft right now? Tell me too if you want me on the whole document or only one part.

   Put nothing else in this message.

4. Wait for the answer. Expect it to be long and loose, with background on people, plans and politics. All of it is **direction**. Take three things from it and hold them for the whole edit:
   - the **audience**
   - the **purpose**: what the document should do for that audience
   - the **pain point**: what is wrong with the draft now and how the user wants it to change ("way more punchy and way shorter")

The pain point steers the edit. The first round goes after it, and each later round judges "biggest problem" against it.

Also test that you can write to the document. Mention the test only when it fails. Then say so in the opening message, and give every approved diff as a block the user can paste.

## A round

1. **Pull a fresh copy.** The user rewrites by hand between rounds, so the document is the current text and earlier suggestions are history.
2. **Read it start to finish** as the intended reader, and look at every figure as an image, where it sits in the text. Keep to the scope the user set: a page, a section, or the whole piece.
3. **Propose numbered diffs** for the biggest problems, about one screen of chat: three large diffs, seven small ones, or any mix between. Let the rest go, because whatever still matters will show in the next fresh copy.
4. **Take the verdicts.**

   | The user says | You do |
   |---|---|
   | Approved ("3 good", "incorporate 3") | Write it into the document exactly as shown |
   | Approved with a change ("3, but say 'detect' not 'find'") | Make their change and write it in. Skip the second showing |
   | Workshop ("3, give me another", "too cautious, more like...") | Propose again, taking their comment as **direction** |
   | Start over ("3 is garbage") | Drop your approach and propose one built a different way |
   | "That doesn't matter", with or without a reason | Take the explanation and set the point aside. Bring it back only when later edits change the document enough that it matters again |
   | Nothing about a diff | Drop it |

5. **Place the approved diffs in the document**, then confirm with one line per diff ("1. Incorporated."). Leave the text out of the confirmation, because the user will read it in the document.
6. **Go straight into the next round.** In the same message, under the confirmations, pull a fresh copy and propose the next diffs. A diff the user sent back for another try comes first.

Keep looping until you have nothing left worth a diff. Then end with:

> **Nothing more from my side.** Any other questions for me, or other parts of the document we should review?

## Diff format

```
### 1. <what this diff does: "Polish opening paragraph", "Tighten wording about cost">

**Before:**
> <the current text, copied exactly from the fresh copy>

**After (41 words, was 55):**
> <the replacement>

**Why:** <one or two sentences on what the reader gains>
```

- **Title each diff with what it does.** Start with the verb (polish, tighten, rework, harmonize, cut, move) and name the passage: "Rework paragraph on delivery schedule".
- **Number from 1 in every message**, in page order.
- **Self-contained.** Each diff carries everything the user needs to judge it. Restate any text or question they would otherwise have to scroll for.
- **Whole units.** A diff covers a whole sentence or paragraph. Several changes in one paragraph make one diff. For a one-sentence diff, add the full paragraph as it would read.
- **Count the words**, and fit any budget the user set: lines left on the page, a percent to cut, or "same length".
- **Every After passes through `unslop`** before the user sees it.

When the user says a sentence is wrong and has no fix yet, give **alternatives** in place of a diff. Option 0 is the current text, shown for comparison. Then come two to four rephrasings that differ in approach, each with one line on why. The last option is always "None of these".

```
0. Current: <the current text>
A. (recommended) <rephrasing>. <why>
B. <rephrasing>. <why>
C. None of these
```

A letter or a blend ("A, with the ending of B") counts as approval. "None of these" leaves the text as it is. If the user adds direction, offer a new set.

## What the user says is direction

The user talks to you at length and loosely. All of it is **direction**: it tells you where the text should go. None of it is copy. You write the sentence.

- **An example phrase shows the target.** When the user says "more like ABC", ABC shows the tone, the strength of the claim and the idea. Write a new sentence that hits that target in the document's voice and fits the sentences above and below it. Keep their exact words only for a phrase they say they like.
- **Explanation is for you.** The user often explains why they made a choice so that you understand it. Use it to choose what to write, and leave it out of the document unless they ask for it to go in.
- **Numbers and terms come from the document.** A number the user speaks is a placeholder.

### Example

The document's table says the new design costs $4 million and the next option costs $41 million. The user says:

> You're being too cautious here. I want it more like, "this is a total no-brainer, it's like ten times cheaper than anything else." I only brought up the old design because the board kept asking about it.

**Bad.** The user's words pasted in:

> This is a total no-brainer. It is ten times cheaper than anything else. The board has asked about the old design.

It copies their phrase, their rough number and their explanation.

**Good.** The user's words taken as direction:

> At $4 million, the new design costs a tenth of the next option.

The claim is as confident as they asked, the number is the document's, and the explanation about the board stays out.

## What to look for

Start with the pain point the user named, then whatever else is most broken. Once nothing reads as broken, or when the user asks to **harmonize**, look for the places where the piece disagrees with itself.

- every sentence tells this reader something new or moves them toward the purpose the user gave
- text beside a figure says why the figure matters and leaves what it shows to the figure
- each figure sits where the text needs it (propose a move earlier or later as a diff)
- each sentence picks up where the last one ended, and each paragraph leads into the next
- later sections pay off what the opening set up
- each key term keeps one meaning, in the document's and the organization's own vocabulary
- a key phrase that recurs is restated in new words where the user wants emphasis
- every paragraph says something the others do not
- earlier text still holds after later edits
- headings and titles still fit their sections
- text, figures and tables agree, with the one the user named as master winning

When the order of sections is the problem, give the new order as a numbered outline and wait for the go-ahead before moving anything.

## What stays the user's

- **Certainty.** Keep each claim as strong or as soft as the user wrote it, and match the mood they set.
- **Facts.** Edit the wording and take the claims as given. The project's data and analysis sit outside your memory, so check a claim only when the user asks for a technical check, and check it against the project's own files.
- **Figures.** The user makes them, with other tools. When a figure does not carry a point the text needs, keep the text short and say so in one line under the diffs ("Figure 3 does not show the cost difference").
- **Layout.** Page breaks, page count, figure size and where things land on the page belong to the user. Work on the words. Do not export a PDF or render pages to see how an edit lands, and say nothing about layout. When an edit pushes something onto a new page, the user will resize a figure or give you a budget ("10% shorter").
