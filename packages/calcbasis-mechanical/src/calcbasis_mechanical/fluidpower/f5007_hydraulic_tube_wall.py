"""mechanical/F-5007 — wall and allowable pressure of a hydraulic steel tube."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

HANSA_BENT_TUBES = Source(
    title="Hydraulic pipelines: dimension correctly, avoid cracks in bent pipes",
    publisher="HANSA-FLEX",
    license_status="method_cited",
    url="https://www.hansa-flex.de/en/magazine/details/"
    "hydraulic-pipelines-dimension-correctly-avoid-cracks-in-bent-pipes/",
    note="Read for the advice to raise the wall of a straight tube by a factor of 1.2 for a bend with a radius of two "
    "diameters, and for usual bending radii of 1.5 to 3 diameters. The derivation here gives 1.25.",
)
TUBE_STRESS = Source(
    title="CalcBasis derivation: thick tube with closed ends at first yield, and thinning in a bend",
    license_status="own_derivation",
    note="Stresses of Lamé at the inside, joined by the shape change energy (von Mises). The outside of a bend is stretched "
    "by R + D/2 over R at constant volume.",
)

CALC_ID = "mechanical/F-5007"


def _formula(v, ctx):
    outer, nominal = v["outside_diameter"], v["wall"]
    if 2.0 * nominal >= outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall fills the whole tube. No result is returned.",
            hint="The wall must be thinner than half the outside diameter.",
        )
    keep = 1.0 - v["wall_tolerance"]
    bend = v["bend_radius"]
    if bend is not None and bend < outer / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bend radius is smaller than half the diameter. No result is returned.",
            hint="bend_radius is measured to the middle line of the tube, such as 2 to 3 diameters.",
        )
    thinning = 1.0 if bend is None else bend / (bend + outer / 2.0)
    allowance = v["corrosion_allowance"]
    stress = v["yield_strength"] / v["safety_factor"]  # MPa

    def allowed(wall: float) -> float:
        inner = outer - 2.0 * wall
        return 10.0 * stress * (outer**2 - inner**2) / (math.sqrt(3.0) * outer**2)

    straight = nominal * keep - allowance
    bent = nominal * keep * thinning - allowance
    if bent <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nothing is left of the wall. No result is returned.",
            hint="Reduce corrosion_allowance or take a thicker tube.",
        )
    pressure = v["pressure"]
    out = {
        "least_wall": straight,
        "wall_in_bend": bent,
        "allowed_pressure": allowed(bent),
        "allowed_pressure_straight": allowed(straight),
        "inside_diameter": outer - 2.0 * nominal,
    }
    if pressure is not None:
        out["use"] = pressure / out["allowed_pressure"]
        share = math.sqrt(3.0) * pressure / (10.0 * stress)
        if share < 1.0:
            needed = outer / 2.0 * (1.0 - math.sqrt(1.0 - share))
            out["needed_wall"] = (needed + allowance) / (keep * thinning)
        if out["use"] > 1.0 + 1e-9:
            ctx.warn("wall_too_thin", "The tube does not carry this pressure with the safety you ask for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic steel tube: wall and allowable pressure, with tolerance and bends",
        version="1.0.0",
        summary=(
            "Allowable pressure of a hydraulic steel tube from its yield strength and your safety factor, with "
            "the wall that is really left after the tolerance of the maker, the thinning on the outside of a bend "
            "and corrosion, and the wall a given pressure needs."
        ),
        keywords=(
            "hydraulic steel tube wall thickness",
            "hydraulic tubing allowable pressure bend",
            "tube wall thinning bend hydraulic",
            "E235 tube pressure rating",
            "hydraulic pipe wall tolerance",
            "液压钢管 壁厚",
            "液压钢管 许用压力",
            "液压钢管 弯管 壁厚",
            "精密钢管 耐压 E235",
            "液压硬管 壁厚 公差",
        ),
        inputs=(
            positive("outside_diameter", "Outside diameter of the tube.", "mm", "D_a"),
            positive("wall", "Nominal wall.", "mm", "t"),
            positive("yield_strength", "Yield strength of the tube, for example 235 MPa for E235.", "MPa", "R_e"),
            Param(
                "safety_factor",
                "Safety against yield you choose; higher for a pulsating pressure.",
                symbol="S",
                hard_min=1.0,
            ),
            Param(
                "wall_tolerance",
                "Share by which the wall can be thinner than nominal.",
                symbol="c_1",
                required=False,
                default=0.1,
                default_reason="10 % as for small cold drawn tubes",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "bend_radius",
                "Radius of the tightest bend, to the middle line; leave out for a straight tube.",
                "mm",
                "R",
                required=False,
            ),
            Param(
                "corrosion_allowance",
                "Wall you give up to corrosion.",
                unit="mm",
                symbol="c_2",
                required=False,
                default=0.0,
                default_reason="oil inside and paint outside",
                hard_min=0.0,
            ),
            positive("pressure", "Highest working pressure.", "bar", "p", required=False),
        ),
        outputs=(
            Output("allowed_pressure", "Allowable pressure of the tube with its bend.", "bar", "p_a"),
            Output("allowed_pressure_straight", "Allowable pressure of the straight tube.", "bar", "p_a0"),
            Output("least_wall", "Thinnest wall of the straight tube.", "mm", "t_0"),
            Output("wall_in_bend", "Thinnest wall on the outside of the bend.", "mm", "t_b"),
            Output("inside_diameter", "Nominal bore.", "mm", "D_i"),
            Output("use", "Working pressure over the allowable one.", "1", "x"),
            Output("needed_wall", "Nominal wall this pressure needs.", "mm", "t_n"),
        ),
        formulas=(
            "t_0 = t·(1 − c_1) − c_2, D_i = D_a − 2·t",
            "t_b = t·(1 − c_1)·k − c_2, k = R/(R + D_a/2)",
            "p_a = R_e/(S·√3)·[1 − (1 − 2·t_b/D_a)²], p_a0 the same with t_0",
            "x = p/p_a",
            "t_n = {D_a/2·[1 − √(1 − √3·p·S/R_e)] + c_2}/[(1 − c_1)·k]",
        ),
        assumptions=(
            (
                "The pressure is steady, the tube seamless and its ends closed by the load of the pressure. The "
                "bend is drawn without loss of volume."
            ),
        ),
        limitations=(
            (
                "This is not the method of DIN 2413 or EN 13480: those were not read. Codes with fixed factors "
                "are in mechanical/P-201 and mechanical/P-206."
            ),
            (
                "The straight tube formula is used for the thin side of the bend, which is on the safe side "
                "there. The inside of a tight bend is thicker but carries more stress and is not checked."
            ),
            ("A pulsating pressure needs a fatigue check. Couplings often allow less than the tube."),
        ),
        sources=(
            TUBE_STRESS,
            HANSA_BENT_TUBES,
        ),
        related=(
            "mechanical/F-5002",
            "mechanical/F-5011",
            "mechanical/P-209",
            "mechanical/P-206",
        ),
        formula=_formula,
    )
)
