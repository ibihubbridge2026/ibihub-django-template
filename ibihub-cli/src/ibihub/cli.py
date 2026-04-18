"""
Ibihub CLI — ``ibihub startproject`` copies the Django enterprise template (stdlib only).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

from ibihub import template_extras

MARKER = Path("backend") / "manage.py"
ENV_TEMPLATE_ROOT = "IBIHUB_TEMPLATE_ROOT"


def _installed_version() -> str:
    """Version string for ``--version`` (distribution metadata when installed)."""
    try:
        from importlib.metadata import PackageNotFoundError, version

        return version("ibihub-cli")
    except PackageNotFoundError:
        from ibihub import __version__

        return __version__


def _run_one_line(cmd: list[str], *, timeout: float = 8.0) -> tuple[bool, str]:
    """Run a command; return (ok, first line of stdout or error hint)."""
    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except OSError as exc:
        return False, str(exc)
    except subprocess.TimeoutExpired:
        return False, "timed out"
    out = (completed.stdout or "").strip()
    err = (completed.stderr or "").strip()
    if completed.returncode != 0:
        hint = err or out or f"exit code {completed.returncode}"
        return False, hint
    first = out.splitlines()[0] if out else "(no output)"
    return True, first


def _run_doctor(_args: argparse.Namespace) -> None:
    """Print a short report on Python, pip, Docker, and Git."""
    print("Ibihub Bridge CLI — environment check")
    print("=" * 44)

    print("\nPython")
    vi = sys.version_info
    print(f"  Version: {vi.major}.{vi.minor}.{vi.micro}")
    print(f"  Executable: {sys.executable}")

    print("\npip")
    pip_ok, pip_detail = _run_one_line([sys.executable, "-m", "pip", "--version"])
    if pip_ok:
        print(f"  Status: OK — {pip_detail}")
    else:
        print("  Status: not available for this interpreter.")
        print(f"  Detail: {pip_detail}")

    print("\nDocker")
    docker_bin = shutil.which("docker")
    docker_ok = False
    if not docker_bin:
        print("  Status: not found on PATH.")
        print("  Note: optional; install Docker Desktop or Engine to use `startproject --docker`.")
    else:
        d_ok, d_detail = _run_one_line([docker_bin, "--version"])
        docker_ok = d_ok
        if d_ok:
            print(f"  Status: OK — {d_detail}")
            print(f"  Program: {docker_bin}")
        else:
            print("  Status: found, but `docker --version` failed.")
            print(f"  Detail: {d_detail}")

    print("\nGit")
    git_bin = shutil.which("git")
    git_ok = False
    if not git_bin:
        print("  Status: not found on PATH.")
        print("  Note: optional; install Git to initialize repos after scaffolding.")
    else:
        g_ok, g_detail = _run_one_line([git_bin, "--version"])
        git_ok = g_ok
        if g_ok:
            print(f"  Status: OK — {g_detail}")
            print(f"  Program: {git_bin}")
        else:
            print("  Status: found, but `git --version` failed.")
            print(f"  Detail: {g_detail}")

    ready = sum(bool(x) for x in (True, pip_ok, docker_ok, git_ok))
    print("\n" + "-" * 44)
    print(f"Summary: {ready}/4 checks OK (Python always; pip expected; Docker/Git optional).")
    if not pip_ok:
        print("Next step: install pip for this Python (see https://pip.pypa.io/en/stable/installation/).")


def _find_template_root() -> Path:
    """Return the directory that contains ``backend/manage.py`` (the template root)."""
    override = os.environ.get(ENV_TEMPLATE_ROOT)
    if override:
        root = Path(override).expanduser().resolve()
        if (root / MARKER).is_file():
            return root
        sys.exit(
            f"{ENV_TEMPLATE_ROOT} is set to {root} but {MARKER} was not found there.",
        )

    here = Path(__file__).resolve().parent
    for base in (here, *here.parents):
        if (base / MARKER).is_file():
            return base

    sys.exit(
        "Could not locate the Django enterprise template (missing backend/manage.py).\n"
        f"Install this package in editable mode from the template repository, or set "
        f"{ENV_TEMPLATE_ROOT} to the template repository root.",
    )


def _validate_project_name(name: str) -> str:
    """Ensure ``project_name`` is a single safe path segment."""
    if not name or name in (".", ".."):
        sys.exit("project_name must be a non-empty single path segment.")
    if "/" in name or "\\" in name or name.strip() != name:
        sys.exit("project_name must not contain path separators or surrounding spaces.")
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    if not all(ch in allowed for ch in name):
        sys.exit(
            "project_name may only contain letters, digits, hyphen, and underscore.",
        )
    return name


def _ignore_for_copy(_src: str, names: list[str]) -> set[str]:
    """Names to exclude when cloning the template (secrets, VCS, local tooling)."""
    skip = {
        ".git",
        ".env",
        "__pycache__",
        "venv",
        ".venv",
        "staticfiles",
        "media",
        ".pip-audit-cache",
        "node_modules",
        ".eggs",
        "ibihub-cli",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "db.sqlite3",
    }
    ignored: set[str] = set()
    for n in names:
        if n in skip:
            ignored.add(n)
        elif n.endswith((".pyc", ".pyo")):
            ignored.add(n)
        elif n.endswith(".egg-info"):
            ignored.add(n)
    return ignored


def _annotate_readme(destination: Path, project_name: str) -> None:
    """Insert project metadata at the top of the generated README.md."""
    readme = destination / "README.md"
    if not readme.is_file():
        return
    text = readme.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not lines:
        return
    ts = datetime.now(timezone.utc).isoformat()
    block = (
        "\n"
        "## From Ibihub Bridge CLI\n"
        "\n"
        f"- **Project name:** `{project_name}`\n"
        f"- **Generation timestamp:** {ts}\n"
        "- **Generated by:** Ibihub Bridge CLI\n"
    )
    readme.write_text(lines[0] + block + "".join(lines[1:]), encoding="utf-8")


def _run_startproject(args: argparse.Namespace) -> None:
    name = _validate_project_name(args.project_name)
    template_root = _find_template_root().resolve()
    destination = (Path.cwd() / name).resolve()

    if destination.exists():
        sys.exit(
            f"Refusing to overwrite: folder already exists ({destination}). "
            "Choose another project_name or remove that folder first.",
        )

    shutil.copytree(
        template_root,
        destination,
        ignore=_ignore_for_copy,
        dirs_exist_ok=False,
    )

    extra_paths = template_extras.apply_template_extras(
        destination,
        docker=args.docker,
        postgres=args.postgres,
        jwt=args.jwt,
    )

    _annotate_readme(destination, name)

    print(f"Success: created Django enterprise project «{name}» at {destination}")
    if extra_paths:
        print("\nOptional features enabled:")
        for rel in extra_paths:
            print(f"  + {rel}")
    print("\nSuggested next steps:")
    print(f"  cd {name}/backend")
    print(
        "  python -m venv venv && source venv/bin/activate  # Windows: venv\\Scripts\\activate",
    )
    print("  pip install -r requirements/dev.txt")
    print("  cp .env.example .env   # optional")
    print("  python manage.py migrate")
    print("  cd .. && git init     # optional; .git was not copied from the template")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ibihub",
        description="Ibihub Bridge — tools for the Django enterprise template.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {_installed_version()}",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    doc = sub.add_parser(
        "doctor",
        help="Print diagnostics for Python, pip, Docker, and Git on this machine.",
    )
    doc.set_defaults(handler=_run_doctor)

    start = sub.add_parser(
        "startproject",
        help="Copy the enterprise template into a new directory under the current path.",
    )
    start.add_argument(
        "project_name",
        metavar="PROJECT_NAME",
        help="New folder name (letters, digits, hyphen, underscore only).",
    )
    start.add_argument(
        "--docker",
        action="store_true",
        help="Add Dockerfile, .dockerignore, docker-compose.yml, and DOCKER.md.",
    )
    start.add_argument(
        "--postgres",
        action="store_true",
        help="With --docker: Postgres service + driver in image. "
        "Without --docker: local-only compose under infrastructure/.",
    )
    start.add_argument(
        "--jwt",
        action="store_true",
        help="Add docs/JWT_FEATURES.md (JWT API reference for this template).",
    )
    start.set_defaults(handler=_run_startproject)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)
    handler: Callable[[argparse.Namespace], None] | None = getattr(args, "handler", None)
    if handler is None:
        parser.error("No command handler (internal error).")
    handler(args)


if __name__ == "__main__":
    main()
