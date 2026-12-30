"""Compare lockfiles with their version in a Git commit, without the timestamps.

A lockfile entry is ``name/version#revision%timestamp``. The revision depends on the recipe only,
the timestamp on when the package was built, so it differs on every machine.
"""

import json
import subprocess
import sys


def requires(text: str) -> list[str]:
    return sorted(entry.split("%")[0] for entry in json.loads(text)["requires"])


def main(commit: str, paths: list[str]) -> int:
    stale = 0
    for path in paths:
        committed = subprocess.run(
            ["git", "show", f"{commit}:{path}"], check=True, capture_output=True, text=True
        ).stdout
        with open(path, encoding="utf-8") as file:
            current = requires(file.read())
        if requires(committed) != current:
            stale += 1
            print(f"{path} is stale: {requires(committed)} instead of {current}")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
