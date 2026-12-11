# Testing

Numerical code does not crash when it is wrong; it returns a plausible number. A test exists to
catch that, and these rules keep a suite that does. Run tests strictly: unknown markers fail,
and every warning but a deprecation is an error.

## 1. Where tests live

The tests mirror the package: one test module per module, a folder per subpackage, and the
scripts' tests apart; within a module, tests are grouped by kind. Checks that span the package
(every module documents its API, every guide page example runs) sit in one module of their own;
speed budgets in another.

- **A test is named by the property it asserts**: `test_inverse_fourth_power_scaling`, not
  `test_received_power_2`.
- **The kinds**: component identities, closed-form benchmarks, end-to-end, stability and
  performance.
- **Fixtures live beside the tests that use them.**

## 2. What a test checks against

Best first:

1. **Closed form**: an input on an exact grid point, a null at a computable angle, a known
   ratio at a known scale.
2. **Independent re-derivation** of the textbook expression in the test, citing it. Two of our
   own implementations that share a core are not independent: keep one test against an
   independent reference. Code implementing a cited reference reproduces one of its worked
   examples.
3. **Invariants**: conservation, linearity, symmetry, monotonicity (good with property-based
   testing).
4. **Golden data**, last: it proves behaviour did not change, never that it is right.
   - **Only where no analytic truth exists**, in one folder of golden files; have a hook
     block binary data anywhere else.
   - **A fingerprint, not a baseline**: kilobytes, not megabytes; a derived statistic (a peak
     position, a count) over a raw array.
   - **Recreated from a seed** by one script. Regenerating it is a behaviour change with its own
     commit.

## 3. Writing a test

- **Compare floats with a tolerance you can justify.** Never `==`: a relative tolerance (and an
  absolute one near zero) and a comment saying why: about `1e-12` for a few float64 operations,
  `1e-10`…`1e-8` for an FFT round trip or linear algebra, `1e-6` for an iterative estimator.
  Near a null a relative tolerance means nothing: assert the null is far below the peak.
- **Give a Monte Carlo statistic a confidence interval**, not a tolerance, and size the run from
  the error it must detect (about 100 expected events). Example: the design false-alarm rate
  lies inside the Clopper–Pearson interval of the measured rate.
- **Never loosen a tolerance or change a seed to pass.** With a fixed seed a test always passes
  or always fails, so a new failure means the code changed: find out why. A tolerance change is
  justified in the commit body.
- **Seed once, in a fixture.** Every draw comes from one generator made in a fixture. Fixtures
  build and do not assert, and are named for the case ("nominal sensor, low noise", not
  `params1`). Tests write only under a temporary folder.
- **Use property-based testing when a property holds over a domain**, bounded to sensible values.
- **A regression test goes in first** and fails for the right reason before the fix.

## 4. Running the suite

The fast suite leaves out the slow tests and runs before every push; CI runs them all. A test
over about a second is marked slow and says why in its docstring or a comment above the marker.
If tests share an expensive fixture, mark them all, or the fixture still runs in the fast suite.
Find candidates by listing the slowest tests.

Coverage finds questions; it has no threshold. What must hold: every public function has a
test against known-correct values, every error a function raises is triggered, and every edge
case its docstring names is tested.

## 5. Judging a test

A reviewer asks these of each test, and a writer asks them first.

### 5.1 What earns a place

1. **It names the bug it catches**, in one docstring sentence.
2. **It is the cheapest test that catches it**: deterministic before Monte Carlo, unit before
   pipeline.
3. **It tests our code**, not the FFT of the array library or a statistics library's quantile.
4. **It fits the budget**: unmarked tests run in well under a second.
5. **Its setup makes physical sense**: plausible values that could coexist, an input suited to
   what is measured, a wrap-around test whose value actually wraps.

Not tests: whole-curve reproductions (notebooks), demos, features that do not exist yet.

### 5.2 Ways a test passes for the wrong reason

- Symmetric inputs hide an asymmetric bug: make the gains, coordinates or delays unequal.
- The assertion runs over an empty set (`all([])` is true): assert it is non-empty.
- The bound is looser than the bug: assert the exact value, the closed form.
- The identity holds by construction: compare with something that shares no code.
- Two quantities coincide in the fixture (`time_s = arange(n)` is also the index).
- The geometry makes the effect vanish: choose one where it is large.
- A wrapping axis is tested only at a grid point: test a fraction of a step inside the edge,
  and across it.
- Only "something happened" is asserted: assert the data, with non-default arguments.

Break the behaviour on purpose and check that the test goes red.

### 5.3 Pruning a suite

Each test is **sound** (keep), **redundant** (a kept test catches its bug, or it tests a
library: delete), **weak** (unconvincing setup or assertion: rewrite) or **wrong** (asserts
something untrue: fix, and say what it hid). Every deletion names its survivor; coverage does
not drop; a sample of deletions is checked by breaking what they guarded.
