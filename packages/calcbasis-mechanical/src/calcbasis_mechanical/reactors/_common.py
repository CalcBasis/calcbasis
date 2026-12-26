"""Shared inputs, sources and relations of the chemical reactor calculations.

Units inside the formulas: concentrations in mol/L, times in min, rates in mol/(L·min), temperatures in °C as
declared and in K in the relations. A is the reactant that conversions refer to.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

ZERO = 273.15
GAS_CONSTANT = 8.31446261815324  # J/(mol·K), exact in the SI of 2019


def own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


def _fogler(section: str, url: str, note: str) -> Source:
    return Source(
        title="Elements of Chemical Reaction Engineering, web pages and lecture summaries of the author",
        publisher="H. S. Fogler, University of Michigan",
        license_status="method_cited",
        section=section,
        url=url,
        note=note,
    )


_LECTURES = (
    "https://public.websites.umich.edu/~elements/7e/powerpoints/2022lectures/Lecture%20Summaries_ChE%20344%20W2022.pdf"
)
LECTURE_RATES = _fogler("Lecture 3", _LECTURES, "Read for the Arrhenius equation in its two-point form.")
LECTURE_STOICHIOMETRY = _fogler(
    "Lecture 4", _LECTURES, "Read for the concentrations in terms of conversion with a change of volume."
)
LECTURE_REVERSIBLE = _fogler("Lecture 5", _LECTURES, "Read for the rate law of a reversible reaction.")
LECTURE_PRESSURE_DROP = _fogler(
    "Lecture 8", _LECTURES, "Read for the equation of the pressure along the catalyst with the parameter α."
)
LECTURE_SEMIBATCH = _fogler("Lecture 9", _LECTURES, "Read for the balances of the semi-batch reactor.")
LECTURE_SELECTIVITY = _fogler("Lecture 10", _LECTURES, "Read for the selectivity of reactions that run side by side.")
LECTURE_RATE_DATA = _fogler(
    "Lecture 11", _LECTURES, "Read for the differential and the integral method of finding the order of a reaction."
)
LECTURE_EQUILIBRIUM = _fogler(
    "Lectures 13 to 15", _LECTURES, "Read for the adiabatic heat balance, the equilibrium and cooling between beds."
)
LECTURE_STEADY_STATES = _fogler(
    "Lectures 17 and 18", _LECTURES, "Read for the heat balance of the cooled stirred tank and its steady states."
)
LECTURE_HOT_BATCH = _fogler("Lectures 19 and 20", _LECTURES, "Read for the heat balance of the batch reactor.")
CATALYSIS_CHAPTER = _fogler(
    "Chapter 10, summary",
    "https://websites.umich.edu/~elements/7e/10chap/summary.html",
    "Read for the rate laws with adsorption and for the decay laws of catalysts.",
)
DESIGN_EQUATIONS = _fogler(
    "Chapter 2, summary",
    "https://websites.umich.edu/~elements/7e/02chap/summary.html",
    "Read for the design equations of the batch, stirred tank, tubular and packed bed reactor in terms of conversion.",
)
RTD_CHAPTER = _fogler(
    "Chapter 13, distributions of residence times, examples 13-1 to 13-4",
    "https://public.websites.umich.edu/~essen/html/byconcept/chapter13.pdf",
    "Read as extracted text for the definitions, the ideal reactors and the numbers of the examples, which are used "
    "as verification cases.",
)
MODELS_CHAPTER = _fogler(
    "Chapter 14, models for nonideal reactors, example 14-2",
    "https://public.websites.umich.edu/~essen/html/byconcept/chapter14.pdf",
    "Read as extracted text for the tanks-in-series and the dispersion model and for the numbers of the example, which "
    "are used as verification cases.",
)
MOLE_BALANCE = own(
    "Mole balances from the stoichiometry of the reaction",
    "Derived from the conservation of the elements; no empirical constant is used.",
)
RATE_INTEGRAL = own(
    "Rate laws in the design equations, solved in closed form",
    "Derived by putting the rate law into the mole balance and integrating; no empirical constant is used.",
)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def nonnegative(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, **kwargs)


def fraction(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="1", symbol=symbol, hard_min=0.0, hard_max=1.0, **kwargs)


def temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description,
        unit="degC",
        symbol=symbol,
        hard_min=-ZERO,
        hard_min_exclusive=True,
        hard_max=5000.0,
        **kwargs,
    )


def scope_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{calc_id}: {text} No result is returned.", hint=hint)


def missing(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("missing_input", f"{calc_id}: {text}", hint=hint)


def one_of(calc_id: str, v, names: tuple[str, ...], required: bool = True) -> str | None:
    """The name of the one input that is given out of several that exclude each other."""
    given = [n for n in names if v[n] is not None]
    if len(given) > 1 or (required and not given):
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{calc_id}: give exactly one of {', '.join(names)}.",
            hint=f"Given: {', '.join(given) if given else 'none'}.",
        )
    return given[0] if given else None


def bisect(f, low: float, high: float, steps: int = 200) -> float:
    """Root of a rising function between two bounds."""
    for _ in range(steps):
        middle = (low + high) / 2.0
        if middle in (low, high):
            break
        if f(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def curve_integral(x: list[float], y: list[float], rule: str = "simpson") -> float:
    """Area below points with any spacing: straight lines, or parabolas through three points at a time.

    With an even number of points the last interval lies under the parabola through the last three points.
    """
    n = len(x)
    if n < 2:
        return 0.0
    if rule == "trapezoid" or n == 2:
        return sum((x[i + 1] - x[i]) * (y[i + 1] + y[i]) / 2.0 for i in range(n - 1))
    total = 0.0
    for i in range(0, n - 2, 2):
        a, b = x[i + 1] - x[i], x[i + 2] - x[i + 1]
        total += (a + b) / 6.0 * ((2.0 - b / a) * y[i] + (a + b) ** 2 / (a * b) * y[i + 1] + (2.0 - a / b) * y[i + 2])
    if n % 2 == 0:
        a, b = x[-2] - x[-3], x[-1] - x[-2]
        total += (
            y[-1] * (2.0 * b * b + 3.0 * a * b) / (6.0 * (a + b))
            + y[-2] * (b * b + 3.0 * a * b) / (6.0 * a)
            - y[-3] * b**3 / (6.0 * a * (a + b))
        )
    return total


def moment_integral(x: list[float], y: list[float], f, rule: str = "simpson") -> float:
    """Integral of f(x)·y over points of y. On straight lines it is exact for f up to the fourth power of x."""
    if rule == "simpson" and len(x) > 2:
        return curve_integral(x, [f(a) * b for a, b in zip(x, y, strict=True)])
    total, shift = 0.0, math.sqrt(0.15)
    for i in range(len(x) - 1):
        h = x[i + 1] - x[i]
        for place, weight in ((0.5 - shift, 5.0 / 18.0), (0.5, 4.0 / 9.0), (0.5 + shift, 5.0 / 18.0)):
            total += weight * h * f(x[i] + place * h) * (y[i] + place * (y[i + 1] - y[i]))
    return total


RULE = Param(
    "rule",
    "How the points are joined: parabolas (Simpson's rule for any spacing) or straight lines.",
    kind="choice",
    choices=("simpson", "trapezoid"),
    default="simpson",
    default_reason="more exact for smooth curves",
)


def rising(calc_id: str, values: list[float], name: str) -> None:
    if any(b <= a for a, b in zip(values, values[1:], strict=False)):
        raise CalcError("invalid_value", f"{calc_id}: {name} must rise from row to row.", hint="Sort the rows.")


def exp_or_zero(x: float) -> float:
    return math.exp(x) if x > -700.0 else 0.0


def fit_line(x: list[float], y: list[float]) -> tuple[float, float, float]:
    """Slope, intercept and r² of the line of best fit."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / sxx
    rest = sum((b - my - slope * (a - mx)) ** 2 for a, b in zip(x, y, strict=True))
    return slope, my - slope * mx, 1.0 - rest / syy if syy > 0.0 else 0.0


HEBEI = Source(
    title="DB13/T 5617-2022, Guidelines for the safety risk assessment of fine chemical reactions (local standard)",
    publisher="Market Supervision Administration of Hebei Province",
    license_status="method_cited",
    section="Tables 1 to 4",
    url="https://img67.huajx.com/4/20220920/637992838133637193818.pdf",
    note="Read as extracted text for the grades in tables 1 to 4. The risk matrix of figure 1 is a picture and was not "
    "read.",
)
