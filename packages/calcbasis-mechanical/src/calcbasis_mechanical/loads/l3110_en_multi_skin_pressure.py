"""mechanical/L-3110 — wind pressure on walls and roofs with two skins, EN 1991-1-4 7.2.10."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4

CALC_ID = "mechanical/L-3110"
MAX_GAP = 100.0  # mm, Note 2
ARRANGEMENTS = ("outer_permeable", "inner_permeable", "outer_more_rigid", "inner_more_rigid")


def skin_pressures(arrangement: str, external: float, internal: float) -> tuple[float, float | None]:
    """(outer, inner) net pressures by Note 2 of 7.2.10(3); None where the note gives no rule."""
    difference = external - internal
    if arrangement == "outer_permeable":
        return external * (2.0 / 3.0 if external > 0.0 else 1.0 / 3.0), difference
    if arrangement == "inner_permeable":
        return difference, internal / 3.0
    if arrangement == "outer_more_rigid":
        return difference, None
    return external, difference


def _formula(v, ctx):
    if v["gap"] >= MAX_GAP:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rules of Note 2 hold for a free distance below {MAX_GAP:g} mm, not {v['gap']:g} mm.",
            hint="Take the pressure on the more rigid skin as external minus internal pressure (Note 1).",
        )
    qe = v["velocity_pressure"]
    qi = qe if v["internal_velocity_pressure"] is None else v["internal_velocity_pressure"]
    we, wi = qe * v["external_coefficient"], qi * v["internal_coefficient"]
    outer, inner = skin_pressures(v["arrangement"], we, wi)
    out = {"outer_skin_pressure": outer, "external_pressure": we, "internal_pressure": wi, "total_pressure": we - wi}
    if inner is None:
        ctx.warn(
            "inner_skin_not_covered",
            "The code gives no rule for the inner skin when both skins are impermeable and the outer one is more rigid.",
        )
    else:
        out["inner_skin_pressure"] = inner
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on double-skin walls and roofs (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Net wind pressure on the outer and the inner skin of a wall or roof with two skins by the recommended "
            "rules of EN 1991-1-4 7.2.10, for closed cavity edges and a free distance below 100 mm: rainscreen "
            "cladding, permeable linings and two impermeable skins of different rigidity."
        ),
        keywords=(
            "EN 1991-1-4",
            "double skin",
            "rainscreen",
            "ventilated facade",
            "permeable cladding",
            "net pressure coefficient",
            "双层围护",
            "透气外层",
            "通风幕墙 欧标",
            "雨幕墙板",
        ),  # fmt: skip
        inputs=(
            Param(
                "arrangement",
                "outer_permeable: permeable outside, impermeable inside skin; inner_permeable: the reverse; "
                "outer_more_rigid or inner_more_rigid: both skins impermeable (openings below 0.1 %).",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
            Param(
                "velocity_pressure",
                "Peak velocity pressure at the external reference height.",
                unit="kN/m^2",
                symbol="q_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "external_coefficient",
                "External pressure coefficient, positive towards the surface.",
                symbol="c_pe",
                hard_min=-5.0,
                hard_max=1.5,
            ),
            Param(
                "internal_coefficient",
                "Internal pressure coefficient (mechanical/L-3109).",
                symbol="c_pi",
                hard_min=-1.5,
                hard_max=1.5,
            ),
            Param(
                "gap",
                "Free distance between the skins; insulation without airflow counts as part of a skin.",
                unit="mm",
                symbol="g",
                hard_min=0.0,
            ),
            Param(
                "internal_velocity_pressure",
                "Peak velocity pressure at the internal reference height, when it differs.",
                unit="kN/m^2",
                symbol="q_p,i",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("outer_skin_pressure", "Net pressure on the outer skin, positive inwards.", "kN/m^2", "w_outer"),
            Output("inner_skin_pressure", "Net pressure on the inner skin, positive inwards.", "kN/m^2", "w_inner"),
            Output("external_pressure", "External wind pressure.", "kN/m^2", "w_e"),
            Output("internal_pressure", "Internal wind pressure.", "kN/m^2", "w_i"),
            Output("total_pressure", "Net pressure on the whole wall or roof.", "kN/m^2", "w_e − w_i"),
        ),
        formulas=(
            "w_e = q_p c_pe, w_i = q_p,i c_pi",
            "outer skin permeable: w_outer = 2/3 w_e (pressure) or 1/3 w_e (suction), w_inner = w_e − w_i",
            "inner skin permeable: w_outer = w_e − w_i, w_inner = 1/3 w_i",
            "both impermeable: more rigid skin w_e − w_i; a softer outer skin takes w_e",
        ),
        assumptions=(
            "The edges of the layer between the skins are air tight (Figure 7.14(a)) and the openings of a permeable "
            "skin are about evenly spread.",
        ),
        limitations=(
            "Not for cavities open to another face of the building (Figure 7.14(b)).",
            "The two skin pressures do not act together; each is for the design of its own skin.",
        ),
        sources=(
            en1991_1_4(
                "7.2.10(2), (3) and Notes 1 and 2, Figure 7.14",
                "First-approximation rules c_p,net = 2/3 c_pe, 1/3 c_pe, c_pe − c_pi and 1/3 c_pi; permeability limit "
                "0.1 %; free distance below 100 mm.",
            ),
        ),
        related=("mechanical/L-3109", "mechanical/L-3102"),
        formula=_formula,
    )
)
