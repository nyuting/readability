#!/usr/bin/env python3
"""Enforce the conventions of Python code that ruff and mypy cannot express.

This docstring is the one list of its checks; ``check_text.py`` beside it holds the checks
for Markdown and text. ``rules/code.md`` and ``rules/python.md`` hold the judgement calls
around them.

Two checks run in every repo:

comments       Python comments carry no hash banners and no ``Inputs:``/``Outputs:``
               blocks; parameters and returns belong in the docstring.
module-length  A tracked Python module outside ``tests/`` warns past 500 lines and fails
               past 800 (``length-paths``, ``warn-lines``, ``max-lines``).

The rest run only when ``checks`` names them. All but ``toml-config`` read ``package``,
the import package's folder (``src/mypkg``), and apply only inside it:

toml-config     Configuration lives in ``pyproject.toml``: no ``setup.cfg``,
                ``requirements.txt`` or a tool's own config file at the root.
package-layout  The import package holds Python and package data only
                (``allowed-suffixes``).
constants       A constant is defined once, in ``[code.constants] module``: no other file binds
                its name (read from that module's ``__all__``) or writes a ``literals`` value.
unit-suffix     A parameter whose first word is a physical quantity ends in its unit:
                ``range`` and ``gain_tx`` fail, ``range_m`` and ``gain_tx_dbi`` pass
                (``bare-names`` and ``suffixes`` add to the built-in tables).
broadcast       ``np.tile``/``np.repeat`` carry ``# broadcast-exempt: <reason>``.
no-io           The package does no I/O, logging or timing: no ``print``, ``open``,
                ``Path.write_*``, ``logging`` or ``time`` clocks, outside ``[code.no-io] allowed``.
errstate        ``np.errstate`` carries ``# errstate-exempt: <reason>``; ``np.seterr`` always fails.
page-named      A public module's docstring names its guide page (``[code.page-named] pattern``), or
                ``[code.page-named] planned`` lists it with the guide page planned for it. A listed
                module that names its guide page, or no longer exists, fails, so the list only
                shrinks.

The configuration is ``[tool.readability.code]`` in ``pyproject.toml``, or ``[code]`` in a
``readability.toml`` at the repo root; ``templates/readability.toml`` shows every key. Each
failure prints the check, the fix and this docstring as where it is documented. A warning
(module-length between the two limits) is printed and does not block.

Standard library only, so it runs under any Python 3.11 with no environment.

Usage
-----
    readability-code                     # every tracked file
    readability-code --staged            # staged files only (a pre-commit hook)
    readability-code --config FILE       # read [code] from FILE, not the repo's own
    readability-code --measure FILE ...  # where a module's lines go; never fails
"""

from __future__ import annotations

import ast
import io
import re
import subprocess
import sys
import tokenize
import tomllib
from pathlib import Path
from typing import NamedTuple

from readability_checks.config import Settings, in_package, read_table, settings_from

RULES_DOC = "readability-code --help, or the docstring of readability_checks/check_code.py"


def repo_root() -> Path:
    """The top of the git repository the current directory is in."""
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
    ).stdout.strip()
    return Path(out) if out else Path.cwd()


REPO = repo_root()


class Problem(NamedTuple):
    """One convention violation, with the check that caught it and the fix."""

    path: Path
    line: int
    rule: str
    message: str
    fix: str
    blocking: bool = True

    def render(self) -> str:
        loc = f"{self.path}:{self.line}" if self.line else str(self.path)
        return (
            f"  • {loc}\n"
            f"      [{self.rule}] {self.message}\n"
            f"      fix: {self.fix}\n"
            f"      see: {RULES_DOC}"
        )


def is_justified(lineno: int, lines: list[str], pattern: re.Pattern[str]) -> bool:
    """Return True if line *lineno* (1-based) or the line above matches *pattern*."""
    window = lines[max(0, lineno - 2) : lineno]
    return any(pattern.search(line) for line in window)


def module_aliases(nodes: list[ast.AST], module: str) -> set[str]:
    """Return every local name bound to *module* by ``import module [as name]``."""
    return {
        alias.asname or alias.name
        for node in nodes
        if isinstance(node, ast.Import)
        for alias in node.names
        if alias.name == module
    }


BANNED_CONFIG = {
    "setup.py": "declare the build in pyproject.toml [build-system] / [project]",
    "setup.cfg": "move the settings into pyproject.toml",
    ".flake8": "configure the linter in pyproject.toml, as ruff's [tool.ruff]",
    "tox.ini": "use the Makefile targets and the CI matrix",
    ".ruff.toml": "ruff config belongs in pyproject.toml [tool.ruff]",
    "ruff.toml": "ruff config belongs in pyproject.toml [tool.ruff]",
    "mypy.ini": "mypy config belongs in pyproject.toml [tool.mypy]",
    ".mypy.ini": "mypy config belongs in pyproject.toml [tool.mypy]",
    "pytest.ini": "pytest config belongs in pyproject.toml [tool.pytest.ini_options]",
}
# requirements.txt, requirements-dev.txt, requirements-test.txt and the like.
REQUIREMENTS_RE = re.compile(r"^requirements.*\.txt$")
REQUIREMENTS_FIX = (
    "dependencies go in pyproject.toml [project] or an [project.optional-dependencies] extra"
)


def banned_config_fix(name: str) -> str | None:
    """Return the fix for a root config file outside pyproject.toml, or None if allowed."""
    if REQUIREMENTS_RE.match(name):
        return REQUIREMENTS_FIX
    return BANNED_CONFIG.get(name)


def check_path_rules(rel: Path, settings: Settings) -> list[Problem]:
    """toml-config and package-layout: where a file sits, and what kind it is."""
    problems: list[Problem] = []
    config_fix = banned_config_fix(rel.name) if len(rel.parts) == 1 else None
    if settings.on("toml-config") and config_fix is not None:
        problems.append(
            Problem(rel, 0, "toml-config", "configuration must live in pyproject.toml.", config_fix)
        )
    if (
        settings.on("package-layout")
        and in_package(rel, settings)
        and rel.suffix not in settings.allowed_suffixes
    ):
        problems.append(
            Problem(
                rel,
                0,
                "package-layout",
                f"'{rel.suffix}' files do not belong in the import package.",
                "move notebooks to the docs, data to the tests' data, scripts beside the "
                "package; or add the suffix to `allowed-suffixes`.",
            )
        )
    return problems


def canonical_constant_names(settings: Settings) -> set[str]:
    """Return the names the constants module exports, read from its ``__all__``."""
    if settings.constants_module is None:
        return set()
    source = REPO / settings.constants_module
    if not source.is_file():
        return set()
    tree = ast.parse(source.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets
        ):
            return {
                elt.value
                for elt in getattr(node.value, "elts", [])
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
            }
    return set()


def check_constants(
    nodes: list[ast.AST], rel: Path, canonical: set[str], settings: Settings
) -> list[Problem]:
    """constants: a constant is bound and valued only in the constants module."""
    if rel == settings.constants_module:
        return []
    where = settings.constants_import or str(settings.constants_module)
    problems: list[Problem] = []

    for node in nodes:
        # Rebinding a canonical constant name anywhere else.
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            targets = list(node.targets)
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            targets = [node.target]
        for target in targets:
            name = None
            if isinstance(target, ast.Name):
                name = target.id
            elif isinstance(target, ast.Attribute):
                name = target.attr
            if name and name in canonical:
                problems.append(
                    Problem(
                        rel,
                        target.lineno,
                        "constants",
                        f"'{name}' is defined in {settings.constants_module}; "
                        f"assigning it here creates a second, divergent definition.",
                        f"import it instead: from {where} import {name}",
                    )
                )

        # Hardcoding a constant's literal value.
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            value = float(node.value)
            for literal in settings.literals:
                if value != literal.value:
                    continue
                fix = f"import it: from {where} import {literal.name}"
                if literal.note:
                    fix += f" — {literal.note}"
                problems.append(
                    Problem(
                        rel,
                        node.lineno,
                        "constants",
                        f"the literal {node.value!r} is the constant {literal.name}.",
                        fix,
                    )
                )
                break
    return problems


def bare_stem(name: str, settings: Settings) -> str | None:
    """Return the physical-quantity stem of *name* if it lacks a unit suffix.

    Matches the leading token so that qualifiers do not launder a bare name:
    ``gain_tx`` is as ambiguous as ``gain`` (30 or 30 dB?), while ``gain_tx_dbi``
    and ``range_m`` are both fine.
    """
    lowered = name.lower().strip("_")
    if any(lowered.endswith(suffix) for suffix in settings.suffixes):
        return None
    stem = lowered.split("_", 1)[0]
    return stem if stem in settings.bare_names else None


def check_units(nodes: list[ast.AST], rel: Path, settings: Settings) -> list[Problem]:
    """unit-suffix: reject bare physical-quantity names in function signatures."""
    problems: list[Problem] = []
    for node in nodes:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        args = node.args
        every = [*args.posonlyargs, *args.args, *args.kwonlyargs]
        if args.vararg:
            every.append(args.vararg)
        if args.kwarg:
            every.append(args.kwarg)
        for arg in every:
            stem = bare_stem(arg.arg, settings)
            if stem is None:
                continue
            problems.append(
                Problem(
                    rel,
                    arg.lineno,
                    "unit-suffix",
                    f"parameter '{arg.arg}' of {node.name}() is a physical quantity "
                    f"with no unit in its name.",
                    f"add the unit — for '{stem}' that is {settings.bare_names[stem]}. "
                    f"A bare name hides a dB/linear or metres/bins mix-up, and that "
                    f"fails silently: the array still has the right shape.",
                )
            )
    return problems


BROADCAST_EXEMPT = re.compile(r"#\s*broadcast-exempt:\s*\S")
TILE_FUNCS = {"tile", "repeat"}


def check_broadcast(nodes: list[ast.AST], rel: Path, lines: list[str]) -> list[Problem]:
    """broadcast: np.tile/np.repeat needs a justification, since broadcasting is free."""
    problems: list[Problem] = []
    for node in nodes:
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if not (isinstance(func, ast.Attribute) and func.attr in TILE_FUNCS):
            continue
        if not (isinstance(func.value, ast.Name) and func.value.id in {"np", "numpy"}):
            continue
        if is_justified(node.lineno, lines, BROADCAST_EXEMPT):
            continue
        problems.append(
            Problem(
                rel,
                node.lineno,
                "broadcast",
                f"np.{func.attr}() materialises a copy that broadcasting usually "
                f"makes unnecessary.",
                "rewrite using broadcasting (e.g. arr[:, None] * other), or keep it "
                "and justify with a comment:  # broadcast-exempt: <reason>",
            )
        )
    return problems


# Ten or more leading hashes: a decorative banner. The section headers in this
# file ("# --- comments ---") start "# " and so never match.
BANNER_RE = re.compile(r"^\s*#{10,}")
# An "Inputs:" / "Outputs:" comment block restates what the docstring's
# Parameters and Returns sections already say, and drifts from them.
IO_BLOCK_RE = re.compile(r"^\s*#\s*(Inputs|Outputs):")


def check_comment_style(rel: Path, lines: list[str]) -> list[Problem]:
    """comments: no hash banners and no Inputs/Outputs comment blocks.

    Uses ``tokenize`` so only real comments are inspected: a string or docstring
    that happens to contain ``##########`` is data, not a comment.
    """
    source = "\n".join(lines) + "\n"
    # Tokenizing is most of this checker's run time: skip a file with nothing to find.
    if not re.search(r"#{10,}|#\s*(Inputs|Outputs):", source):
        return []
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, SyntaxError):  # the linter reports broken source
        return []

    problems: list[Problem] = []
    for token in tokens:
        if token.type != tokenize.COMMENT:
            continue
        line = token.start[0]
        if BANNER_RE.match(token.string):
            problems.append(
                Problem(
                    rel,
                    line,
                    "comments",
                    "hash banner comment.",
                    "delete it; the names group the code (code.md, 'The guide page "
                    "finds the code').",
                )
            )
        elif IO_BLOCK_RE.match(token.string):
            problems.append(
                Problem(
                    rel,
                    line,
                    "comments",
                    f"'{token.string.strip()}' comment documents parameters or returns.",
                    "move it into the docstring's Parameters/Returns sections "
                    "(python.md's Docstrings section); comments say why, not what "
                    "(code.md's Comments section).",
                )
            )
    return problems


def in_length_scope(rel: Path, settings: Settings) -> bool:
    """Whether module-length applies: the listed folders, or every module outside tests/."""
    if rel.suffix != ".py":
        return False
    if settings.length_paths:
        return rel.parts[0] in settings.length_paths
    return rel.parts[0] != "tests"


def check_module_length(rel: Path, n_lines: int, settings: Settings) -> list[Problem]:
    """module-length: a long module is a prompt to split it; a very long one must be split."""
    if not in_length_scope(rel, settings) or n_lines <= settings.warn_lines:
        return []
    over_max = n_lines > settings.max_lines
    limit = settings.max_lines if over_max else settings.warn_lines
    return [
        Problem(
            rel,
            0,
            "module-length",
            f"{n_lines} lines, over the {limit}-line limit.",
            "split it along the concepts it holds: one coherent concept per module.",
            blocking=over_max,
        )
    ]


IO_BUILTINS = {"print", "open"}
IO_CLOCKS = {"time", "time_ns", "perf_counter", "perf_counter_ns", "monotonic"}
IO_WRITES = {
    "write_text",
    "write_bytes",
    "write",
    "open",
    "save",
    "savetxt",
    "savez",
    "savez_compressed",
    "tofile",
}


def io_offence(node: ast.AST, time_names: set[str]) -> str | None:
    """Name what *node* does that the package may not, or return None."""
    if isinstance(node, ast.Import):
        if any(alias.name.split(".")[0] == "logging" for alias in node.names):
            return "imports logging"
        return None
    if isinstance(node, ast.ImportFrom):
        root = (node.module or "").split(".")[0]
        if root == "logging":
            return "imports logging"
        if root == "time" and any(alias.name in IO_CLOCKS for alias in node.names):
            return "imports a clock from time"
        return None
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if isinstance(func, ast.Name) and func.id in IO_BUILTINS:
        return f"calls {func.id}()"
    if isinstance(func, ast.Attribute) and func.attr in IO_WRITES:
        return f"calls .{func.attr}()"
    if (
        isinstance(func, ast.Attribute)
        and func.attr in IO_CLOCKS
        and isinstance(func.value, ast.Name)
        and func.value.id in time_names
    ):
        return f"calls time.{func.attr}()"
    return None


def check_no_io(nodes: list[ast.AST], rel: Path, settings: Settings) -> list[Problem]:
    """no-io: the package computes; the modules allowed to run, log, time and write do."""
    if any(rel == allowed or allowed in rel.parents for allowed in settings.io_allowed):
        return []
    problems: list[Problem] = []
    time_names = module_aliases(nodes, "time") | {"time"}
    for node in nodes:
        offence = io_offence(node, time_names)
        if offence is None:
            continue
        problems.append(
            Problem(
                rel,
                getattr(node, "lineno", 0),
                "no-io",
                f"a computing module {offence}; it does no I/O, logging or timing.",
                "return the value and let a script or a module in `[code.no-io] allowed` print, "
                "log, time or write it. Tell the user about a recoverable problem with "
                "warnings.warn.",
            )
        )
    return problems


ERRSTATE_EXEMPT = re.compile(r"#\s*errstate-exempt:\s*\S")
ERRSTATE_FUNCS = {"errstate", "seterr"}


def check_errstate(nodes: list[ast.AST], rel: Path, lines: list[str]) -> list[Problem]:
    """errstate: silencing a floating-point warning hides the next bug along with it."""
    numpy_names = module_aliases(nodes, "numpy") | {"np", "numpy"}
    bare_names = {
        alias.asname or alias.name: alias.name
        for node in nodes
        if isinstance(node, ast.ImportFrom) and node.module == "numpy"
        for alias in node.names
        if alias.name in ERRSTATE_FUNCS
    }
    problems: list[Problem] = []
    for node in nodes:
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in ERRSTATE_FUNCS:
            if not (isinstance(func.value, ast.Name) and func.value.id in numpy_names):
                continue
            called = func.attr
        elif isinstance(func, ast.Name) and func.id in bare_names:
            called = bare_names[func.id]
        else:
            continue
        if called == "seterr":
            problems.append(
                Problem(
                    rel,
                    node.lineno,
                    "errstate",
                    "np.seterr() changes floating-point handling for the whole process.",
                    "scope the narrowest category to one expression with np.errstate "
                    "and add  # errstate-exempt: <reason>",
                )
            )
            continue
        if is_justified(node.lineno, lines, ERRSTATE_EXEMPT):
            continue
        problems.append(
            Problem(
                rel,
                node.lineno,
                "errstate",
                "np.errstate() silences a floating-point warning with no stated reason.",
                "rearrange the maths, mask the case, or raise ValueError. If the NaN or inf "
                "is the documented answer, scope the narrowest category to one expression "
                "and add  # errstate-exempt: <reason>",
            )
        )
    return problems


def check_page_named(tree: ast.Module, rel: Path, settings: Settings) -> list[Problem]:
    """page-named: a public module points at its guide page, or waits in the planned list."""
    if rel.name.startswith("_") or settings.page_pattern is None:
        return []
    names_page = bool(settings.page_pattern.search(ast.get_docstring(tree) or ""))
    planned = settings.planned
    if rel in planned and names_page:
        return [
            Problem(
                rel,
                1,
                "page-named",
                f"names its guide page, yet `[code.page-named] planned` still lists it "
                f"({planned[rel]}).",
                "remove it from `[code.page-named] planned` in the readability configuration.",
            )
        ]
    if rel not in planned and not names_page:
        return [
            Problem(
                rel,
                1,
                "page-named",
                f"its docstring names no guide page (pattern {settings.page_pattern.pattern}).",
                "add the guide page's path after the summary line (code.md, 'The guide page "
                "finds the code'), or list the module in `[code.page-named] planned` with its "
                "guide page.",
            )
        ]
    return []


def check_planned_listed(paths: list[Path], settings: Settings) -> list[Problem]:
    """page-named: every planned module still exists, so a deletion shrinks the list."""
    tracked = set(paths)
    return [
        Problem(
            rel, 0, "page-named", "is planned for a guide page but is not tracked.", "remove it."
        )
        for rel in sorted(settings.planned)
        if rel not in tracked
    ]


def measure(source: str) -> dict[str, int]:
    """Count a module's lines by kind, and its private helpers called once.

    A line is docstring, comment (a comment alone on it), blank or code. A private
    helper is a ``def _name`` that is not a dunder; it is called once when its name
    is referenced once anywhere in the module.
    """
    tree = ast.parse(source)
    lines = source.splitlines()
    docstring_lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            first = node.body[0] if node.body else None
            if (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
            ):
                docstring_lines.update(range(first.lineno, (first.end_lineno or 0) + 1))
    counts = {"lines": len(lines), "docstring": 0, "comment": 0, "blank": 0, "code": 0}
    for number, line in enumerate(lines, start=1):
        kind = (
            "docstring"
            if number in docstring_lines
            else "blank"
            if not line.strip()
            else "comment"
            if line.lstrip().startswith("#")
            else "code"
        )
        counts[kind] += 1
    helpers = {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("_")
        and not node.name.endswith("__")
    }
    references = [
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, (ast.Name, ast.Attribute))
    ]
    counts["helpers"] = len(helpers)
    counts["helpers_called_once"] = sum(references.count(name) == 1 for name in helpers)
    return counts


def render_measure(path: Path, source: str) -> str:
    """Format ``measure`` for one file on one line."""
    counts = measure(source)
    return f"{path}: " + ", ".join(f"{key.replace('_', ' ')} {n}" for key, n in counts.items())


def check_file(rel: Path, canonical: set[str], settings: Settings) -> list[Problem]:
    """Run every check that is on against one repository-relative path."""
    problems = check_path_rules(rel, settings)
    path = REPO / rel
    if rel.suffix != ".py" or not path.is_file():
        return problems

    # comments and module-length apply to every tracked Python file; the rest to the package.
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    problems += check_comment_style(rel, lines)
    problems += check_module_length(rel, len(lines), settings)
    if not in_package(rel, settings):
        return problems

    try:
        tree = ast.parse(source, filename=str(rel))
    except SyntaxError as exc:  # the linter reports these far better than we can
        return [*problems, Problem(rel, exc.lineno or 0, "syntax", str(exc.msg), "fix the syntax")]

    nodes = list(ast.walk(tree))
    if settings.on("unit-suffix"):
        problems += check_units(nodes, rel, settings)
    if settings.on("constants"):
        problems += check_constants(nodes, rel, canonical, settings)
    if settings.on("broadcast"):
        problems += check_broadcast(nodes, rel, lines)
    if settings.on("no-io"):
        problems += check_no_io(nodes, rel, settings)
    if settings.on("errstate"):
        problems += check_errstate(nodes, rel, lines)
    if settings.on("page-named"):
        problems += check_page_named(tree, rel, settings)
    return problems


def git_paths(staged: bool) -> list[Path]:
    """Return staged or tracked repository-relative paths."""
    cmd = (
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM", "-z"]
        if staged
        else ["git", "ls-files", "-z"]
    )
    out = subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True, cwd=REPO).stdout
    return [Path(name) for name in out.split("\0") if name]


def main(argv: list[str] | None = None) -> int:
    """Check every relevant file and report violations."""
    if isinstance(sys.stdout, io.TextIOWrapper):  # a Windows console is cp1252, with no ✓ or ✗
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:] if argv is None else argv
    if "-h" in args or "--help" in args:
        print(__doc__)
        return 0
    if "--measure" in args:
        for name in args[args.index("--measure") + 1 :]:
            print(render_measure(Path(name), Path(name).read_text(encoding="utf-8")))
        return 0
    config = Path(args[args.index("--config") + 1]) if "--config" in args else None
    try:
        settings = settings_from(read_table(REPO, config))
    except (ValueError, TypeError, tomllib.TOMLDecodeError) as exc:
        print(f"✗ readability configuration: {exc}")
        return 2
    canonical = canonical_constant_names(settings)
    staged = "--staged" in args
    paths = git_paths(staged=staged)
    problems: list[Problem] = []
    if settings.on("page-named") and not staged:
        problems += check_planned_listed(paths, settings)
    for rel in paths:
        problems += check_file(rel, canonical, settings)

    for problem in problems:
        if not problem.blocking:
            print(f"  warning [{problem.rule}] {problem.path}: {problem.message}")
    blocking = [problem for problem in problems if problem.blocking]
    if blocking:
        print("\n\033[0;31m\033[1m✗ blocked:\033[0m code convention violations\n")
        for problem in blocking:
            print(problem.render())
            print()
        return 1
    print("✓ code conventions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
