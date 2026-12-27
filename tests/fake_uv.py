"""A stand-in for uv, put on PATH by the tests. `uv lock` writes a marker file, or fails with FAKE_UV_MODE=fail."""

import os
import sys
from pathlib import Path


def main(args: list[str]) -> int:
    if args == ["--version"]:
        print("uv 0.0.0 (fake)")
        return 0
    if args == ["lock"]:
        if os.environ.get("FAKE_UV_MODE") == "fail":
            print("error: could not resolve (fake failure)", file=sys.stderr)
            return 2
        Path("uv.lock").write_bytes(b"version = 1\n")
        return 0
    print(f"fake uv: unsupported arguments {args}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
