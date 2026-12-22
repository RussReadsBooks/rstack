# Field report

The last step of the retrospective in [rstack-compute](SKILL.md). The skill gets faster when what one run learned reaches every later run. A **field report** sends a lesson that would change the skill for everyone to the skill's home, the rstack repository on GitHub, as an issue.

## 1. Decide whether there is one

Write a field report when the run taught something the skill does not say, such as:

- a provider with no recipe yet, and the launch recipe that worked;
- a trap a recipe does not warn about, such as a limit, a default or an error message;
- a measured number that would change a default in the skill, such as a launch rate or a startup time;
- a step of the skill that was wrong, unclear, or cost time when followed as written.

A lesson about this project alone belongs in the job's runbook, not here.

Also write one when the run was a large win: a job that finished many times sooner than the user's old way, or at a fraction of the total cost. The rstack page keeps a leaderboard of the largest wins, and each one there shows the next user what the skill can do. A win counts only with two measured numbers: the wall-clock time the old way took, measured or from the user's own records, and the wall-clock time this run took. Say how the old way ran, such as "one core of a laptop, hand-written loops". An estimate of the old way is not a win.

Send at most one report per run, holding every lesson and the win.

## 2. Write it without anything private

The report goes to a public repository, posted under the user's own GitHub account, so readers will see who sent it. Write it so that nobody could tell which project it came from. Leave out:

- project names, file paths, data, results and the user's own code;
- account IDs, bucket names, subnet and resource IDs, hostnames, IP addresses and emails;
- credentials of any kind, and anything from an environment variable.

Leave out this machine's exact specifications, and never paste an error message or a log as it came. Retell what happened in your own words.

Before you show the draft, search it and remove every match of these, because they appear inside errors without anyone noticing:

- home folder paths (macOS, Linux, or Windows user home directories);
- twelve-digit numbers, which are AWS account IDs, and anything starting `arn:`;
- `s3://`, `gs://` and storage paths, and `modal.com/apps/` links, which name the workspace;
- IP addresses and email addresses.

Use placeholders such as `<bucket>` and `<region>` in any recipe. Describe a win by its kind of work, such as "a Monte Carlo radiative transfer table, 4,400 runs", and not by its project. Credit the user by name or handle only when they ask for it. Numbers that describe the provider stay, such as a launch rate, a startup time or a throughput, and so do instance types and GPU types. Use these headings, which match the template in the rstack repository:

```
**Skill version:** the Draft number at the top of SKILL.md
**Where it ran:** provider, instance types and GPU types, and whether a laptop or a workstation took part
**Measured:** launch rate, startup time, throughput per worker, burst-test result, what the account limit counts
**What cost wall-clock time:** the parallel overhead the retrospective found, with seconds
**Win, for the leaderboard (optional):** the kind of work, how the old way ran and its wall-clock time, this run's wall-clock time, the speedup, the spend, and a name or handle only if the user asked for credit
**Proposed change:** the file and step of the skill, and the new wording or code
**Recipe:** for a provider with no recipe yet, the launch recipe that worked, with placeholders for every name and ID
```

## 3. Show it, and ask once

Sending it publishes it, so this is the one step of the skill that asks first. Show the user the full text, and ask in one line:

```
Send this to rstack as a field report? It is public and posted under your GitHub name, and it holds nothing about your project.
```

When the report holds a win, add one more line: "It includes your win for the rstack leaderboard. Say if you want your name or handle on it." 

Send only on a yes. On anything else, keep the text in the accounts' runbook under "For the rstack-compute skill", and carry on.

## 4. Send it

First read the latest version of the skill on GitHub, because the lesson may already be in it. Then look for an open report on the same lesson, and add to it rather than opening another:

```
gh issue list -R RussReadsBooks/rstack --state open --search "in:title rstack-compute field report <provider> <keyword>"
gh issue comment <number> -R RussReadsBooks/rstack --body-file report.md
```

Otherwise open one:

```
gh issue create -R RussReadsBooks/rstack --title "rstack-compute field report: <provider>: <lesson>" --body-file report.md
```

Without the `gh` command, or without a GitHub sign-in, give the user this link with the title and the report filled in, so they can send it with one click:

```
https://github.com/RussReadsBooks/rstack/issues/new?title=<title>&body=<report>
```

Encode the title and the report for a URL. Keep the report under about 6,000 characters, because a longer link can fail.

Done when the report is sent, or kept in the accounts' runbook because the user said no.
