"""Render the template with Copier and check the generated project."""

import configparser
import os
import re
import shutil
import socket
from pathlib import Path

import copier
import pytest
import yaml

from newproj import facts

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template"
COPIER_YML = ROOT / "copier.yml"
SPEC = ROOT / "docs" / "spec.md"
ERRATA = ROOT / "docs" / "ERRATA.md"
SNIPPETS = TEMPLATE / "_includes" / "gitignore"
NEUTRAL = ".agents/skills/handoff/neutral"

SKILLS = ["resume", "handoff", "bootstrap", "start-task", "review", "accept"]
USER_SKILLS = ["bootstrap", "start-task", "review", "accept"]

# Spec section 7, adjusted by ERRATA E-011, E-012, E-016, E-018, E-020, plus state.py (D-002).
# LICENSE is added when chosen.
LAYOUT = {
    "AGENTS.md",
    "CLAUDE.md",
    "TASK.md",
    "HANDOFF.md",
    "README.md",
    ".copier-answers.yml",
    ".env.example",
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    ".githooks/commit-msg",
    "docs/AGENT_PROTOCOL.md",
    "docs/PROMPTS.md",
    "docs/DECISIONS.md",
    f"{NEUTRAL}/TASK.md",
    f"{NEUTRAL}/HANDOFF.md",
    *(f".agents/skills/{name}/SKILL.md" for name in SKILLS),
    ".agents/skills/resume/scripts/state.py",
    ".agents/skills/start-task/references/interview.md",
    ".agents/skills/bootstrap/references/DECISIONS.md",
    *(f".agents/skills/{name}/agents/openai.yaml" for name in USER_SKILLS),
    *(f".claude/skills/{name}/SKILL.md" for name in SKILLS),
}

# Language answer to the .gitignore section headings it adds.
LANGUAGE_SECTIONS = {
    "python": ["# Python"],
    "js-ts": ["# Node"],
    "c-cpp": ["# C", "# C++"],
    "java": ["# Java"],
    "go": ["# Go"],
    "rust": ["# Rust"],
    "other": [],
}

# The Python starter (ERRATA E-028).
STARTER_FILES = {"pyproject.toml", "src/demo_starter/__init__.py", "tests/test_main.py"}
STARTER_OWNED = {"/pyproject.toml", "/src", "/tests"}

RENDERS = {
    "defaults": {"project_name": "demo"},
    "all-mit": {
        "project_name": "demo-all",
        "description": "A project that uses every language.",
        "languages": list(LANGUAGE_SECTIONS),
        "license": "MIT",
        "copyright_holder": "Test Holder",
    },
    "apache": {
        "project_name": "demo-apache",
        "description": "An Apache-licensed project.",
        "languages": ["python"],
        "license": "Apache-2.0",
        "build_command": "todo",
        "test_command": "make test",
        "commits": "user",
    },
    "starter": {
        "project_name": "demo-starter",
        "description": 'A "quoted" \\ project.',
        "languages": ["python"],
        "license": "MIT",
        "copyright_holder": "Test Holder",
        "starter": True,
        "commits": "agent",
        "formal_areas": "payments",
    },
}

AGENTS_HEADINGS = [
    "## Project",
    "## Agent protocol",
    "## Commands",
    "## Environment",
    "## Conventions",
    "## Project-specific rules",
    "## Where to find more",
]
STABLE_INSTRUCTION = "At the start of every session, read and follow `docs/AGENT_PROTOCOL.md`."
TEMPLATE_MANAGED_RULE = (
    "- Template-managed files (`docs/AGENT_PROTOCOL.md`, `docs/PROMPTS.md`, `.githooks/`, and the skills under"
    " `.agents/skills/` and `.claude/skills/` other than `project-*` skills) change only through template"
    " updates: never edit them by hand, and exclude them from formatters and linters."
)
RULES = [
    "- Never commit secrets or credentials.",
    '- Never add Co-Authored-By trailers, "Generated with" footers, or other AI attribution'
    " to commits or pull requests.",
]
ENV_LINES = [".env", ".env.*", "!.env.example", "context.md"]
UPDATE_EXCLUDE = re.compile(r"\{% if _copier_operation == 'update'( or not starter)? %\}(.+)\{% endif %\}")


def render(dest: Path, data: dict[str, object]) -> Path:
    """Render the working tree into dest, with network access blocked."""
    # A plain copy, not a Git clone, so Copier renders the working tree as it is.
    src = dest.parent / f"{dest.name}-src"
    shutil.copytree(TEMPLATE, src / "template")
    shutil.copy2(COPIER_YML, src / "copier.yml")
    with pytest.MonkeyPatch.context() as mp:
        def no_network(*args: object, **kwargs: object) -> None:
            raise AssertionError("rendering tried to use the network")

        mp.setattr(socket.socket, "connect", no_network)
        mp.setattr(socket, "create_connection", no_network)
        copier.run_copy(str(src), dest, data=data, defaults=True, quiet=True)
    return dest


@pytest.fixture(scope="module")
def projects(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    base = tmp_path_factory.mktemp("render")
    return {name: render(base / name, data) for name, data in RENDERS.items()}


@pytest.fixture(params=list(RENDERS))
def case(request: pytest.FixtureRequest, projects: dict[str, Path]) -> tuple[dict[str, object], Path]:
    return RENDERS[request.param], projects[request.param]


def rendered_files(project: Path) -> set[str]:
    return {p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file()}


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def copier_config() -> dict[str, object]:
    return yaml.safe_load(read(COPIER_YML))


# AC-1


def test_layout(case: tuple[dict[str, object], Path]) -> None:
    data, project = case
    expected = set(LAYOUT)
    if data.get("license", "none") != "none":
        expected.add("LICENSE")
    if data.get("starter"):
        expected |= STARTER_FILES
    files = rendered_files(project)
    assert files == expected
    assert not any("delegate" in f for f in files)


# AC-2


def test_neutral_files_rendered(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    for name in ["TASK.md", "HANDOFF.md"]:
        assert (project / name).read_bytes() == (project / NEUTRAL / name).read_bytes()
        assert (project / name).read_bytes() == (TEMPLATE / NEUTRAL / name).read_bytes()


def test_rendered_start_task(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    base = Path(".agents/skills/start-task")
    source = read(project / base / "SKILL.md")
    canonical_frontmatter = source.split("---\n", 2)[1]
    fields = yaml.safe_load(canonical_frontmatter)
    assert fields["name"] == "start-task"
    assert fields["description"]
    assert fields["disable-model-invocation"] is True
    assert source == read(TEMPLATE / base / "SKILL.md")
    pointer = read(project / ".claude/skills/start-task/SKILL.md")
    assert pointer.split("---\n", 2)[1] == canonical_frontmatter
    assert "Read and follow `.agents/skills/start-task/SKILL.md`." in pointer
    policy = yaml.safe_load(read(project / base / "agents/openai.yaml"))
    assert policy["policy"]["allow_implicit_invocation"] is False
    assert read(project / base / "references/interview.md") == read(TEMPLATE / base / "references/interview.md")
    handoff = Path(".agents/skills/handoff/SKILL.md")
    assert read(project / handoff) == read(TEMPLATE / handoff)


def test_neutral_text_has_one_home() -> None:
    texts = {name: read(TEMPLATE / NEUTRAL / name) for name in ["TASK.md", "HANDOFF.md"]}
    for path in TEMPLATE.rglob("*"):
        if not path.is_file() or path.parent == TEMPLATE / NEUTRAL:
            continue
        content = read(path)
        for name, text in texts.items():
            assert text not in content, f"{path} duplicates neutral {name}"
    for name in texts:
        assert not (TEMPLATE / name).exists()
        assert f"{NEUTRAL}/{name}" in read(TEMPLATE / f"{name}.jinja")


# AC-3


def test_agents_md(case: tuple[dict[str, object], Path]) -> None:
    data, project = case
    text = read(project / "AGENTS.md")
    lines = text.splitlines()
    assert len(lines) <= 150
    assert [line for line in lines if line.startswith("## ")] == AGENTS_HEADINGS
    assert lines[0] == f"# {data['project_name']}"
    assert f"`{data['project_name']}`" in text
    if data.get("description"):
        assert data["description"] in lines
    assert STABLE_INSTRUCTION in lines
    for rule in RULES:
        assert rule in lines
    # E-024 (e): a formatter run in a generated project rewrote the template's state.py.
    assert TEMPLATE_MANAGED_RULE in lines


# AC-4


def test_claude_md(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    assert read(project / "CLAUDE.md") == "@AGENTS.md\n@docs/AGENT_PROTOCOL.md\n"


# AC-5


def test_decisions_md(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    text = read(project / "docs" / "DECISIONS.md")
    assert text.startswith("# Decisions\n\n<!--\n")
    assert text.endswith("-->\n")
    for word in ["Proposed", "Accepted", "Superseded", "### Supersedes"]:
        assert word in text
    assert not re.search(r"^## ", text, re.MULTILINE), "contains an entry"


# AC-6


def test_gitattributes(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    lines = read(project / ".gitattributes").splitlines()
    assert "* text=auto eol=lf" in lines
    for ext in ["png", "jpg", "gif", "ico", "pdf", "zip", "gz"]:
        assert f"*.{ext} binary" in lines


def test_editorconfig(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    config = configparser.ConfigParser()
    config.read_string(read(project / ".editorconfig").replace("root = true\n", "", 1))
    every = config["*"]
    assert every["charset"] == "utf-8"
    assert every["end_of_line"] == "lf"
    assert every["insert_final_newline"] == "true"
    assert every["trim_trailing_whitespace"] == "true"
    assert every["indent_style"] == "space"
    assert every["indent_size"] == "4"
    assert config["*.md"]["trim_trailing_whitespace"] == "false"
    assert config["*.{json,yml,yaml,toml,js,ts}"]["indent_size"] == "2"


def test_gitignore(case: tuple[dict[str, object], Path]) -> None:
    data, project = case
    lines = read(project / ".gitignore").splitlines()
    for heading in ["# macOS", "# Windows", "# VS Code"]:
        assert heading in lines
    # The environment rules come last, together, so no language rule overrides them.
    assert lines[-len(ENV_LINES) :] == ENV_LINES
    selected = data.get("languages", [])
    for language, headings in LANGUAGE_SECTIONS.items():
        for heading in headings:
            assert (heading in lines) == (language in selected), heading


def test_gitignore_icon_rule(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    lines = read(project / ".gitignore").splitlines()
    macos = lines[lines.index("# macOS") : lines.index("# Windows")]
    rule = macos.index("Icon?")
    assert macos[rule - 1].startswith("#") and "carriage return" in " ".join(macos[rule - 3 : rule])


def test_commit_msg_hook(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    hook = project / ".githooks" / "commit-msg"
    assert read(hook).startswith("#!/bin/sh\n")
    if os.name != "nt":
        assert os.access(hook, os.X_OK)
    config = copier_config()
    assert ".githooks/commit-msg" not in config["_skip_if_exists"]
    assert "## E-016:" in read(ERRATA)


def test_answers_file_ends_with_one_newline(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    data = (project / ".copier-answers.yml").read_bytes()
    assert data.endswith(b"\n") and not data.endswith(b"\n\n")


def test_gitignore_snippets_are_vendored() -> None:
    names = {"Python", "Node", "C", "C++", "Java", "Go", "Rust", "macOS", "Windows", "VisualStudioCode"}
    assert {p.stem for p in SNIPPETS.glob("*.gitignore")} == names
    source = re.compile(r"# Vendored from https://github\.com/github/gitignore/blob/[0-9a-f]{40}/\S+\.gitignore")
    for path in SNIPPETS.glob("*.gitignore"):
        assert source.fullmatch(read(path).splitlines()[0]), path


def test_env_example(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    lines = read(project / ".env.example").splitlines()
    assert lines and all(line.startswith("#") for line in lines)


def test_readme(case: tuple[dict[str, object], Path]) -> None:
    data, project = case
    text = read(project / "README.md")
    assert text.startswith(f"# {data['project_name']}\n")
    if data.get("description"):
        assert data["description"] in text.splitlines()
    assert "AGENTS.md" in text
    assert "\n\n\n" not in text


# AC-7


def test_license(case: tuple[dict[str, object], Path]) -> None:
    data, project = case
    license_file = project / "LICENSE"
    answers = yaml.safe_load(read(project / ".copier-answers.yml"))
    choice = data.get("license", "none")
    if choice == "none":
        assert not license_file.exists()
    elif choice == "MIT":
        lines = read(license_file).splitlines()
        assert lines[0] == "MIT License"
        assert lines[2] == f"Copyright (c) {data['copyright_holder']}"
        assert "Permission is hereby granted, free of charge, to any person obtaining a copy" in lines
    else:
        text = read(license_file)
        assert text == read(TEMPLATE / "_includes" / "licenses" / "Apache-2.0.txt")
        assert text.splitlines()[1].strip() == "Apache License"
        assert "Version 2.0, January 2004" in text
        assert "END OF TERMS AND CONDITIONS" in text
    assert ("copyright_holder" in answers) == (choice == "MIT")


def test_copyright_holder_question() -> None:
    question = copier_config()["copyright_holder"]
    assert question["type"] == "str"
    assert question["when"] == "{{ license == 'MIT' }}"
    assert "default" not in question
    assert "## E-015:" in read(ERRATA)


@pytest.mark.parametrize("holder", ["", "   "])
def test_copyright_holder_required(holder: str, tmp_path: Path) -> None:
    data = {"project_name": "demo", "license": "MIT", "copyright_holder": holder}
    with pytest.raises(ValueError, match="must not be empty"):
        render(tmp_path / "out", data)


# AC-8


def spec_project_owned() -> set[str]:
    """Project-owned concrete paths from the ownership table in spec section 8."""
    text = read(SPEC)
    section = text[text.index("## 8. File Ownership") : text.index("## 9. `AGENTS.md`")]
    paths = set()
    for match in re.finditer(r"^\| `([^`]+)` \| ([^|]+) \|", section, re.MULTILINE):
        path, ownership = match[1], match[2].strip()
        if ownership.startswith("Project") and "*" not in path:
            paths.add(path)
    return paths


def test_project_owned_lists(projects: dict[str, Path]) -> None:
    config = copier_config()
    rendered = rendered_files(projects["all-mit"])
    owned = sorted(spec_project_owned() & rendered)
    assert "AGENTS.md" in owned and ".env.example" in owned and "LICENSE" in owned
    owned += sorted(STARTER_OWNED)
    assert sorted(config["_skip_if_exists"]) == sorted(owned)
    conditional = [m[2] for entry in config["_exclude"] if (m := UPDATE_EXCLUDE.fullmatch(entry))]
    assert sorted(conditional) == sorted(owned)


# AC-9


def test_rendered_text_hygiene(case: tuple[dict[str, object], Path]) -> None:
    _, project = case
    for name in sorted(rendered_files(project)):
        data = (project / name).read_bytes()
        assert not data.startswith(b"\xef\xbb\xbf"), f"{name}: byte-order mark"
        text = data.decode("utf-8")
        assert "\r" not in text, f"{name}: CR"
        assert text.endswith("\n"), f"{name}: no final newline"
        assert "—" not in text, f"{name}: em dash"
        assert "–" not in text, f"{name}: en dash"


# E-028: skipped and TODO items

ANSWERS = {"description": "A demo.", "copyright_holder": "Ann", "build_command": "make", "test_command": "make test",
           "run_command": "make run", "lint_command": "make lint", "commits": "user", "formal_areas": "payments"}
COMBINATIONS = {
    "all answered": ANSWERS,
    "all skip": dict.fromkeys(ANSWERS, "skip"),
    "all todo": dict.fromkeys(ANSWERS, "todo"),
    **{f"only {key} todo": dict.fromkeys(ANSWERS, "skip") | {key: "todo"} for key in ANSWERS},
    **{f"only {key} skip": ANSWERS | {key: "skip"} for key in ANSWERS},
    "commands none": ANSWERS | {f"{name}_command": "none" for name in ["build", "test", "run", "lint"]},
    "no areas": ANSWERS | {"formal_areas": "none"},
}


@pytest.mark.parametrize("starter", [False, True])
@pytest.mark.parametrize("name", list(COMBINATIONS))
def test_placeholders_match_the_answers(name: str, starter: bool, tmp_path: Path) -> None:
    answers = COMBINATIONS[name]
    project = render(tmp_path / "out", {"project_name": "demo", "languages": ["python" if starter else "go"],
                                        "starter": starter, "license": "MIT", **answers})
    known = {fact.key: fact for fact in facts.FACTS}
    asked = {key: value for key, value in answers.items() if not (starter and key.endswith("_command"))}
    expected = sorted(file for key, value in asked.items() if value == "todo" for file in known[key].files)
    found = []
    for path in sorted(p for p in project.rglob("*") if p.is_file()):
        rel = path.relative_to(project).as_posix()
        text = read(path)
        if rel in set(LAYOUT) - {"AGENTS.md", "README.md"}:
            assert not list(facts.placeholders(text)), rel
            continue
        text = re.sub(r"(?m)^- Standard format, .*\n", "", text)  # it explains how to mark an open item
        found += [rel] * len(list(facts.placeholders(text)))
        assert text.count("TODO") == len(list(facts.placeholders(text))), rel
        assert "fill in" not in text.lower() and text.endswith("\n"), rel
        assert rel.endswith(".py") or "\n\n\n" not in text, rel
        for key, value in asked.items():
            if rel in known[key].files:
                missing = value in ("skip", "todo") or (key == "formal_areas" and value == "none")
                assert known[key].missing(rel, text) == missing, (rel, key)
    assert sorted(found) == expected


def test_answers_are_not_templates(tmp_path: Path) -> None:
    text = "Uses {{ project_name }} and {% raw %} literally."
    project = render(tmp_path / "out", {"project_name": "demo", "description": text, "test_command": "a `b` c"})
    assert text in read(project / "AGENTS.md").splitlines()
    assert "- Test: `` a `b` c ``" in read(project / "AGENTS.md").splitlines()


@pytest.mark.parametrize("answer, written", [
    ("make run", "`make run`"), ("`printf echo` hello", "`` `printf echo` hello ``"),
    ("echo `date`", "`` echo `date` ``"), ("echo '``'", "``` echo '``' ```"), ("none", "none"),
    ("printf '%s' '```'", "```` printf '%s' '```' ````"),
])
def test_commands_keep_their_backticks(answer: str, written: str, tmp_path: Path) -> None:
    project = render(tmp_path / "out", {"project_name": "demo", "run_command": answer})
    assert f"- Run: {written}" in read(project / "AGENTS.md").splitlines()


def test_choices_match_copier_yml() -> None:
    config = copier_config()
    for ours, question in ((facts.LANGUAGES, "languages"), (facts.LICENSES, "license")):
        assert {label: value for value, label in ours.items()} == \
            {str(label): value for label, value in config[question]["choices"].items()}
    assert {fact.key for fact in facts.FACTS} <= set(config)
