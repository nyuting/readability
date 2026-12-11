"""The configuration of ``readability-code``: which checks are on, and their tables.

``check_code``'s docstring lists the checks and the keys; this module reads them.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Bare physical-quantity names, mapped to the suffixes that would make them
# unambiguous. The point is that `gain` does not say linear-or-dB and `range`
# does not say metres-or-bins; both mistakes are silent.
BARE_UNIT_NAMES: dict[str, str] = {
    "range": "range_m (or range_bins)",
    "ranges": "ranges_m",
    "distance": "distance_m",
    "altitude": "altitude_m",
    "height": "height_m",
    "spacing": "spacing_m (or spacing_wavelengths)",
    "wavelength": "wavelength_m",
    "power": "power_w (or power_dbm)",
    # Dimensionless ratios are the worst offenders: nothing in the value says
    # whether 30 means 30x or 30 dB, so the suffix must say it.
    "gain": "gain_linear (or gain_dbi)",
    "loss": "loss_linear (or loss_db)",
    "snr": "snr_linear (or snr_db)",
    "efficiency": "efficiency_linear",
    "ratio": "ratio_linear (or ratio_db)",
    "rcs": "rcs_m2 (or rcs_dbsm)",
    "freq": "frequency_hz",
    "frequency": "frequency_hz",
    "bandwidth": "bandwidth_hz",
    "doppler": "doppler_hz (in m/s it is a range rate: range_rate_mps)",
    "time": "time_s",
    "duration": "duration_s",
    "delay": "delay_s",
    "pri": "pulse_repetition_interval_s",
    "prf": "prf_hz",
    "angle": "angle_rad (or angle_deg)",
    "azimuth": "azimuth_rad",
    "elevation": "elevation_rad",
    "theta": "theta_rad",
    "phi": "phi_rad",
    "beamwidth": "beamwidth_rad",
    "velocity": "velocity_mps",
    "speed": "speed_mps",
    "temperature": "temperature_k",
    "temp": "temperature_k",
    "phase": "phase_rad",
    "amplitude": "amplitude_v (or amplitude_norm)",
}

# A name is considered unit-bearing if it ends in one of these.
# fmt: off
UNIT_SUFFIXES = (
    "_m", "_m2", "_km", "_cm", "_mm", "_s", "_us", "_ns", "_ms", "_hz", "_khz", "_mhz", "_ghz",
    "_rad", "_deg", "_w", "_kw", "_mw", "_dbm", "_dbw", "_db", "_dbi", "_dbsm", "_mps", "_kmh",
    "_k", "_j", "_v", "_bins", "_samples", "_wavelengths", "_linear", "_norm",
    # Rates and their derivatives, as the code writes them.
    "_mps2", "_mps3", "_hzps", "_hzps2", "_radps", "_degps", "_radpm", "_rad2ps3", "_jpk",
)
# fmt: on


OPTIONAL_CHECKS = frozenset(
    {
        "toml-config",
        "package-layout",
        "constants",
        "unit-suffix",
        "broadcast",
        "no-io",
        "errstate",
        "page-named",
    }
)


@dataclass(frozen=True)
class Literal:
    """A constant's value that may appear only in the constants module."""

    value: float
    name: str
    note: str = ""


@dataclass(frozen=True)
class Settings:
    """What the repo's configuration turns on, with every default filled in."""

    checks: frozenset[str] = frozenset()
    package: Path | None = None
    length_paths: tuple[str, ...] = ()  # empty: every tracked module outside tests/
    warn_lines: int = 500
    max_lines: int = 800
    allowed_suffixes: frozenset[str] = frozenset({".py", ".pyi", ".typed", ".json", ".toml"})
    constants_module: Path | None = None
    constants_import: str = ""
    literals: tuple[Literal, ...] = ()
    bare_names: dict[str, str] = field(default_factory=dict)
    suffixes: tuple[str, ...] = ()
    io_allowed: tuple[Path, ...] = ()
    page_pattern: re.Pattern[str] | None = None
    planned: dict[Path, str] = field(default_factory=dict)

    def on(self, check: str) -> bool:
        return check in self.checks


def read_table(repo: Path, config: Path | None = None) -> dict[str, Any]:
    """The ``code`` table, from the first that has one.

    *config*, then ``pyproject.toml``'s ``[tool.readability]``, then ``readability.toml``.
    """
    if config is not None:
        return dict(tomllib.loads(config.read_text(encoding="utf-8")).get("code", {}))
    pyproject = repo / "pyproject.toml"
    if pyproject.is_file():
        tool = tomllib.loads(pyproject.read_text(encoding="utf-8")).get("tool", {})
        if "readability" in tool:
            return dict(tool["readability"].get("code", {}))
    own = repo / "readability.toml"
    if own.is_file():
        return dict(tomllib.loads(own.read_text(encoding="utf-8")).get("code", {}))
    return {}


def settings_from(table: dict[str, Any]) -> Settings:
    """Turn the ``code`` table into Settings, refusing a check that is unknown or unset."""
    checks = frozenset(table.get("checks", []))
    unknown = checks - OPTIONAL_CHECKS
    if unknown:
        msg = f"unknown checks {sorted(unknown)}; known: {sorted(OPTIONAL_CHECKS)}"
        raise ValueError(msg)
    package = Path(table["package"]) if "package" in table else None
    if package is None and checks - {"toml-config"}:
        msg = (
            f"checks {sorted(checks - {'toml-config'})} need `package`, the import package's folder"
        )
        raise ValueError(msg)
    constants = table.get("constants", {})
    if "constants" in checks and "module" not in constants:
        msg = "the constants check needs [code.constants] module"
        raise ValueError(msg)
    page = table.get("page-named", {})
    if "page-named" in checks and "pattern" not in page:
        msg = "the page-named check needs [code.page-named] pattern"
        raise ValueError(msg)
    units = table.get("unit-suffix", {})
    planned = {
        (package or Path()) / f"{module}.py": planned_page
        for planned_page, modules in page.get("planned", {}).items()
        for module in modules
    }
    return Settings(
        checks=checks,
        package=package,
        length_paths=tuple(table.get("length-paths", ())),
        warn_lines=table.get("warn-lines", 500),
        max_lines=table.get("max-lines", 800),
        allowed_suffixes=frozenset(table.get("allowed-suffixes", Settings.allowed_suffixes)),
        constants_module=Path(constants["module"]) if "module" in constants else None,
        constants_import=constants.get("import-from", ""),
        literals=tuple(Literal(**literal) for literal in constants.get("literals", [])),
        bare_names={**BARE_UNIT_NAMES, **units.get("bare-names", {})},
        suffixes=(*UNIT_SUFFIXES, *units.get("suffixes", ())),
        io_allowed=tuple(Path(p) for p in table.get("no-io", {}).get("allowed", ())),
        page_pattern=re.compile(page["pattern"]) if "pattern" in page else None,
        planned=planned,
    )


def in_package(rel: Path, settings: Settings) -> bool:
    """Whether *rel* sits inside the configured import package."""
    package = settings.package
    return package is not None and rel.parts[: len(package.parts)] == package.parts
