"""Install the /implement command and its reviewer agents from omp/ into the user's OMP settings.

Run from anywhere: uv run python scripts/install_omp.py

Each file replaces the installed copy of the same name. `--dest` names another OMP agent directory.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "omp"
FILES = ["commands/implement.md", "agents/loop-reviewer-claude.md", "agents/loop-reviewer-gpt.md"]


def install(dest: Path) -> None:
    for name in FILES:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, target)
        print(f"Installed {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Install /implement and its reviewer agents for OMP.")
    parser.add_argument("--dest", type=Path, default=Path.home() / ".omp" / "agent",
                        help="OMP agent directory (default: ~/.omp/agent)")
    install(parser.parse_args().dest)
