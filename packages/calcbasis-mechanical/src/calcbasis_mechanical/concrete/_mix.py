"""Sources for concrete mixes and for the acceptance of concrete strength."""

from __future__ import annotations

from calcbasis import Param

from ..foundations._gb import _LIBRARY, _MOHURD, _read

jgj55 = _read(
    "JGJ 55-2011, Specification for mix proportion design of ordinary concrete",
    _MOHURD,
    2011,
    _LIBRARY + "91e0a39fd0.html",
)
gb50107 = _read(
    "GB/T 50107-2010, Standard for evaluation of concrete compressive strength",
    _MOHURD,
    2010,
    _LIBRARY + "e3f47f56ce.html",
)
SCOPE_MIX = "Follows JGJ 55-2011. The result is the first trial mix; trial batches must confirm it (chapter 6)."
SCOPE_ACCEPT = "Follows GB/T 50107-2010, with cubes of 150 mm at 28 days or at the age set by the design."
CUBE = Param(
    "cube_strength",
    "Strength grade of the concrete, for example 30 for C30.",
    unit="MPa",
    symbol="f_cuk",
    hard_min=10.0,
    hard_max=100.0,
)
