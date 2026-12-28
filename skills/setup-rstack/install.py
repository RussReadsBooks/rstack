#!/usr/bin/env python3
"""Put rstack's standing rules into an agent file, between two marker lines.

    install.py FILE                                say which rules FILE holds
    install.py --rules tk,questions --show         print the block, write nothing
    install.py FILE --rules tk,questions           write the block (replaces list)
    install.py FILE --add rstack-compute           add rule(s) while keeping & refreshing existing ones
    install.py FILE --refresh                      refresh existing rules in place to latest text
    install.py FILE --remove                       take the block out

Everything outside the markers stays as it was. Writing again replaces the
block in place, so the script is safe to run any number of times.
"""
import argparse
import re
import sys
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent / "rules"
ORDER = ["deslop-writing", "questions", "tk", "voice-transcription",
         "american-spelling", "british-spelling", "rstack-compute"]
NOTE = ("<!-- Standing rules from rstack. The setup-rstack skill writes this block and "
        "overwrites any edit made inside it. Run the skill again to change the rules. -->")
END = "<!-- rstack:end -->"
START_LINE = re.compile(r"^<!-- rstack:start((?: [a-z-]+)*) -->[ \t]*$", re.M)
END_LINE = re.compile(r"^<!-- rstack:end -->[ \t]*$", re.M)
CURSOR_HEAD = "---\ndescription: Standing rules from rstack\nalwaysApply: true\n---\n"
OLD_TITLES = {"deslop-writing": ["Unslop"]}  # what earlier releases told people to call a rule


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


def build(names):
    parts = [f"<!-- rstack:start {' '.join(names)} -->", NOTE]
    parts += [(RULES_DIR / f"{n}.md").read_text(encoding="utf-8").strip() for n in names]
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
        for title in [heading.lstrip("# ").strip()] + OLD_TITLES.get(n, []):
            if re.search(rf"^#+\s*{re.escape(title)}\b", outside, re.M | re.I):
                found.append(title)
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?")
    p.add_argument("--rules", help="comma-separated rule names (replaces existing list)")
    p.add_argument("--add", help="comma-separated rule names to add while keeping existing rules")
    p.add_argument("--refresh", action="store_true", help="refresh existing rules in place to latest text")
    p.add_argument("--show", action="store_true", help="print the block and write nothing")
    p.add_argument("--remove", action="store_true", help="take the rstack block out of the file")
    a = p.parse_args()

    if a.show and not a.file:
        names = [] if a.remove or a.rules is None else parse_rules(a.rules)
        print(build(names) if names else "(no rules chosen)")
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
    had = [n for n in (found[2] if found else []) if n in ORDER]

    if a.remove:
        names = []
    elif a.rules is not None:
        names = parse_rules(a.rules)
    elif a.add is not None:
        added = parse_rules(a.add)
        merged = list(had)
        for n in added:
            if n == "american-spelling" and "british-spelling" in merged:
                merged.remove("british-spelling")
            elif n == "british-spelling" and "american-spelling" in merged:
                merged.remove("american-spelling")
            if n not in merged:
                merged.append(n)
        names = [n for n in ORDER if n in merged]
    elif a.refresh:
        if not had:
            print(f"{path} holds no rstack rules to refresh.")
            return
        names = [n for n in ORDER if n in had]
    else:
        if a.show:
            print(build(had) if had else "(no rules chosen)")
            return
        if found:
            print(f"{path} holds these rstack rules: {', '.join(found[2]) or 'none named'}")
            missing = [n for n in ORDER if n not in found[2] and not (
                n in ("american-spelling", "british-spelling")
                and any(s in found[2] for s in ("american-spelling", "british-spelling"))
            )]
            print("Not yet enabled: " + (", ".join(missing) or "none"))
        elif path.exists():
            print(f"{path} holds no rstack rules.")
        else:
            print(f"{path} does not exist yet.")
        print(f"The rules are: {', '.join(ORDER)}")
        return

    if a.show:
        print(build(names) if names else "(no rules chosen)")
        return

    block = build(names) if names else ""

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
        had = found[2] if found else []
        print("Added: " + (", ".join(n for n in names if n not in had) or "none"))
        print("Removed: " + (", ".join(n for n in had if n not in names) or "none"))
        twice = headings_outside(before + after, names)
        if twice:
            print(f"Outside the rstack block, the file has its own section headed: {', '.join(twice)}. "
                  "Show that section to the user. If it says the same thing as the new rule, offer to delete it.")
    else:
        print(f"Removed the rstack rules from {path}.")


if __name__ == "__main__":
    main()
