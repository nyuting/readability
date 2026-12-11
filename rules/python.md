# Python

What [code.md](code.md) leaves to the language, for a Python repo. `readability-code --help`
lists its checks: `comments` and `module-length` always run, the rest when `checks` in the
repo's `[tool.readability.code]` names them.

## 1. Language and configuration

Python ≥ 3.11, and all configuration in `pyproject.toml` (the `toml-config` check). Start each
module with `from __future__ import annotations`. Absolute imports only.

## 2. Docstrings

Lean NumPy style: one summary line; a citation with equation number; Parameters and Returns only
where a unit, shape or convention is not already in the name; no Raises or Examples unless the
example is the test. Doctests that are present run.

- **Cite the source, once** (code.md's [citations](code.md#3-comments-and-citations)): the
  module's `References` lists each work once, without sections; one tag style, `[1]_`.
- **A docstring says only what stays true until its code changes**: no example's number,
  list of callers or state of the docs ("on no guide page yet"). A tolerance is named by its
  constant.
- **An edge case gets one short line**; the concept goes on the guide page. A consequence another
  function owns is a `:func:` reference to it, not a cut.
- **Write out array shapes** with the `n_` names, where a shape is documented.
- **The unit is stated**, linear or dB included, unless the name carries it.
- **LaTeX goes in a raw string**, `r"""…"""`. Never write source through a string that reads
  escapes (Python in a shell heredoc): `\alpha` lands as BEL (`readability-text`'s `control`
  check catches it).

## 3. Typing

`mypy --strict`. Accept `ArrayLike`, return `NDArray[np.float64]` (or `complex128`), never
`NDArray[Any]`. A `# type: ignore` names its error code and says why. Optional heavy backends
are imported under `TYPE_CHECKING` or inside the function that needs them.

## 4. Public API

The public API is what a package's `__init__.py` re-exports in `__all__`, and every module
defines `__all__`. A constant gets `Final`, a docstring with its source and an `__all__` entry;
its near-miss approximations go in the `constants` check's `literals`. Private helpers and
wholly internal modules get a leading `_`. Keep `__init__.py` import-light: an optional backend
is imported inside the function and raises `ImportError` naming the extra to install.

## 5. Errors

code.md's [errors](code.md#4-errors), in Python:

- A guard is `if …: msg = "…"; raise ValueError(msg)`.
- `ValueError` for bad values, `TypeError` for bad types, `ImportError` for a missing extra.
  Never a bare `Exception`, never a silent `except`.
- **A count is an integer** (`2.5`, NaN or a bool is a `TypeError`), and **an `rng` is a
  `numpy.random.Generator`** (a seed or `None` is a `TypeError`).
- Chain your own error with `raise … from exc`.
- `warnings.warn(…, stacklevel=2)` for a recoverable condition the user should know about.

## 6. NumPy practice

- **Vectorise the maths, loop the bookkeeping.** Arrays of samples stay vectorised.
  Bookkeeping over a few objects is a plain `for` loop over named objects, if it runs no more
  than 10 % slower: not a grouping written as index arithmetic
  (`np.unique(..., return_inverse=True)` into `searchsorted`) that a dict of lists says
  plainly. Any other loop that must stay (a sequential filter) carries a comment saying why.
- **Broadcast** so scalar arguments also accept arrays with no extra code (the `broadcast`
  check, for `np.tile` and `np.repeat`).
- Parameters that travel together become one frozen dataclass, which may cache a derived
  array with `functools.cached_property`.
- Pass `dtype=np.float64`/`np.complex128` explicitly at construction; use `np.asarray` on input.
- Randomness takes an `rng: np.random.Generator` or a `seed` from the caller.
- **A floating-point warning is a finding.** If the NaN or inf is the documented answer, mask it
  explicitly or scope the narrowest `np.errstate` category to one expression with
  `# errstate-exempt: <reason>` (the `errstate` check), and test that it appears. If
  rearranging the maths avoids it, do that. If it means bad input, raise `ValueError` at the
  boundary. Never `np.seterr` or a `warnings` filter in the package.

## 7. Tests

[test.md](test.md), in Python:

- pytest runs with `--strict-markers` and `--import-mode=importlib`, and every warning but a
  `DeprecationWarning` is an error.
- Fixtures live in the `conftest.py` of the folder that uses them; tests write only under
  `tmp_path`.
- Floats are compared with `np.testing.assert_allclose`: `rtol`, and `atol` near zero.
- Every draw comes from one `np.random.default_rng(<seed>)` made in a fixture.
- Property tests use `hypothesis`; a test of an optional backend starts with
  `pytest.importorskip`.
- Find slow tests with `pytest -m "not slow" --durations=20`.
