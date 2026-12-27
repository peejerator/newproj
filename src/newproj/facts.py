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

SKIP, TODO, NONE = "skip", "todo", "none"
STARTER_LANGUAGE = "python"  # the only language with a starter
FILES = ["AGENTS.md", "README.md", "LICENSE"]

# The choices in copier.yml: answer, then label.
LANGUAGES = {"python": "Python", "js-ts": "JavaScript/TypeScript", "c-cpp": "C/C++", "java": "Java", "go": "Go",
             "rust": "Rust", "other": "Other"}
LICENSES = {"none": "None", "MIT": "MIT", "Apache-2.0": "Apache-2.0"}

BULLET = r"^\s*(?:[-*+]|\d+[.)])\s+"
# `TODO:` or `TODO(name):` anywhere in a line, and `TODO`, alone or followed by a parenthesis, as a whole line or
# labeled value, after any markup. Code examples count too (E-028, item 5). Text that only mentions the word, such
# as "A TODO list app" or `TODO:` in backticks, is not a placeholder.
PLACEHOLDER = re.compile(r"(?<![\w`])TODO(?:\([^)]*\))?\s*:"
                         r"|^(?:\[[xX]\]|</?[a-zA-Z][^>]*>|[^\w`]|\d)*(?:[^\W\d][^:`]*:\s+|Copyright \(c\)\s+)?"
                         r"TODO(?:\s*\(|(?:</?[a-zA-Z][^>]*>|[^\w`])*$)")
COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
EMPHASIS = re.compile(r"(?<=\S)[*_]+|[*_]+(?=\S)")
# Where a description belongs (E-028, item 5). An underlined title or heading counts like one with `#`.
UNDERLINED = r"^ {0,3}(?![#\s]|(?:[>*+-]|\d+[.)])\s).*[^\s=*_-].*\n {0,3}-+[ \t]*$"
PROJECT_HEADING = re.compile(r"^ {0,3}(?:##[ \t]+Project(?:[ \t]+#+)?|Project[ \t]*\n {0,3}-+)[ \t]*$", re.MULTILINE)
SECTION = re.compile(rf"^ {{0,3}}##?(?:[ \t]|$)|{UNDERLINED}", re.MULTILINE)
README_TITLE = re.compile(r"^ {0,3}#(?:[ \t].*)?$|^ {0,3}\S.*\n {0,3}=+[ \t]*$|<h1\b(?s:.*?)</h1>", re.MULTILINE)
README_SECTION = re.compile(rf"^ {{0,3}}##(?:[ \t]|$)|{UNDERLINED}|<h2\b", re.MULTILINE)
FRONT_MATTER = re.compile(r"\A---\n.*?^---$", re.MULTILINE | re.DOTALL)
# The template's own lines there.
NAME_LINE = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?Name:.*$", re.MULTILINE)
AGENTS_LINK = "Instructions for people and AI agents working on this project are in [`AGENTS.md`](AGENTS.md)."


TEXT = re.compile(r"[^\s=*_-]")  # not only blanks or a Markdown rule such as `---`
# A description that starts like this would not show, or would change how the rest of the file reads: a heading, a
# code block, HTML, or a link definition.
BLOCK_SYNTAX = re.compile(r"#{1,6}(?:\s|$)|`{3}|~{3}|<[a-zA-Z/!?]|\[[^\]]+\]:")


@dataclass(frozen=True)
class Fact:
    """One project fact. `filled` finds it in a file; without a pattern, `missing` looks for a description."""

    key: str  # the answer in copier.yml
    option: str
    label: str
    question: str
    files: tuple[str, ...]
    hint: str
    filled: str = ""
    applies: str = ""  # finds the text without which the file needs no such fact
    none: str = ""  # what the answer `none` means, where it is one
    choices: tuple[tuple[str, str], ...] = ()

    def missing(self, name: str, text: str) -> bool:
        text = COMMENT.sub("", plain(text))
        if self.applies and re.search(self.applies, text) is None:
            return False
        if self.filled:
            return re.search(self.filled, text, re.MULTILINE) is None
        return not has_description(name, text)


def command(name: str, label: str, filled: str) -> Fact:
    return Fact(f"{name}_command", f"--{name}", f"{label.lower()} command", f"{label} command?", ("AGENTS.md",),
                f"Add it under '## Commands' in AGENTS.md: - {label}: `<command>`, or none",
                filled=rf"(?i){BULLET}(?:{filled})(?:\s+commands?)?(?:\s*\([^)\n]*\))?:[ \t]*\S",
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
               filled=rf"(?i){BULLET}commits:[ \t]*\S")
FORMAL_AREAS = Fact("formal_areas", "--formal-areas", "areas that always need extra care",
                    "Which areas always need extra care (formal tier), for example payments or data migrations?",
                    ("AGENTS.md",), "Add a rule to AGENTS.md with this label: - Always formal tier: <areas>, or none",
                    filled=rf"(?i){BULLET}always formal tier:[ \t]*\S", none="means no area does")

FACTS = [DESCRIPTION, LICENSE, COPYRIGHT_HOLDER, *COMMANDS, COMMITS, FORMAL_AREAS]
LANGUAGES_OPTION = "--language"


# Finding facts in the files


def plain(text: str) -> str:
    """The text without emphasis, such as in `**Test:**`, line by line."""
    return "\n".join(EMPHASIS.sub("", line) for line in text.removeprefix("\ufeff").splitlines())


def placeholders(text: str) -> Iterator[tuple[int, str]]:
    """Line number and text of every TODO placeholder, including those of earlier template versions."""
    for number, (line, bare) in enumerate(zip(text.splitlines(), plain(text).split("\n")), 1):
        if PLACEHOLDER.search(bare):
            yield number, line.strip()


def has_description(name: str, text: str) -> bool:
    """Whether the file, given as `plain` text without comments, has any text of its own where the description belongs: under '## Project' in AGENTS.md,
    and between the title and the first '##' heading in README.md. It does not judge what the text says; only
    blank lines, comments, and Markdown rules (`---`) are not text."""
    if name == "AGENTS.md":
        heading = PROJECT_HEADING.search(text)
        text = SECTION.split(text[heading.end():], maxsplit=1)[0] if heading else ""
        text = NAME_LINE.sub("", text, count=1)
    else:
        text = README_SECTION.split(FRONT_MATTER.sub("", text), maxsplit=1)[0]
        title = README_TITLE.search(text)
        text = text[title.end() if title else 0:].replace(AGENTS_LINK, "")
    return TEXT.search(text) is not None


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
    if not TEXT.search(answer):
        raise ValueError("this has no text")
    if fact is DESCRIPTION and BLOCK_SYNTAX.match(answer):
        raise ValueError("start with plain text, not with a heading, a code block, HTML, or a link definition")
    if PLACEHOLDER.search(EMPHASIS.sub("", answer)):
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
