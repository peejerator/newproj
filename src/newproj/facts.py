"""The project facts of AGENTS.md, README.md, and LICENSE: asking for them, and finding what is missing (E-028).

`newproj new` asks for every fact, in a terminal or through options. The text answers `skip` and `todo` are
recorded as they are in .copier-answers.yml: `skip` leaves the item out of the project, and `todo` makes the
template write a TODO placeholder in its place.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from markdown_it import MarkdownIt

SKIP, TODO, NONE = "skip", "todo", "none"
STARTER_LANGUAGE = "python"  # the only language with a starter
FILES = ["AGENTS.md", "README.md", "LICENSE"]

# The choices in copier.yml: answer, then label.
LANGUAGES = {"python": "Python", "js-ts": "JavaScript/TypeScript", "c-cpp": "C/C++", "java": "Java", "go": "Go",
             "rust": "Rust", "other": "Other"}
LICENSES = {"none": "None", "MIT": "MIT", "Apache-2.0": "Apache-2.0"}

# `TODO:` or `TODO(name):` anywhere in a line, and `TODO`, alone or followed only by a parenthesis, as a whole line
# or labeled value, after any markup. `placeholders` applies it to the line without inline code. Text that only
# mentions the word, such as "A TODO list app" or "TODO (the tracker) exports JSON", is not a placeholder.
PLACEHOLDER = re.compile(r"(?<!\w)TODO(?:\([^)]*\))?\s*:"
                         r"|^(?:\[[xX]\]|</?[a-zA-Z][^>]*>|[^\w`]|\d)*(?:[^\W\d][^:`]*:\s+|Copyright \(c\)\s+)?"
                         r"TODO(?:\(|(?:\s*\([^)]*\))?(?:</?[a-zA-Z][^>]*>|[^\w`])*$)")
CODE = re.compile(r"(?<!`)(?P<ticks>`+)(?!`)(?P<code>.+?)(?<!`)(?P=ticks)(?!`)")
# After a label: its value, on the same line or wrapped to the next one, unless that has a label of its own.
VALUE = r":(?:[ \t]*\n(?![^\n:`]*:(?:\s|$)))?[ \t]*\S"
EMPHASIS = re.compile(r"(?<=\S)[*_]+|[*_]+(?=\S)")
TEXT = re.compile(r"[^\s=*_-]")  # not only blanks or a Markdown rule such as `---`

MARKDOWN = MarkdownIt("commonmark").enable("table")
FRONT_MATTER = re.compile(r"\A---\n(?=[\w-]+:\s).*?^---$", re.MULTILINE | re.DOTALL)
COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
HTML_HEADING = re.compile(r"<(h[1-6])\b[^>]*>((?:(?!</?h[1-6]\b).)*)</\1>", re.DOTALL | re.IGNORECASE)
TAG = re.compile(r"<[^>]*>")
UNREAD = {"blockquote_open": 1, "blockquote_close": -1, "table_open": 1, "table_close": -1}
UNREAD_NOTE = "the file has code blocks, tables, quotes, or HTML, which newproj does not read"
# The template's own lines where a description belongs, as `blocks` reads them.
NAME_LINE = re.compile(r"^[ \t]*Name:.*$", re.MULTILINE)
AGENTS_LINK = "Instructions for people and AI agents working on this project are in `AGENTS.md`."


@dataclass(frozen=True)
class Fact:
    """One project fact. Without a pattern, `find` looks for a description."""

    key: str  # the answer in copier.yml
    option: str
    label: str
    question: str
    files: tuple[str, ...]
    hint: str
    label_pattern: str = ""  # finds the label before the value in AGENTS.md
    filled: str = ""  # finds the fact in LICENSE
    applies: str = ""  # finds the text without which the file needs no such fact
    none: str = ""  # what the answer `none` means, where it is one
    choices: tuple[tuple[str, str], ...] = ()

    def find(self, name: str, text: str) -> bool | None:
        """Whether the file has the fact. None when it is not in the Markdown that `blocks` reads, but the file has
        other Markdown where it could be."""
        if name == "LICENSE":  # plain text
            return (re.search(self.applies, text) is None
                    or re.search(self.filled, text.removeprefix("\ufeff"), re.MULTILINE) is not None)
        parsed = blocks(text)
        if not self.label_pattern:
            return find_description(name, parsed)
        labeled = re.compile(rf"^[ \t]*(?:{self.label_pattern}){VALUE}", re.MULTILINE | re.IGNORECASE)
        if any(kind == "text" and labeled.search(content) for kind, content in parsed):
            return True
        return None if any(kind == "unread" for kind, _ in parsed) else False


def command(name: str, label: str, filled: str) -> Fact:
    return Fact(f"{name}_command", f"--{name}", f"{label.lower()} command", f"{label} command?", ("AGENTS.md",),
                f"Add it under '## Commands' in AGENTS.md: - {label}: `<command>`, or none",
                label_pattern=rf"(?:{filled})(?:[ \t]+commands?)?(?:[ \t]*\([^)\n]*\))?",
                none="says there is none")


DESCRIPTION = Fact("description", "--description", "description", "One-line description of the project?",
                   ("AGENTS.md", "README.md"),
                   "Describe the project under '## Project' in AGENTS.md and below the title of README.md.")
LICENSE = Fact("license", "--license", "license", "License?", (), "", choices=tuple(LICENSES.items()))
COPYRIGHT_HOLDER = Fact("copyright_holder", "--copyright-holder", "copyright holder",
                        "Copyright holder for the MIT license?", ("LICENSE",),
                        "Add it below the title of LICENSE: Copyright (c) <holder>",
                        # Something after the word, the sign, and the years, other than a blank such as [fullname].
                        filled=r"^[ \t]*(?:Copyright\b|\([cC]\)|©)(?:[ \t]|\([cC]\)|©|[\d,:\u2013-])*"
                               r"[^\s\d,:()©\u2013\[<-]",
                        # The condition only MIT has in these words, and which refers to the line.
                        applies=r"above\s+copyright\s+notice\s+and\s+this\s+permission\s+notice\s+shall\s+be")
COMMANDS = [
    command("build", "Build", r"build"),
    command("test", "Test", r"(?:run\s+)?(?:the\s+)?tests?"),
    command("run", "Run", r"run"),
    command("lint", "Lint and format", r"(?:lint|format)(?:\s*(?:and|or|&|/|,)\s*(?:lint|format))?"),
]
# These two rules are free text, so only their labels count as filled in: other wording cannot be told apart
# from a line that merely mentions commits or formal tasks.
COMMITS = Fact("commits", "--commits", "who makes commits",
               "Who makes commits? user: the user makes every commit; agent: the agent commits its own work; "
               "or a rule in your own words.",
               ("AGENTS.md",), "Add a rule to AGENTS.md with this label: - Commits: <who makes them>",
               label_pattern="commits")
FORMAL_AREAS = Fact("formal_areas", "--formal-areas", "areas that always need extra care",
                    "Which areas always need extra care (formal tier), for example payments or data migrations?",
                    ("AGENTS.md",), "Add a rule to AGENTS.md with this label: - Always formal tier: <areas>, or none",
                    label_pattern="always formal tier", none="means no area does")

FACTS = [DESCRIPTION, LICENSE, COPYRIGHT_HOLDER, *COMMANDS, COMMITS, FORMAL_AREAS]
LABELS = "|".join(fact.label_pattern for fact in FACTS if fact.label_pattern)
CODE_VALUE = re.compile(rf"(?P<label>[^\w`]*(?i:{LABELS}):\s*){CODE.pattern}[^\w`]*")
LANGUAGES_OPTION = "--language"


# Finding facts in the files


def inline_text(children: list) -> str:
    """The text a reader sees, without markup other than the backticks of code. An image counts as its description."""
    parts = []
    for token in children:
        if token.type in ("softbreak", "hardbreak"):
            parts.append("\n")
        elif token.type == "image":
            parts.append(token.content or "image")
        elif token.type == "code_inline":
            parts.append(f"`{token.content}`")
        elif token.type != "html_inline":
            parts.append(token.content)
    return "".join(parts)


def blocks(text: str) -> list[tuple[str, str]]:
    """The kind and text of each part of a Markdown file: `h1` to `h6`, `text` for a paragraph, also in a list
    item, and `unread` for what newproj does not interpret: code blocks, tables, quotes, and HTML other than
    comments and headings."""
    found: list[tuple[str, str]] = []
    text = FRONT_MATTER.sub("", text.removeprefix("\ufeff").replace("\r\n", "\n"))
    kind, unread = "text", 0
    for token in MARKDOWN.parse(text):
        if token.type in UNREAD:
            unread += UNREAD[token.type]
            if token.nesting == 1:
                found.append(("unread", ""))
        elif unread:
            continue
        elif token.type == "heading_open":
            kind = token.tag if token.level == 0 else "text"  # a heading in a list item starts no section
        elif token.type == "heading_close":
            kind = "text"
        elif token.type == "inline":
            children = token.children or []
            found.append((kind, inline_text(children)))
            if any(child.type == "html_inline" and COMMENT.sub("", child.content) for child in children):
                found.append(("unread", token.content))
        elif token.type in ("fence", "code_block"):
            found.append(("unread", ""))
        elif token.type == "html_block":
            html = COMMENT.sub("", token.content).strip()
            heading = HTML_HEADING.fullmatch(html)
            if heading:
                found.append((heading[1].lower(), TAG.sub("", heading[2]).strip()))
            elif html:
                found.append(("unread", html))
    return found


def find_description(name: str, parsed: list[tuple[str, str]]) -> bool | None:
    """Whether there is any text of the project's own where the description belongs: under '## Project' in
    AGENTS.md, and between the title and the first '##' heading in README.md. It does not judge what it says, but a TODO
    placeholder is not a description."""
    html_section = re.compile(r"<h2\b", re.IGNORECASE)  # a section starts somewhere in this HTML
    if name == "AGENTS.md":
        if ("h2", "Project") not in parsed:
            return None if any(kind == "unread" and html_section.search(html) for kind, html in parsed) else False
        parsed = parsed[parsed.index(("h2", "Project")) + 1:]
    ends = ("h1", "h2") if name == "AGENTS.md" else ("h2",)
    section = []
    for kind, content in parsed:
        if kind in ends:
            break
        section.append((kind, content))
        if kind == "unread" and html_section.search(content):
            break
    if name == "README.md":
        title = next((i for i, (kind, _) in enumerate(section) if kind == "h1"), -1)
        section = section[title + 1:]
    text = "\n\n".join(content for kind, content in section if kind != "unread")
    text = NAME_LINE.sub("", text, count=1) if name == "AGENTS.md" else text.replace(AGENTS_LINK, "")
    if any(TEXT.search(line) and not (line.lstrip().startswith("TODO") and any(placeholders(line)))
           for line in text.splitlines()):
        return True
    return None if any(kind == "unread" for kind, _ in section) else False


def placeholders(text: str) -> Iterator[tuple[int, str]]:
    """Line number and text of every TODO placeholder, including those of earlier template versions. A line with
    several placeholders comes once for each. Code blocks count too (E-028, item 5). Inline code only mentions the
    word, unless it is all of a labeled value, as in - Test: `TODO`."""
    for number, line in enumerate(text.removeprefix("\ufeff").splitlines(), 1):
        bare = EMPHASIS.sub("", line)
        labeled = CODE_VALUE.fullmatch(bare)
        code = labeled["code"].strip() if labeled else ""
        bare = labeled["label"] + code if code.startswith("TODO") else CODE.sub("`", bare)
        for _ in PLACEHOLDER.finditer(bare):
            yield number, line.strip()


# Reading answers


def parse_text(fact: Fact, answer: str, todo: bool = True) -> str:
    """The answer in its recorded form. Raises ValueError with the reason when it is not one."""
    answer = answer.strip()
    if not answer:
        raise ValueError("an answer is required" + (" (or skip, or todo)" if todo else " (or skip)"))
    if any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in answer):
        raise ValueError("use a single line without control characters")
    word = answer.lower()
    if word == TODO and not todo:
        raise ValueError("adopt writes no TODO placeholders; use skip, and the report lists the item")
    if word in (SKIP, TODO) or (word == NONE and fact.none):
        return word
    if fact is COMMITS and word in ("user", "me", "agent"):
        return "user" if word == "me" else word
    if fact is DESCRIPTION:
        kind, visible = next(iter(blocks(answer)), ("text", ""))
        if kind != "text":
            raise ValueError("start with plain text, not with a heading, a code block, a quote, or HTML")
    elif fact in (COMMITS, FORMAL_AREAS):  # Markdown after the label
        visible = blocks(f"Rule: {answer}")[0][1].removeprefix("Rule:")
    else:
        visible = answer
    if not TEXT.search(visible):
        raise ValueError("this has no visible text")
    # The line the template writes, as doctor will read it.
    line = answer
    if fact in COMMANDS:
        line = f"- {fact.option[2:]}: " + (answer if "`" in answer else f"`{answer}`")
    elif fact.label_pattern:
        line = f"- {fact.label_pattern}: {answer}"
    if any(placeholders(line)):
        raise ValueError("this reads as a TODO placeholder; answer todo to get one")
    return answer


def parse_choice(answer: str, choices: dict[str, str]) -> str:
    for value, label in choices.items():
        if answer.strip().lower() in (value.lower(), label.lower()):
            return value
    raise ValueError(f"{answer.strip()!r} is not one of: {', '.join(choices)}")


def parse_languages(answers: Iterable[str]) -> list[str]:
    names = [name for answer in answers for name in answer.split(",") if name.strip()]
    if not names:
        raise ValueError("choose at least one (other, if none of them fits)")
    chosen = {parse_choice(name, LANGUAGES) for name in names}
    return [language for language in LANGUAGES if language in chosen]


# Options


def add_arguments(parser: argparse.ArgumentParser) -> None:
    group = parser.add_argument_group(
        "project facts", "Asked for in a terminal when not given here; required without one. "
                         "Text options also take skip (leave the item out) or todo (keep it as a TODO).")
    group.add_argument(LANGUAGES_OPTION, action="append", metavar="LANGUAGE", dest="languages",
                       help=f"{', '.join(LANGUAGES)}; repeat it, or separate several with commas")
    for fact in FACTS:
        text = ", ".join(value for value, _ in fact.choices) or fact.label
        if fact.none:
            text += f"; none {fact.none}"
        if fact in COMMANDS:
            text += " (not with python, which has a starter)"
        if fact is COPYRIGHT_HOLDER:
            text += " (only with --license MIT)"
        if fact is COMMITS:
            text += ": user, agent, or a rule in your own words"
        group.add_argument(fact.option, dest=fact.key, metavar="ANSWER", help=text)


def from_options(args: argparse.Namespace) -> tuple[dict[str, object], list[str]]:
    """The valid answers given as options, and the problems with the others."""
    answers: dict[str, object] = {}
    problems = []
    if args.languages is not None:
        try:
            answers["languages"] = parse_languages(args.languages)
        except ValueError as error:
            problems.append(f"{LANGUAGES_OPTION}: {error}")
    for fact in FACTS:
        given = getattr(args, fact.key)
        if given is None:
            continue
        try:
            answers[fact.key] = parse_choice(given, dict(fact.choices)) if fact.choices else parse_text(fact, given)
        except ValueError as error:
            problems.append(f"{fact.option}: {error}")
    return answers, problems


def conflicts(args: argparse.Namespace, answers: dict[str, object]) -> list[str]:
    """Options that the languages or the license, given or asked, make meaningless."""
    problems = []
    if STARTER_LANGUAGE in answers.get("languages", []):
        problems += [f"{fact.option} does not apply with {LANGUAGES_OPTION} python: the starter sets the command"
                     for fact in COMMANDS if getattr(args, fact.key) is not None]
    if args.copyright_holder is not None and answers.get("license", "MIT") != "MIT":
        problems.append(f"{COPYRIGHT_HOLDER.option} applies only with {LICENSE.option} MIT")
    return problems


def missing_options(args: argparse.Namespace) -> list[str]:
    """Every option still needed without a terminal, with its condition while that is open."""
    answers, _ = from_options(args)
    missing = [] if args.languages is not None else [LANGUAGES_OPTION]
    for fact in FACTS:
        if getattr(args, fact.key) is not None:
            continue
        note = ""
        if fact in COMMANDS:
            if STARTER_LANGUAGE in answers.get("languages", []):
                continue
            note = "" if "languages" in answers else f" (unless {LANGUAGES_OPTION} includes python)"
        if fact is COPYRIGHT_HOLDER:
            if answers.get("license", "MIT") != "MIT":
                continue
            note = "" if "license" in answers else f" (with {LICENSE.option} MIT)"
        missing.append(fact.option + note)
    return missing


# Questions


def interactive() -> bool:
    return sys.stdin.isatty()


def prompt() -> str:
    try:
        import readline  # noqa: F401  Line editing for input(); not available on Windows, which has its own.
    except ImportError:
        pass
    return input("> ")


def ask_languages() -> list[str]:
    print(f"\nWhich languages does the project use? ({', '.join(LANGUAGES)}; separate several with commas)")
    while True:
        try:
            return parse_languages([prompt()])
        except ValueError as error:
            print(f"  {error}")


def ask_fact(fact: Fact, todo: bool) -> str:
    if fact.choices:
        note = ", ".join(value for value, _ in fact.choices)
    else:
        note = (f"none {fact.none}; " if fact.none else "") + "skip leaves it out"
        note += "; todo keeps it as a TODO" if todo else ""
    print(f"\n{fact.question} ({note})")
    while True:
        answer = prompt()
        try:
            return parse_choice(answer, dict(fact.choices)) if fact.choices else parse_text(fact, answer, todo)
        except ValueError as error:
            print(f"  {error}")


def asked(languages: list[str]) -> list[Fact]:
    """The facts `newproj new` needs besides the languages. The starter settles the commands."""
    return [fact for fact in FACTS
            if fact is not COPYRIGHT_HOLDER and not (fact in COMMANDS and STARTER_LANGUAGE in languages)]


def ask(answers: dict[str, object], wanted: list[Fact], todo: bool = True) -> None:
    """Ask for the `wanted` facts that have no answer yet, and for the holder an MIT license needs."""
    for fact in wanted:
        if fact.key not in answers:
            answers[fact.key] = ask_fact(fact, todo)
        if fact is LICENSE and answers[fact.key] == "MIT" and COPYRIGHT_HOLDER.key not in answers:
            answers[COPYRIGHT_HOLDER.key] = ask_fact(COPYRIGHT_HOLDER, todo)


def open_items(answers: dict[str, object]) -> str:
    """What the user marked `todo` and what they skipped, each with its files. Empty when there is nothing."""
    blocks = []
    for answer, title in ((TODO, "Marked TODO, to fill in:"), (SKIP, "Skipped, left out:")):
        items = [f"  {fact.label} ({', '.join(fact.files)})" for fact in FACTS if answers.get(fact.key) == answer]
        if items:
            blocks.append("\n".join([title, *items]))
    return "\n".join(blocks)
