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

# The standard format (E-028, item 5): one exact line for each fact, which the generated AGENTS.md tells agents to
# keep. Other wording and Markdown are not interpreted.
LINT_LABELS = ("Lint and format", "Lint")  # the starter has separate lint and format commands
LABELS = ("Build", "Test", "Run", *LINT_LABELS, "Format", "Commits", "Always formal tier")
# A TODO placeholder is a whole line. The parenthesis is from the v0.1.0 template.
PLACEHOLDER = re.compile(rf"(?:- )?(?:(?:{'|'.join(LABELS)}): |Copyright \(c\) )?"
                         r"TODO(?::.*| \(remove if not applicable\))?")
AGENTS_LINK = "Instructions for people and AI agents working on this project are in [`AGENTS.md`](AGENTS.md)."
# Not only a year, and not the blanks of a license form, `[year] [fullname]`.
HOLDER_LINE = re.compile(r"Copyright \(c\) (?!(?:(?:\d{4}(?:-\d{4})?|\[year\]),? ?)?(?:\[fullname\])?$).+")
MIT_CONDITION = "The above copyright notice and this permission notice shall be included"

TEXT = re.compile(r"(?!<!--).*[^\s=*_-]")  # not only Markdown punctuation such as `---`, or a comment
BLOCK_START = re.compile(r"#{1,6}(?:\s|$)|```|~~~|<[a-zA-Z/]")  # a heading, a code block, or HTML


@dataclass(frozen=True)
class Fact:
    """One project fact, and its line in the standard format."""

    key: str  # the answer in copier.yml
    option: str
    label: str
    question: str
    files: tuple[str, ...]
    form: str  # the standard format, as shown to the user
    labels: tuple[str, ...] = ()  # of its line in AGENTS.md: `- <label>: <value>`
    none: str = ""  # what the answer `none` means, where it is one
    choices: tuple[tuple[str, str], ...] = ()

    def missing(self, name: str, text: str, todo_counts: bool = False) -> bool:
        """Whether the file lacks the fact in the standard format. A TODO placeholder fills it in only if `todo_counts`."""
        lines = [line.rstrip() for line in text.removeprefix("\ufeff").splitlines()]
        if not todo_counts:
            lines = [line for line in lines if not PLACEHOLDER.fullmatch(line)]
        if name == "LICENSE":
            return MIT_CONDITION in text and not any(HOLDER_LINE.fullmatch(line) for line in lines)
        if self.labels:
            return not any(line.startswith(f"- {label}: ") for line in lines for label in self.labels)
        return not any(TEXT.match(line) for line in description_lines(name, lines))


def command(name: str, *labels: str) -> Fact:
    return Fact(f"{name}_command", f"--{name}", f"{labels[0].lower()} command", f"{labels[0]} command?", ("AGENTS.md",),
                f"- {labels[0]}: `<command>`, or none", labels, none="says there is none")


DESCRIPTION = Fact("description", "--description", "description", "One-line description of the project?",
                   ("AGENTS.md", "README.md"),
                   "text under '## Project' in AGENTS.md, and between the '# ' title and the first '## ' in README.md")
LICENSE = Fact("license", "--license", "license", "License?", (), "", choices=tuple(LICENSES.items()))
COPYRIGHT_HOLDER = Fact("copyright_holder", "--copyright-holder", "copyright holder",
                        "Copyright holder for the MIT license?", ("LICENSE",), "Copyright (c) <holder>")
COMMANDS = [command("build", "Build"), command("test", "Test"), command("run", "Run"), command("lint", *LINT_LABELS)]
COMMITS = Fact("commits", "--commits", "who makes commits",
               "Who makes commits? user: the user makes every commit; agent: the agent commits its own work; "
               "or a rule in your own words.",
               ("AGENTS.md",), "- Commits: <who makes them>", ("Commits",))
FORMAL_AREAS = Fact("formal_areas", "--formal-areas", "areas that always need extra care",
                    "Which areas always need extra care (formal tier), for example payments or data migrations?",
                    ("AGENTS.md",), "- Always formal tier: <areas>, or none", ("Always formal tier",),
                    none="means no area does")

FACTS = [DESCRIPTION, LICENSE, COPYRIGHT_HOLDER, *COMMANDS, COMMITS, FORMAL_AREAS]
LANGUAGES_OPTION = "--language"


# Finding facts in the files


def description_lines(name: str, lines: list[str]) -> Iterator[str]:
    """The lines where the description belongs, without the template's own."""
    inside = False
    for line in lines:
        if not inside:
            inside = line == "## Project" if name == "AGENTS.md" else line.startswith("# ")
        elif line.startswith("## "):
            return
        elif line != AGENTS_LINK and not (name == "AGENTS.md" and re.fullmatch(r"Name: `[^`]+`", line)):
            yield line


def placeholders(text: str) -> Iterator[tuple[int, str]]:
    """Line number and text of every TODO placeholder, including those of the v0.1.0 template."""
    for number, line in enumerate(text.removeprefix("\ufeff").splitlines(), 1):
        if PLACEHOLDER.fullmatch(line.rstrip()):
            yield number, line.rstrip()


# Reading answers


def parse_text(fact: Fact, answer: str, todo: bool = True) -> str:
    """The answer in its recorded form. Raises ValueError with the reason when it is not one."""
    given, answer = answer, answer.strip()
    if fact in COMMANDS and answer.endswith("\\") and not given.endswith("\\"):
        raise ValueError("the command ends in an escaped space; put quotes around that argument instead")
    if not answer:
        raise ValueError("an answer is required" + (" (or skip, or todo)" if todo else " (or skip)"))
    if any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in answer):
        raise ValueError("use a single line without control characters")
    word = answer.strip("`").lower()
    if word == TODO and not todo:
        raise ValueError("adopt writes no TODO placeholders; use skip, and the report lists the item")
    if word in (SKIP, TODO) or (word == NONE and fact.none):
        return word
    if fact is COMMITS and word in ("user", "me", "agent"):
        return "user" if word == "me" else word
    if not TEXT.match(answer):
        raise ValueError("this has no visible text")
    if fact is DESCRIPTION and BLOCK_START.match(answer):
        raise ValueError("start with plain text, not with a heading, a code block, or HTML")
    if fact is DESCRIPTION and (answer.startswith(tuple(f"- {label}: " for label in LABELS))
                                or not any(description_lines("AGENTS.md", ["## Project", answer]))):
        raise ValueError("this reads as another line of AGENTS.md; describe the project in plain text")
    if fact is COPYRIGHT_HOLDER and fact.missing("LICENSE", f"Copyright (c) {answer}\n{MIT_CONDITION}"):
        raise ValueError("give a name, not only a year")
    if PLACEHOLDER.fullmatch(answer.strip("`")):
        raise ValueError("this reads as a TODO placeholder; answer todo to get one")
    if fact in COMMANDS and re.fullmatch(r"(`+)[^`]+\1", answer):
        raise ValueError("leave out the backticks around the command; for a command substitution, use $(...)")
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
