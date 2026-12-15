"""mechanical/P-303 — Darcy friction factor for flow in a round pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-303"
RE_LAMINAR = 2000.0  # below this the flow is laminar (lower edge of Moody's critical zone)
RE_TURBULENT = 4000.0  # above this the flow is turbulent (upper edge of the critical zone)
METHODS = ("colebrook", "churchill", "swamee_jain", "haaland", "serghides")

COLEBROOK = Source(
    title="Colebrook, C. F., Turbulent flow in pipes, with particular reference to the transition region "
    "between the smooth and rough pipe laws, J. Inst. Civil Engineers 11 (1939) 133–156",
    license_status="method_cited",
    note="The implicit equation 1/√f = −2·log10(ε/(3.7·d) + 2.51/(Re·√f)).",
)
MOODY = Source(
    title="Moody, L. F., Friction factors for pipe flow, Trans. ASME 66 (1944) 671–684",
    license_status="method_cited",
    note="Laminar law f = 64/Re, the critical zone between Re 2000 and 4000, and the chart of the Colebrook "
    "equation up to a relative roughness of 0.05.",
)
CHURCHILL = Source(
    title="Churchill, S. W., Friction-factor equation spans all fluid-flow regimes, Chemical Engineering 84 "
    "(7 Nov 1977) 91–92",
    license_status="method_cited",
    note="One explicit formula for laminar, transitional and turbulent flow. Written here for the Darcy factor "
    "(the paper gives the Fanning factor, a quarter of it).",
)
SWAMEE_JAIN = Source(
    title="Swamee, P. K. and Jain, A. K., Explicit equations for pipe-flow problems, J. Hydraulics Division "
    "ASCE 102 (1976) 657–664",
    license_status="method_cited",
    note="Explicit approximation, stated for 5000 ≤ Re ≤ 1e8 and 1e-6 ≤ ε/d ≤ 1e-2.",
)
HAALAND = Source(
    title="Haaland, S. E., Simple and explicit formulas for the friction factor in turbulent pipe flow, "
    "J. Fluids Engineering 105 (1983) 89–90",
    license_status="method_cited",
    note="Explicit approximation 1/√f = −1.8·log10((ε/(3.7·d))^1.11 + 6.9/Re).",
)
SERGHIDES = Source(
    title="Serghides, T. K., Estimate friction factor accurately, Chemical Engineering 91 (5 Mar 1984) 63–64",
    license_status="method_cited",
    note="Three-step explicit approximation to the Colebrook equation, accurate to a small fraction of a percent.",
)


def colebrook(re: float, rr: float) -> float:
    """Darcy friction factor from the Colebrook equation, solved by Newton iteration on x = 1/√f."""
    x = -1.8 * math.log10((rr / 3.7) ** 1.11 + 6.9 / re)  # Haaland start
    for _ in range(50):
        arg = rr / 3.7 + 2.51 * x / re
        g = x + 2.0 * math.log10(arg)
        dg = 1.0 + 2.0 * 2.51 / (re * arg * math.log(10.0))
        step = g / dg
        x -= step
        if abs(step) < 1.0e-14 * abs(x):
            break
    return 1.0 / (x * x)


def churchill(re: float, rr: float) -> float:
    a = (2.457 * math.log(1.0 / ((7.0 / re) ** 0.9 + 0.27 * rr))) ** 16
    b = (37530.0 / re) ** 16
    return 8.0 * ((8.0 / re) ** 12 + (a + b) ** -1.5) ** (1.0 / 12.0)


def swamee_jain(re: float, rr: float) -> float:
    return 0.25 / math.log10(rr / 3.7 + 5.74 / re**0.9) ** 2


def haaland(re: float, rr: float) -> float:
    return (-1.8 * math.log10((rr / 3.7) ** 1.11 + 6.9 / re)) ** -2


def serghides(re: float, rr: float) -> float:
    a = -2.0 * math.log10(rr / 3.7 + 12.0 / re)
    b = -2.0 * math.log10(rr / 3.7 + 2.51 * a / re)
    c = -2.0 * math.log10(rr / 3.7 + 2.51 * b / re)
    return (a - (b - a) ** 2 / (c - 2.0 * b + a)) ** -2


TURBULENT = {
    "colebrook": colebrook,
    "churchill": churchill,
    "swamee_jain": swamee_jain,
    "haaland": haaland,
    "serghides": serghides,
}


def friction_factor(re: float, rr: float, method: str, ctx) -> float:
    """Darcy friction factor with the regime rules shared by the piping calculations.

    Laminar flow (Re < 2000) uses 64/Re whatever the method, except Churchill's formula, which already
    contains the laminar law. In the critical zone the chosen turbulent formula is used and a warning says so.
    """
    if method == "churchill":
        f = churchill(re, rr)
    elif re < RE_LAMINAR:
        return 64.0 / re
    else:
        f = TURBULENT[method](re, rr)
    if RE_LAMINAR <= re <= RE_TURBULENT:
        ctx.warn(
            "critical_zone",
            f"Re = {re:.0f} lies in the critical zone between {RE_LAMINAR:.0f} and {RE_TURBULENT:.0f}, where the "
            "flow may be laminar or turbulent and the friction factor is not well defined. "
            + (
                "Churchill's formula interpolates through this zone."
                if method == "churchill"
                else f"The turbulent value is returned, which is the higher one; the laminar value would be "
                f"{64.0 / re:.4f}."
            ),
        )
    if method == "swamee_jain" and re > RE_TURBULENT and not (5000.0 <= re <= 1.0e8 and 1.0e-6 <= rr <= 1.0e-2):
        ctx.warn(
            "outside_correlation_range",
            "The Swamee-Jain formula was stated for 5000 ≤ Re ≤ 1e8 and 1e-6 ≤ ε/d ≤ 1e-2; these inputs lie "
            "outside it. Use colebrook or serghides instead.",
        )
    return f


METHOD_PARAM = Param(
    "method",
    "Friction factor formula for turbulent flow: colebrook (implicit, solved by iteration), churchill (all "
    "regimes in one formula), swamee_jain, haaland or serghides (explicit approximations).",
    kind="choice",
    choices=METHODS,
    default="colebrook",
    default_reason="the Colebrook equation is the one the Moody chart plots and the reference the explicit "
    "formulas approximate",
)


def _formula(v, ctx):
    re, rr, method = v["reynolds_number"], v["relative_roughness"], v["method"]
    f = friction_factor(re, rr, method, ctx)
    return {
        "darcy_friction_factor": f,
        "fanning_friction_factor": f / 4.0,
        "laminar_friction_factor": 64.0 / re,
        "colebrook_friction_factor": colebrook(re, rr) if re >= RE_LAMINAR else 64.0 / re,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Darcy friction factor (laminar, Colebrook and explicit formulas)",
        version="1.0.0",
        summary=(
            "Darcy friction factor for fully developed flow in a round pipe from the Reynolds number and the "
            "relative roughness. Laminar flow uses 64/Re; turbulent flow uses the Colebrook equation or, on "
            "request, the Churchill, Swamee-Jain, Haaland or Serghides explicit formula. A warning is given in "
            "the critical zone between Re 2000 and 4000. The Fanning factor (a quarter of the Darcy factor) is "
            "returned as well, because mixing the two is a common fourfold error."
        ),
        keywords=(
            "friction factor",
            "Darcy friction factor",
            "Moody chart",
            "Colebrook",
            "Colebrook-White",
            "Churchill",
            "Swamee-Jain",
            "Haaland",
            "Serghides",
            "Fanning friction factor",
            "摩擦系数",
            "沿程阻力系数",
            "莫迪图",
            "柯尔布鲁克",
        ),
        inputs=(
            Param(
                "reynolds_number",
                "Reynolds number based on the inside diameter and mean velocity (mechanical/P-301).",
                symbol="Re",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0e8,
                range_reason="the Moody chart and the correlations are supported by data up to about Re = 1e8.",
            ),
            Param(
                "relative_roughness",
                "Absolute roughness divided by inside diameter, ε/d (mechanical/P-106). Use 0 for a "
                "hydraulically smooth pipe.",
                symbol="ε/d",
                hard_min=0.0,
                hard_max=0.1,
                soft_max=0.05,
                range_reason="the Moody chart ends at ε/d = 0.05; rougher pipes are outside the data behind the "
                "Colebrook equation.",
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("darcy_friction_factor", "Darcy (Moody) friction factor, for h_f = f·(L/d)·v²/(2g).", "1", "f"),
            Output("fanning_friction_factor", "Fanning friction factor, f/4.", "1", "f_F"),
            Output("laminar_friction_factor", "64/Re, for comparison.", "1", intermediate=True),
            Output(
                "colebrook_friction_factor",
                "Colebrook value (64/Re when laminar), for comparison with an explicit formula.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "f = 64/Re  (Re < 2000)",
            "1/√f = −2·log10(ε/(3.7·d) + 2.51/(Re·√f))  (colebrook)",
            "f = 8·((8/Re)^12 + (A + B)^(−3/2))^(1/12), A = (2.457·ln(1/((7/Re)^0.9 + 0.27·ε/d)))^16, "
            "B = (37530/Re)^16  (churchill)",
            "f = 0.25/(log10(ε/(3.7·d) + 5.74/Re^0.9))²  (swamee_jain)",
            "1/√f = −1.8·log10((ε/(3.7·d))^1.11 + 6.9/Re)  (haaland)",
            "f = (A − (B − A)²/(C − 2·B + A))^(−2), A = −2·log10(ε/(3.7·d) + 12/Re), "
            "B = −2·log10(ε/(3.7·d) + 2.51·A/Re), C = −2·log10(ε/(3.7·d) + 2.51·B/Re)  (serghides)",
            "f_F = f/4",
        ),
        assumptions=(
            "Fully developed, steady, incompressible flow of a Newtonian fluid in a straight round pipe.",
            "Roughness of the commercial-pipe kind the Colebrook equation was fitted to.",
        ),
        limitations=(
            "Between Re 2000 and 4000 the regime is uncertain; the value returned there is a convention, not a "
            "prediction.",
            "Not for non-Newtonian fluids, for entrance lengths, for coils or for non-circular ducts without a "
            "hydraulic diameter.",
            "The explicit formulas differ from the Colebrook equation by up to a few percent; the Colebrook "
            "equation itself represents the data to within roughly ten to fifteen percent.",
        ),
        sources=(COLEBROOK, MOODY, CHURCHILL, SWAMEE_JAIN, HAALAND, SERGHIDES),
        related=("mechanical/P-301", "mechanical/P-106", "mechanical/P-304"),
        formula=_formula,
    )
)
