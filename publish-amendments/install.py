#!/usr/bin/env python3
"""Put rstack's standing rules into an agent file, between two marker lines.

    install.py FILE                                say which rules FILE holds
    install.py --rules tk,questions --show         print the block, write nothing
    install.py FILE --rules tk,questions           write the block
    install.py FILE --remove                       take the block out
    install.py FILE --rules go-go-go --cloud "Modal and AWS" --hourly 150
                                                   name the accounts go-go-go may rent from, and
                                                   what an hour of the user's time is worth

Everything outside the markers stays as it was. Writing again replaces the
block in place, so the script is safe to run any number of times.
"""
import argparse
import re
import sys
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent / "rules"
ORDER = ["voice-transcription", "tk", "deslop-writing", "questions",
         "american-spelling", "british-spelling", "go-go-go"]
HOURLY = re.compile(r"worth \$(\d+)")                           # the dollar figure in rules/go-go-go.md
CLOUD = re.compile(r"rents compute on (.+?)\. Renting there")    # the accounts it names
NOTE = ("<!-- Standing rules from rstack. The setup-rstack skill writes this block and "
        "overwrites any edit made inside it. Run the skill again to change the rules. -->")
END = "<!-- rstack:end -->"
START_LINE = re.compile(r"^<!-- rstack:start((?: [a-z-]+)*) -->[ \t]*$", re.M)
END_LINE = re.compile(r"^<!-- rstack:end -->[ \t]*$", re.M)
CURSOR_HEAD = "---\ndescription: Standing rules from rstack\nalwaysApply: true\n---\n"


def fail(message):
    sys.exit("install.py: " + message)


def parse_rules(text):
    names = [n.strip() for n in text.split(",") if n.strip()]
    unknown = [n for n in names if n not in ORDER]
    if unknown:
        fail(f"no rule named {', '.join(unknown)}. The rules are: {', '.join(ORDER)}.")
    if "american-spelling" in names and "british-spelling" in names:
        fail("choose american-spelling or british-spelling, not both.")
    return [n for n in ORDER if n in names]


def go_go_go(rule, hourly, cloud):
    """Name the user's accounts and their hourly figure, or drop the paragraph on renting."""
    paragraphs = rule.split("\n\n")
    if cloud:
        paragraphs = [q.replace("{accounts}", cloud) for q in paragraphs]
    else:
        paragraphs = [q for q in paragraphs if "{accounts}" not in q]
    rule = "\n\n".join(paragraphs)
    return HOURLY.sub(f"worth ${hourly}", rule) if hourly else rule


def build(names, hourly=None, cloud=None):
    parts = [f"<!-- rstack:start {' '.join(names)} -->", NOTE]
    for n in names:
        rule = (RULES_DIR / f"{n}.md").read_text(encoding="utf-8").strip()
        if n == "go-go-go":
            rule = go_go_go(rule, hourly, cloud)
        parts.append(rule)
    parts.append(END)
    return "\n\n".join(parts)


def find_block(text, path):
    """Return (start, end, names) of the one rstack block, or None when there is none."""
    starts = list(START_LINE.finditer(text))
    ends = list(END_LINE.finditer(text))
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or starts[0].start() > ends[0].start():
        fail(f"{path} has rstack marker lines that do not pair up (start lines: {len(starts)}, end lines: "
             f"{len(ends)}). There must be one of each, start first. Nothing was written. Show the user the marker lines and ask "
             "which to keep.")
    return starts[0].start(), ends[0].end(), starts[0].group(1).split()


def join(before, block, after):
    pieces = [p for p in (before.rstrip("\n"), block, after.strip("\n")) if p]
    return "\n\n".join(pieces) + "\n" if pieces else ""


def headings_outside(outside, names):
    found = []
    for n in names:
        heading = (RULES_DIR / f"{n}.md").read_text(encoding="utf-8").splitlines()[0]
        title = heading.lstrip("# ").strip()
        if re.search(rf"^#+\s*{re.escape(title)}\b", outside, re.M | re.I):
            found.append(title)
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?")
    p.add_argument("--rules", help="comma-separated rule names")
    p.add_argument("--show", action="store_true", help="print the block and write nothing")
    p.add_argument("--remove", action="store_true", help="take the rstack block out of the file")
    p.add_argument("--cloud", help='accounts go-go-go may rent from, as a phrase such as "Modal and AWS"; '
                   '"none" for this machine only (default: what the file holds now)')
    p.add_argument("--hourly", type=int, help="dollars an hour of the user's time is worth, for go-go-go "
                   "(default: the figure the file holds now, or the one in rules/go-go-go.md)")
    a = p.parse_args()

    names = [] if a.remove or a.rules is None else parse_rules(a.rules)
    if a.hourly is not None and a.hourly <= 0:
        fail("--hourly takes a whole number of dollars above zero.")

    if a.show:
        cloud = None if (a.cloud or "none").strip().lower() == "none" else a.cloud.strip()
        print(build(names, a.hourly, cloud) if names else "(no rules chosen)")
        return
    if not a.file:
        fail("name the agent file to read or write.")

    path = Path(a.file).expanduser()
    crlf = False
    text = ""
    if path.exists():
        try:
            raw = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            fail(f"{path} is not UTF-8 text, so nothing was written.")
        crlf = "\r\n" in raw
        text = raw.replace("\r\n", "\n")
    found = find_block(text, path)
    old = text[found[0]:found[1]] if found and "go-go-go" in found[2] else ""
    held, held_cloud = HOURLY.search(old), CLOUD.search(old)
    cloud = a.cloud.strip() if a.cloud else (held_cloud and held_cloud.group(1))
    if cloud and cloud.lower() == "none":
        cloud = None
    block = build(names, a.hourly or (held and held.group(1)), cloud) if names else ""

    if a.rules is None and not a.remove:
        if found:
            print(f"{path} holds these rstack rules: {', '.join(found[2]) or 'none named'}")
            if held_cloud:
                print(f"go-go-go may rent from {held_cloud.group(1)}, at ${held.group(1)} for an hour "
                      "of the user's time.")
            elif old:
                print("go-go-go covers this machine only.")
        elif path.exists():
            print(f"{path} holds no rstack rules.")
        else:
            print(f"{path} does not exist yet.")
        print(f"The rules are: {', '.join(ORDER)}")
        return

    if found:
        before, after = text[:found[0]], text[found[1]:]
        new = join(before, block, after)
    elif block:
        before, after = (CURSOR_HEAD if path.suffix == ".mdc" and not text.strip() else text), ""
        new = join(before, block, after)
    else:
        print(f"{path} holds no rstack rules, so nothing changed.")
        return

    if not block and new.strip() in ("", CURSOR_HEAD.strip()) and not path.is_symlink():
        path.unlink()
        print(f"Removed {path}, which held only the rstack rules.")
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((new.replace("\n", "\r\n") if crlf else new).encode("utf-8"))
    if names:
        print(f"Wrote these rules to {path}: {', '.join(names)}")
        twice = headings_outside(before + after, names)
        if twice:
            print(f"Outside the rstack block, the file has its own section headed: {', '.join(twice)}. "
                  "Show that section to the user. If it says the same thing as the new rule, offer to delete it.")
    else:
        print(f"Removed the rstack rules from {path}.")


if __name__ == "__main__":
    main()
