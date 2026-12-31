"""Select only test modules affected by a Git diff; fail safe to the full suite."""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from typing import Iterable


def select_test_files(
    changed_paths: Iterable[str],
    available_test_files: Iterable[str],
    force_full: bool = False,
) -> list[str] | None:
    """Return test filenames, or None when the complete suite is required."""
    if force_full:
        return None

    available = set(available_test_files)
    normalized = (path.replace("\\", "/") for path in changed_paths)
    changed = sorted({path[2:] if path.startswith("./") else path for path in normalized})
    if not changed:
        return None

    selected: set[str] = set()
    for path in changed:
        name = Path(path).name

        # The two maintained Central workflows have dedicated configuration tests.
        if path in {
            ".github/workflows/central-tests.yml",
            ".github/workflows/forecast-evaluation.yml",
        }:
            required = {"test_ci_test_selection.py", "test_forecast_workflow.py"}
            if not required.issubset(available):
                return None
            selected.update(required)
            continue

        # Unknown workflows and build/dependency changes can affect every module.
        if (
            path.startswith(".github/workflows/")
            or path.startswith("requirements")
            or path.startswith("Dockerfile")
            or path in {"pyproject.toml", "setup.cfg", "tox.ini", "pytest.ini"}
        ):
            return None

        # Documentation is not executable; ignore it when a PR also changes code.
        if path.endswith((".md", ".rst", ".adoc")):
            continue

        # The selector's own logic is validated by its dedicated unit module.
        if path == "ci_test_selection.py":
            if "test_ci_test_selection.py" not in available:
                return None
            selected.add("test_ci_test_selection.py")
            continue

        if path.startswith("tests/"):
            if not (name.startswith("test_") and name.endswith(".py")):
                return None
            if name not in available:
                return None
            selected.add(name)
            continue

        if path == "central/server.py":
            return None

        if path == "central/web/index.html":
            if "test_central_web.py" not in available:
                return None
            selected.add("test_central_web.py")
            continue

        if path.startswith("central/") and path.endswith(".py"):
            direct = f"test_{Path(path).stem}.py"
            if direct not in available:
                return None
            selected.add(direct)
            # API-level tests cover routing and persistence contracts that use
            # the changed market component.
            if "test_market_api.py" not in available:
                return None
            selected.add("test_market_api.py")
            if Path(path).stem in {"paper_trading", "forecast_evaluation", "forecast_journal"}:
                if "test_central_store.py" not in available:
                    return None
                selected.add("test_central_store.py")
            continue

        if path.startswith("local/") and path.endswith(".py"):
            required = {"test_mt5_bridge.py", "test_market_api.py"}
            if not required.issubset(available):
                return None
            selected.update(required)
            continue

        # Unknown code/config paths are deliberately conservative.
        if path.endswith((".py", ".toml", ".ini", ".cfg", ".yaml", ".yml", ".txt")):
            return None
        return None

    return sorted(selected) if selected else None


def changed_files(base: str, head: str) -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...{head}"],
        check=True,
        capture_output=True,
        text=True,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="")
    parser.add_argument("--head", default="")
    parser.add_argument("--force-full", action="store_true")
    args = parser.parse_args()

    if args.force_full or not args.base or not args.head or set(args.base) == {"0"}:
        print("FULL")
        return

    try:
        changed = changed_files(args.base, args.head)
    except (subprocess.CalledProcessError, OSError):
        print("FULL")
        return

    available = {path.name for path in Path("tests").glob("test_*.py")}
    selected = select_test_files(changed, available)
    if selected is None:
        print("FULL")
    else:
        print("\n".join(selected))


if __name__ == "__main__":
    main()
