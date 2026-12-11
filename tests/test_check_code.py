"""Tests for check_code.py and config.py: each check, and the configuration that turns it on."""

from __future__ import annotations

import ast
import io
import sys
from pathlib import Path
from typing import Any

import pytest

from readability_checks import check_code as checker
from readability_checks import config

PACKAGE = "src/mypkg"
LIBRARY_FILE = Path(PACKAGE) / "x.py"


def _settings(**table: Any) -> config.Settings:
    return config.settings_from({"package": PACKAGE, **table})


def _rules(problems: list[checker.Problem]) -> list[str]:
    return [problem.rule for problem in problems]


def _nodes(source: str) -> list[ast.AST]:
    return list(ast.walk(ast.parse(source)))


def test_no_configuration_runs_only_comments_and_module_length(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Catches an optional check firing in a repo that never asked for it."""
    source = "import numpy as np\ndef f(range):\n    print(np.tile(range, 3))\n"
    (tmp_path / "x.py").write_text(source, encoding="utf-8")
    (tmp_path / "setup.cfg").write_text("", encoding="utf-8")
    monkeypatch.setattr(checker, "REPO", tmp_path)
    settings = config.settings_from({})
    canonical: set[str] = set()
    assert checker.check_file(Path("x.py"), canonical, settings) == []
    assert checker.check_file(Path("setup.cfg"), canonical, settings) == []


def test_an_unknown_check_is_refused() -> None:
    """Catches a typo in `checks` silently turning nothing on."""
    with pytest.raises(ValueError, match="unknown checks"):
        _settings(checks=["unit-sufix"])


def test_a_package_check_with_no_package_is_refused() -> None:
    """Catches a check that reads `package` running over nothing."""
    with pytest.raises(ValueError, match="need `package`"):
        config.settings_from({"checks": ["broadcast"]})


@pytest.mark.parametrize(
    ("check", "table"), [("constants", "constants"), ("page-named", "page-named")]
)
def test_a_check_with_no_table_is_refused(check: str, table: str) -> None:
    """Catches constants or page-named turned on with nothing to check against, or the
    message naming a table the user does not write (it sits under `[code]`)."""
    with pytest.raises(ValueError, match=f"\\[code\\.{table}\\]"):
        _settings(checks=[check])


def test_pyproject_wins_over_readability_toml(tmp_path: Path) -> None:
    """Catches the two homes of the configuration being read in the wrong order."""
    (tmp_path / "pyproject.toml").write_text(
        "[tool.readability.code]\nwarn-lines = 10\n", encoding="utf-8"
    )
    (tmp_path / "readability.toml").write_text("[code]\nwarn-lines = 20\n", encoding="utf-8")
    assert config.read_table(tmp_path) == {"warn-lines": 10}
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    assert config.read_table(tmp_path) == {"warn-lines": 20}


@pytest.mark.parametrize(
    "name", ["setup.py", "tox.ini", "requirements.txt", "requirements-test.txt"]
)
def test_a_root_config_file_outside_pyproject_is_flagged(name: str) -> None:
    """Catches toml-config letting a tool's own config file split the configuration."""
    settings = _settings(checks=["toml-config"])
    assert _rules(checker.check_path_rules(Path(name), settings)) == ["toml-config"]


def test_a_nested_file_with_a_config_name_is_not_flagged() -> None:
    """Catches toml-config rejecting a fixture that only shares a name with a config file."""
    settings = _settings(checks=["toml-config"])
    assert checker.check_path_rules(Path("tests/data/setup.py"), settings) == []


@pytest.mark.parametrize("name", ["plot.png", "model.pkl", "demo.ipynb"])
def test_a_non_python_file_in_the_package_is_flagged(name: str) -> None:
    """Catches package-layout letting an image, pickle or notebook into the import package."""
    settings = _settings(checks=["package-layout"])
    assert _rules(checker.check_path_rules(Path(PACKAGE) / name, settings)) == ["package-layout"]


def test_package_data_and_configured_suffixes_are_not_flagged() -> None:
    """Catches package-layout rejecting ``py.typed``, or a suffix the repo allowed."""
    settings = _settings(checks=["package-layout"], **{"allowed-suffixes": [".typed", ".csv"]})
    assert checker.check_path_rules(Path(PACKAGE) / "py.typed", settings) == []
    assert checker.check_path_rules(Path(PACKAGE) / "table.csv", settings) == []


CONSTANTS = {
    "module": f"{PACKAGE}/constants.py",
    "import-from": "mypkg.constants",
    "literals": [
        {"value": 299_792_458.0, "name": "SPEED_OF_LIGHT_MPS"},
        {"value": 3e8, "name": "SPEED_OF_LIGHT_MPS", "note": "0.07% high"},
        {"value": 1.38e-23, "name": "BOLTZMANN_JPK"},
    ],
}
CANONICAL_CONSTANTS = {"SPEED_OF_LIGHT_MPS", "BOLTZMANN_JPK"}


@pytest.mark.parametrize(
    ("line", "n_findings"),
    [
        ("delay_s = 2 * range_m / 3e8", 1),
        # A rebinding to the exact value is two findings: the name and the literal.
        ("SPEED_OF_LIGHT_MPS = 299_792_458.0", 2),
        ("k = 1.38e-23", 1),
    ],
)
def test_a_constant_literal_or_rebinding_is_flagged(line: str, n_findings: int) -> None:
    """Catches constants missing an approximate c, a second definition, or a rounded value."""
    settings = _settings(checks=["constants"], constants=CONSTANTS)
    problems = checker.check_constants(_nodes(line), LIBRARY_FILE, CANONICAL_CONSTANTS, settings)
    assert _rules(problems) == ["constants"] * n_findings


def test_a_literals_note_reaches_the_fix() -> None:
    """Catches the configured note on an approximation being dropped from the message."""
    settings = _settings(checks=["constants"], constants=CONSTANTS)
    (problem,) = checker.check_constants(_nodes("c = 3e8"), LIBRARY_FILE, set(), settings)
    assert problem.fix == "import it: from mypkg.constants import SPEED_OF_LIGHT_MPS — 0.07% high"


def test_the_constants_module_may_define_constants() -> None:
    """Catches constants rejecting the one module the constants belong in."""
    settings = _settings(checks=["constants"], constants=CONSTANTS)
    nodes = _nodes("SPEED_OF_LIGHT_MPS = 299_792_458.0")
    module = Path(f"{PACKAGE}/constants.py")
    assert checker.check_constants(nodes, module, CANONICAL_CONSTANTS, settings) == []


def _unit_rules(parameter: str, **units: Any) -> list[str]:
    settings = _settings(checks=["unit-suffix"], **{"unit-suffix": units})
    nodes = _nodes(f"def f({parameter}: float) -> float:\n    return {parameter}\n")
    return _rules(checker.check_units(nodes, LIBRARY_FILE, settings))


@pytest.mark.parametrize("parameter", ["range", "gain_tx", "snr"])
def test_a_parameter_with_no_unit_is_flagged(parameter: str) -> None:
    """Catches unit-suffix passing a qualified bare name such as ``gain_tx`` (linear or dB?)."""
    assert _unit_rules(parameter) == ["unit-suffix"]


@pytest.mark.parametrize(
    "parameter",
    ["range_m", "gain_tx_dbi", "snr_linear", "n_pulses", "doppler_rate_hzps", "range_mps2"],
)
def test_a_parameter_with_a_unit_or_a_count_is_not_flagged(parameter: str) -> None:
    """Catches unit-suffix rejecting a suffixed quantity or an ``n_`` count."""
    assert _unit_rules(parameter) == []


def test_configured_names_and_suffixes_add_to_the_built_in_tables() -> None:
    """Catches a repo's own quantity or unit replacing the built-in tables, not adding to them."""
    assert _unit_rules("dose", **{"bare-names": {"dose": "dose_gy"}}) == ["unit-suffix"]
    assert _unit_rules("dose_gy", **{"bare-names": {"dose": "dose_gy"}, "suffixes": ["_gy"]}) == []
    assert _unit_rules("range", **{"bare-names": {"dose": "dose_gy"}}) == ["unit-suffix"]


def _broadcast_rules(source: str) -> list[str]:
    return _rules(checker.check_broadcast(_nodes(source), LIBRARY_FILE, source.splitlines()))


@pytest.mark.parametrize("call", ["np.tile(a, 3)", "np.repeat(a, 3, axis=0)"])
def test_tile_and_repeat_are_flagged(call: str) -> None:
    """Catches broadcast letting a materialised copy stand in for broadcasting."""
    assert _broadcast_rules(f"b = {call}\n") == ["broadcast"]


def test_broadcast_to_is_not_flagged() -> None:
    """Catches broadcast flagging ``np.broadcast_to``, which returns a view: the fix."""
    assert _broadcast_rules("b = np.broadcast_to(a, (4, 3))\n") == []


@pytest.mark.parametrize("on_line_above", [True, False])
def test_a_broadcast_exempt_comment_is_accepted(on_line_above: bool) -> None:
    """Catches broadcast ignoring a justification, whether above the call or on its line."""
    reason = "# broadcast-exempt: a scatter needs one marker per point"
    call = "b = np.repeat(a, 3)"
    source = f"{reason}\n{call}\n" if on_line_above else f"{call}  {reason}\n"
    assert _broadcast_rules(source) == []


def _comment_lines(source: str) -> list[int]:
    problems = checker.check_comment_style(LIBRARY_FILE, source.splitlines())
    assert all(problem.rule == "comments" for problem in problems)
    return [problem.line for problem in problems]


@pytest.mark.parametrize(
    "source",
    [
        "x = 1\n##########################\ny = 2\n",
        "def f() -> None:\n    ############\n    pass\n",
        "def f(range_m: float) -> float:\n    # Inputs: range_m\n    return range_m\n",
        "def f(range_m: float) -> float:\n    #Outputs: the range\n    return range_m\n",
    ],
)
def test_a_banner_or_an_inputs_block_is_flagged(source: str) -> None:
    """Catches comments missing an indented banner, or an Inputs/Outputs block."""
    assert _comment_lines(source) == [2]


@pytest.mark.parametrize(
    "source",
    [
        "# " + "-" * 75 + " #\n# A section\nx = 1\n",
        "# asarray rather than array: callers pass an ndarray in a hot loop.\nx = 1\n",
        'LINE = "##########"\nDOC = """\n# Inputs: not a comment\n"""\n',
    ],
)
def test_a_section_line_an_ordinary_comment_or_a_string_is_not_flagged(source: str) -> None:
    """Catches comments flagging a dashed header, a why comment, or hashes inside a string."""
    assert _comment_lines(source) == []


@pytest.mark.parametrize(
    ("n_lines", "expected"),
    [(500, []), (501, [False]), (800, [False]), (801, [True])],
)
def test_module_length_warns_past_500_and_fails_past_800(
    n_lines: int, expected: list[bool]
) -> None:
    """Catches an off-by-one at either limit, or a warning that blocks the commit."""
    problems = checker.check_module_length(LIBRARY_FILE, n_lines, config.settings_from({}))
    assert [problem.blocking for problem in problems] == expected


def test_tests_and_markdown_have_no_length_limit() -> None:
    """Catches module-length reaching a test module or a non-Python file."""
    settings = config.settings_from({})
    assert checker.check_module_length(Path("tests/test_x.py"), 5_000, settings) == []
    assert checker.check_module_length(Path("src/x.md"), 5_000, settings) == []


def test_length_paths_and_limits_are_configurable() -> None:
    """Catches the configured folders or limits being ignored."""
    settings = config.settings_from({"length-paths": ["lib"], "warn-lines": 10, "max-lines": 20})
    assert _rules(checker.check_module_length(Path("lib/x.py"), 21, settings)) == ["module-length"]
    assert checker.check_module_length(Path("scripts/x.py"), 21, settings) == []


NO_IO = {"allowed": [f"{PACKAGE}/cli.py", f"{PACKAGE}/runner"]}


def _io_lines(source: str, rel: Path = LIBRARY_FILE) -> list[int]:
    settings = _settings(checks=["no-io"], **{"no-io": NO_IO})
    problems = checker.check_no_io(_nodes(source), rel, settings)
    assert all(problem.rule == "no-io" for problem in problems)
    return [problem.line for problem in problems]


@pytest.mark.parametrize(
    "line",
    [
        "print(x)",
        "import logging",
        "import logging.handlers",
        "from logging import getLogger",
        "t = time.perf_counter()",
        "t = time.time()",
        "from time import perf_counter",
        "f = open(path)",
        "path.write_text(x)",
        "Path(p).write_bytes(x)",
    ],
)
def test_the_package_rejects_io_logging_and_timing(line: str) -> None:
    """Catches no-io missing one of the ways a module prints, logs, times or writes."""
    assert _io_lines(f"x = 1\n{line}\n") == [2]


def test_warnings_and_non_clock_time_names_are_allowed() -> None:
    """Catches no-io rejecting warnings.warn, which code.md asks for, or any `.time` attribute."""
    source = "import warnings\nwarnings.warn(msg, stacklevel=2)\nt = state.time_s\nimport time\n"
    assert _io_lines(source) == []


@pytest.mark.parametrize("name", ["cli.py", "runner/__init__.py", "runner/deep/step.py"])
def test_an_allowed_module_or_package_may_do_io(name: str) -> None:
    """Catches no-io ignoring an allowed file, or a module nested in an allowed package."""
    assert _io_lines("print(x)\n", Path(PACKAGE) / name) == []


def _errstate_lines(source: str) -> list[int]:
    problems = checker.check_errstate(_nodes(source), LIBRARY_FILE, source.splitlines())
    assert all(problem.rule == "errstate" for problem in problems)
    return [problem.line for problem in problems]


@pytest.mark.parametrize(
    "line",
    ['with np.errstate(divide="ignore"):\n    y = 1 / x', 'np.seterr(all="ignore")'],
)
def test_silencing_floating_point_warnings_is_flagged(line: str) -> None:
    """Catches errstate missing a silenced warning, scoped or global."""
    assert _errstate_lines(f"x = 1\n{line}\n") == [2]


@pytest.mark.parametrize("on_line_above", [True, False])
def test_an_errstate_exempt_comment_is_accepted(on_line_above: bool) -> None:
    """Catches errstate ignoring a justification, whether above the call or on its line."""
    reason = "# errstate-exempt: forward scatter gives an infinite resolution"
    call = 'with np.errstate(divide="ignore"):'
    source = f"{reason}\n{call}\n" if on_line_above else f"{call}  {reason}\n"
    assert _errstate_lines(source + "    y = 1 / x\n") == []


def test_seterr_fails_even_with_an_exempt_comment() -> None:
    """Catches errstate accepting np.seterr, which python.md never allows in the package."""
    reason = "  # errstate-exempt: the caller wants inf\n"
    assert _errstate_lines(f'np.seterr(all="ignore"){reason}') == [1]
    aliased = f'from numpy import seterr as quiet\nquiet(all="ignore"){reason}'
    assert _errstate_lines(aliased) == [2]


def test_an_empty_exempt_comment_is_not_accepted() -> None:
    """Catches errstate taking the bare marker, with no reason, as a justification."""
    assert _errstate_lines('with np.errstate(all="ignore"):  # errstate-exempt:\n    y = 1\n') == [
        1
    ]


PAGE = {"pattern": r"docs/guide/\d\d-[\w-]+\.md", "planned": {"03 filters": ["filters"]}}


def _page_rules(docstring: str, name: str) -> list[str]:
    settings = _settings(checks=["page-named"], **{"page-named": PAGE})
    tree = ast.parse(f'"""{docstring}"""\n')
    return _rules(checker.check_page_named(tree, Path(PACKAGE) / name, settings))


def test_a_module_that_names_its_page_passes() -> None:
    """Catches page-named missing a guide page path written after the summary line."""
    assert _page_rules("Gates.\n\ndocs/guide/02-gates.md\n", "gates.py") == []


def test_a_module_with_no_page_and_not_planned_is_flagged() -> None:
    """Catches page-named letting a public module go without a guide page or a plan for one."""
    assert _page_rules("Gates.", "gates.py") == ["page-named"]


def test_a_planned_module_that_now_names_its_page_is_flagged() -> None:
    """Catches the planned list keeping a module whose guide page exists, so it never shrinks."""
    assert _page_rules("Filters.", "filters.py") == []
    assert _page_rules("Filters.\n\ndocs/guide/03-filters.md\n", "filters.py") == ["page-named"]


def test_a_planned_module_that_is_gone_is_flagged() -> None:
    """Catches the planned list keeping a module that was deleted."""
    settings = _settings(checks=["page-named"], **{"page-named": PAGE})
    assert _rules(checker.check_planned_listed([], settings)) == ["page-named"]
    assert checker.check_planned_listed([Path(PACKAGE) / "filters.py"], settings) == []


def test_a_private_module_needs_no_page() -> None:
    """Catches page-named asking a private module, which nothing outside reads, for a guide page."""
    assert _page_rules("Helpers.", "_helpers.py") == []


def test_measure_counts_each_line_once_by_kind_and_finds_helpers_called_once() -> None:
    """Catches a line counted twice, or a helper called twice taken for one called once."""
    source = (
        '"""Module."""\n'
        "\n"
        "# why\n"
        "def f(x):\n"
        '    """Twice\n'
        '    lines."""\n'
        "    return _once(x) + _twice(x) + _twice(x)\n"
        "def _once(x):\n"
        "    return x\n"
        "def _twice(x):\n"
        "    return x\n"
    )
    assert checker.measure(source) == {
        "lines": 11,
        "docstring": 3,
        "comment": 1,
        "blank": 1,
        "code": 6,
        "helpers": 2,
        "helpers_called_once": 1,
    }


def test_the_verdict_prints_on_a_console_with_no_check_mark(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Catches a UnicodeEncodeError on the Windows cp1252 console when printing the check mark."""
    console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", console)
    monkeypatch.setattr(checker, "REPO", tmp_path)
    monkeypatch.setattr(checker, "git_paths", lambda staged: [])
    assert checker.main([]) == 0
    console.flush()
    assert "\u2713" in console.buffer.getvalue().decode("utf-8")
