"""Break one line on purpose and check that a test notices. The file is always restored.

uv run python .claude/skills/verify-story/break_rule.py FILE "old text" "new text" [pytest options]
"""

import subprocess  # noqa: S404
import sys
from pathlib import Path


def main() -> int:
    file, old, new, *options = sys.argv[1:]
    path = Path(file)
    original = path.read_bytes()
    text = original.decode("utf-8")
    if text.count(old) != 1:
        print(f"The old text must occur exactly once, not {text.count(old)} times: {old!r}")
        return 2
    try:
        path.write_bytes(text.replace(old, new).encode("utf-8"))
        command = [sys.executable, "-m", "pytest", "-x", "-q", "--no-header", *options]
        result = subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603
    finally:
        path.write_bytes(original)
    failed = [line for line in result.stdout.splitlines() if line.startswith("FAILED")]
    print(f"{old!r} -> {new!r}")
    if result.returncode == 1 and failed:
        print("  NOTICED by " + failed[0].removeprefix("FAILED ")[:150])
        return 0
    if result.returncode == 0:
        print("  NOT NOTICED: every test still passes. A test is missing.")
    else:
        print("  UNCLEAR: pytest did not run normally.\n" + result.stdout[-1500:])
    return 1


if __name__ == "__main__":
    sys.exit(main())
