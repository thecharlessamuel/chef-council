#!/usr/bin/env python3
"""Check the member profiles against the council roster and the vetting records.

Usage: python3 scripts/check-profiles.py [repository-root]

A member profile is agents/profiles/<slug>/PROFILE.md, where <slug> is the
file name of the lens's record, kitchen/vetting/<slug>.md. The members index,
agents/profiles/INDEX.md, has one table row per profile that starts
| [<lens>](<slug>/PROFILE.md) | <seat> |. The check fails when:

- a lens seated in kitchen/council.md has no profile, or a profile folder
  is for a slug the roster does not seat;
- a profile folder holds no PROFILE.md;
- a profile folder has no INDEX row, an INDEX row names no profile folder,
  or a folder has more than one row;
- a profile has no link to its own record, or that link does not lead to a
  file;
- a profile's title line, or its INDEX row's lens or seat, differs from the
  record's lens and seat lines;
- a profile holds a web link, a double quotation mark, or a blockquote,
  since a profile describes an approach and never quotes or points at a
  person.

Prints one line per problem and exits 1, or prints
"profiles checked: <N> profiles" and exits 0. Exit 2 means a usage error.
"""

import os
import re
import sys

PROFILES = "agents/profiles"
INDEX = "agents/profiles/INDEX.md"
ROSTER = "kitchen/council.md"
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ENTRY = re.compile(r"^### \[.+ lens\]\(vetting/(%s)\.md\)$" % SLUG)
ROW = re.compile(r"^\| \[(.+?)\]\((%s)/PROFILE\.md\) \| ([a-z]+) \|" % SLUG)
LINK = re.compile(r"\]\(([^)\s]+)\)")
WEB = re.compile(r"https?://", re.IGNORECASE)


def read_lines(path):
    """Return the file's lines, or None when it is not readable UTF-8 text."""
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().split("\n")
    except (OSError, UnicodeDecodeError):
        return None


def record_fields(path):
    """Return the lens and seat lines of a record's front matter, or None."""
    lines = read_lines(path)
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        match = re.fullmatch(r"(lens|seat): (.*\S)", line)
        if match:
            fields[match.group(1)] = match.group(2)
    return fields if len(fields) == 2 else None


def text_problems(lines):
    problems = []
    for number, line in enumerate(lines, 1):
        if WEB.search(line):
            problems.append("line %d: a profile holds no web link" % number)
        if line.startswith(">") or any(mark in line for mark in '"“”'):
            problems.append(
                "line %d: double quotation marks and blockquotes are not allowed"
                % number
            )
    return problems


def check_profile(root, slug, lines):
    """Return the problems of one profile's lines."""
    problems = []
    folder = os.path.join(root, PROFILES, slug)
    target = os.path.normpath(os.path.join(root, "kitchen", "vetting", slug + ".md"))
    own = [
        link for link in LINK.findall("\n".join(lines))
        if os.path.normpath(os.path.join(folder, link)) == target
    ]
    record = "kitchen/vetting/%s.md" % slug
    if not own:
        problems.append(
            "no link to its record, ../../../%s" % record
        )
    elif not os.path.isfile(target):
        problems.append("its link to %s leads to no file" % record)
    fields = record_fields(target) if os.path.isfile(target) else None
    if fields:
        title = next((line for line in lines if line.strip()), "")
        if title != "# " + fields["lens"]:
            problems.append(
                "the first line must be the title # %s, the record's lens"
                % fields["lens"]
            )
    return problems + text_problems(lines), fields


def check_index(lines):
    """Return ({slug: [(lens, seat)]}, problems) for the INDEX lines."""
    rows = {}
    problems = []
    for number, line in enumerate(lines, 1):
        if not line.startswith("| ["):
            continue
        match = ROW.match(line)
        if not match:
            problems.append(
                "line %d: a member row must start | [<lens>](<slug>/PROFILE.md) | <seat> |"
                % number
            )
            continue
        rows.setdefault(match.group(2), []).append((match.group(1), match.group(3)))
    return rows, problems + text_problems(lines)


def main(argv):
    if len(argv) > 2:
        print("usage: check-profiles.py [repository-root]", file=sys.stderr)
        return 2
    if len(argv) == 2:
        root = argv[1]
    else:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    problems = []
    seated = []
    roster = read_lines(os.path.join(root, ROSTER))
    if roster is None:
        problems.append((ROSTER, "file is missing or cannot be read as UTF-8 text"))
    else:
        seated = [match.group(1) for match in map(ENTRY.match, roster) if match]

    base = os.path.join(root, PROFILES)
    folders = []
    if os.path.isdir(base):
        folders = sorted(
            name for name in os.listdir(base)
            if not name.startswith(".") and os.path.isdir(os.path.join(base, name))
        )
    else:
        problems.append((PROFILES, "folder is missing"))

    index = read_lines(os.path.join(root, INDEX))
    rows = {}
    if index is None:
        if os.path.isdir(base):
            problems.append((INDEX, "file is missing or cannot be read as UTF-8 text"))
    else:
        rows, found = check_index(index)
        problems.extend((INDEX, text) for text in found)

    profiles = {}
    for name in folders:
        where = "%s/%s" % (PROFILES, name)
        if not re.fullmatch(SLUG, name):
            problems.append((where, "folder name is not a lowercase, hyphenated slug"))
            continue
        if name not in seated and roster is not None:
            problems.append((where, "%s is not seated in %s" % (name, ROSTER)))
        path = os.path.join(base, name, "PROFILE.md")
        if not os.path.isfile(path):
            problems.append((where, "holds no PROFILE.md"))
            continue
        lines = read_lines(path)
        if lines is None:
            problems.append((where + "/PROFILE.md", "cannot be read as UTF-8 text"))
            continue
        found, fields = check_profile(root, name, lines)
        problems.extend((where + "/PROFILE.md", text) for text in found)
        profiles[name] = fields
        if index is None:
            continue
        if name not in rows:
            problems.append((INDEX, "%s: no row for this profile" % name))
        elif len(rows[name]) > 1:
            problems.append((INDEX, "%s: more than one row" % name))
        elif fields:
            lens, seat = rows[name][0]
            if lens != fields["lens"]:
                problems.append((INDEX, "%s: lens differs from its record" % name))
            if seat != fields["seat"]:
                problems.append((INDEX, "%s: seat differs from its record" % name))

    for slug in sorted(rows):
        if slug not in folders:
            problems.append((INDEX, "%s: row names no folder %s/%s" % (slug, PROFILES, slug)))
    for slug in seated:
        if slug not in folders:
            problems.append(
                (ROSTER, "%s: seated, but %s/%s/PROFILE.md is missing" % (slug, PROFILES, slug))
            )

    if problems:
        for path, text in sorted(problems, key=lambda problem: problem[0]):
            print("%s: %s" % (path, text))
        return 1
    print("profiles checked: %d profiles" % len(profiles))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
