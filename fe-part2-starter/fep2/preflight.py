"""Checks for the things that differ between your machine and the grader.

Shared by your local `run_local.py` and by the grader. Each function returns a list of problems;
an empty list means ready to submit.
"""

from __future__ import annotations

import ast
import importlib.metadata
import os
import re
import sys

#: Beyond the standard library, the grading container has what requirements.txt installs
#: (and what those packages install), this package, and the files you upload.
ALLOWED_IMPORTS = {"numpy", "torch", "stable_baselines3", "gymnasium", __package__, "submission"}

#: The sections CITATIONS.md must fill in.
CITATION_SECTIONS = ("AI tool use", "Collaboration", "Other sources")


def _local_modules(directory: str) -> set:
    """Modules you upload next to submission.py (name.py files and folders)."""
    names = set()
    for entry in os.listdir(directory or "."):
        if entry.endswith(".py"):
            names.add(entry[:-3])
        elif os.path.isdir(os.path.join(directory, entry)) and not entry.startswith("."):
            names.add(entry)
    return names


def check_imports(submission_path: str) -> list[str]:
    """Imports in submission.py that the grading container cannot satisfy.

    Read from the source rather than by importing it, so an import that happens to work on your
    machine is still caught."""
    if not os.path.isfile(submission_path):
        return [f"no submission.py at {submission_path}"]
    try:
        with open(submission_path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
    except SyntaxError as exc:
        return [f"submission.py has a syntax error: {exc}"]
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imported.add(node.module.split(".")[0])
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    allowed = ALLOWED_IMPORTS | _local_modules(os.path.dirname(submission_path))
    return [f"submission.py imports {name!r}, which the grading container does not have. It installs "
            f"only requirements.txt and runs offline, so this import fails there even though it works "
            f"here. (Modules you upload next to submission.py are fine.)"
            for name in sorted(imported - allowed - stdlib)]


#: Calls that set a random seed.
SEEDING_CALLS = {"seed", "manual_seed", "manual_seed_all", "default_rng", "RandomState", "SeedSequence",
                 "PCG64", "Generator", "set_rng_state"}


def _constant(node) -> bool:
    """True if `node` is built only from literals (so it ignores the seed you are given)."""
    return all(isinstance(n, (ast.Constant, ast.BinOp, ast.UnaryOp, ast.operator, ast.unaryop,
                              ast.Tuple, ast.List, ast.Load)) for n in ast.walk(node))


def check_seeding(submission_path: str) -> list[str]:
    """Random seeds set from constants: the grader gives your agent its seed, and seeding on your
    own would let a resubmission draw different luck. Seeding from the given `seed` is fine."""
    if not os.path.isfile(submission_path):
        return []
    try:
        with open(submission_path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
    except SyntaxError:
        return []
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
            args = list(node.args) + [k.value for k in node.keywords]
            if name in SEEDING_CALLS and args and all(_constant(a) for a in args):
                problems.append(f"submission.py line {node.lineno}: {name}(...) sets a seed from a "
                                f"constant. Seed only from the `seed` your agent is given.")
    return problems


def check_versions(requirements_path: str) -> list[str]:
    """Installed packages that differ from the pins the grader is built from."""
    if not os.path.isfile(requirements_path):
        return ["requirements.txt is missing; it came with the starter code"]
    problems = []
    with open(requirements_path) as fh:
        for line in fh:
            line = line.split("#")[0].strip()
            if "==" not in line:
                continue
            package, wanted = (s.strip() for s in line.split("=="))
            try:
                have = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                problems.append(f"{package} is not installed; run "
                                f"`python3 -m pip install -r requirements.txt`")
                continue
            if have != wanted:
                problems.append(f"{package} {have} is installed and the grader uses "
                                f"{wanted}; run `python3 -m pip install -r "
                                f"requirements.txt` so results here match the grader")
    return problems


def check_citations(citations_path: str) -> list[str]:
    """CITATIONS.md must exist and answer each of its sections."""
    if not os.path.isfile(citations_path):
        return ["CITATIONS.md is missing; submit it alongside submission.py"]
    with open(citations_path, encoding="utf-8", errors="replace") as fh:
        text = re.sub(r"<!--.*?-->", "", fh.read(), flags=re.S)

    sections, current = {}, None
    for line in text.splitlines():
        heading = re.match(r"^#+\s*(.*?)\s*$", line)
        if heading:
            current = heading.group(1)
            sections[current] = []
        elif current is not None and line.strip():
            sections[current].append(line.strip())

    problems = []
    for name in CITATION_SECTIONS:
        body = sections.get(name)
        if body is None:
            problems.append(f"CITATIONS.md has no '## {name}' section")
        elif not body or any("TODO" in line for line in body):
            problems.append(f"CITATIONS.md: fill in '{name}' (write None if it "
                            f"does not apply)")
    return problems


#: Files you may upload next to submission.py (for example, trained weights), in total.
MAX_UPLOAD_MB = 50


def check_size(directory: str) -> list[str]:
    """Everything submitted together must stay under MAX_UPLOAD_MB."""
    total = 0
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "fep2")]
        for f in files:
            if f in ("run_local.py", "requirements.txt") or f.endswith(".html"):
                continue
            total += os.path.getsize(os.path.join(root, f))
    mb = total / 2 ** 20
    return [f"your files add up to {mb:.0f} MB; the limit is {MAX_UPLOAD_MB} MB"] if mb > MAX_UPLOAD_MB else []


def preflight(directory: str = ".") -> list[str]:
    """Every check above, run against the files in `directory`."""
    return (check_imports(os.path.join(directory, "submission.py"))
            + check_size(directory)
            + check_seeding(os.path.join(directory, "submission.py"))
            + check_versions(os.path.join(directory, "requirements.txt"))
            + check_citations(os.path.join(directory, "CITATIONS.md")))
