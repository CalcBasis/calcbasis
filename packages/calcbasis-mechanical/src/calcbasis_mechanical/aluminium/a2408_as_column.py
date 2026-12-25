"""mechanical/A-2408 — aluminium columns to AS/NZS 1664.1."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, choice, load, need, outside, passes, positive

CALC_ID = "mechanical/A-2408"
YOUNG = 7.0e4
YIELD_FACTOR, CRIPPLING_FACTOR = 0.95, 0.85
BOTH_EDGES = 1.6


def _constants(v, name, reference):
    """B and D: for tempers O, H, T1 to T4 from the yield strength, for T5 to T9 as entered."""
    lead = v[f"{name}_intercept"]
    if v["temper"] == "aged" or lead is not None:
        return need(v, f"{name}_intercept", "A temper T5 to T9"), need(v, f"{name}_slope", "This temper")
    strength = v["compressive_yield"]
    lead = strength * (1.0 + reference(strength))
    return lead, lead / 20.0 * sqrt(6.0 * lead / YOUNG)


def _formula(v, ctx):
    strength = v["compressive_yield"]
    lead, slope = _constants(v, "column", lambda f: sqrt(f / 6900.0))
    crossing = (0.41 if v["temper"] == "aged" else 2.0 / 3.0) * lead / slope
    scale = pi * sqrt(YOUNG / strength)
    slenderness = v["effective_length"] / v["radius_of_gyration"] / scale
    first, second = max(0.0, (lead - strength) / (slope * scale)), crossing / scale
    factor = min(1.0 - 0.21 * slenderness, 0.95) if slenderness <= 1.2 else min(0.14 * slenderness + 0.58, 0.95)
    if slenderness <= first:
        stress = strength
    elif slenderness < second:
        stress = min(strength, lead - slope * scale * slenderness)
    else:
        stress = strength / slenderness**2
    member = factor * stress
    out = {
        "slenderness": slenderness,
        "first_limit": first,
        "second_limit": second,
        "capacity_factor": factor,
        "member_stress": member,
    }
    design = member
    if v["wall_width"] is not None:
        ratio = v["wall_width"] / need(v, "wall_thickness", "The check of the wall")
        lead, slope = _constants(v, "plate", lambda f: f ** (1.0 / 3.0) / 14.5)
        low = max(0.0, (lead - YIELD_FACTOR * strength / CRIPPLING_FACTOR) / (BOTH_EDGES * slope))
        high = (0.35 if v["temper"] == "aged" else 0.5) * lead / (BOTH_EDGES * slope)
        if ratio > high * (1.0 + EPS):
            raise outside(
                CALC_ID, f"the wall is thinner than the rule covers (b/t up to {high:.0f}).", "Use a thicker wall."
            )
        out["wall_stress"] = (
            YIELD_FACTOR * strength
            if ratio <= low
            else min(YIELD_FACTOR * strength, CRIPPLING_FACTOR * (lead - BOTH_EDGES * slope * ratio))
        )
        design = min(member, out["wall_stress"])
    else:
        ctx.warn("wall_not_checked", "Local buckling of the walls is not checked.")
    out |= {"design_stress": design, "capacity": design * v["area"] / 1.0e3}
    if v["force"] is not None:
        out["utilization"] = v["force"] / out["capacity"]
        passes(ctx, out["utilization"], "The column")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium column (Australian and New Zealand code AS/NZS 1664.1)",
        version="1.0.0",
        summary=(
            "Design compression of an aluminium column by AS/NZS 1664.1:1997, limit state design: flexural buckling with its "
            "capacity factor and local buckling of a wall held along both edges."
        ),
        keywords=(
            "AS/NZS 1664.1 aluminium column",
            "Australian aluminium code compression capacity phi FL",
            "AS 1664 aluminium strut limit state",
            "New Zealand aluminium column buckling",
            "澳标 铝合金 受压构件",
            "澳大利亚规范 铝柱 屈曲",
        ),
        inputs=(
            choice(
                "temper",
                "Temper: other (O, H, T1 to T4 and metal beside welds) or aged (T5 to T9, which needs its buckling constants).",
                "other",
                "aged",
            ),
            positive(
                "compressive_yield", "Compressive yield strength; for a welded member the welded value.", "MPa", "F_cy"
            ),
            positive("effective_length", "Effective length k·L for the checked axis.", "mm", "L_e"),
            positive("radius_of_gyration", "Radius of gyration for that axis.", "mm", "r"),
            positive("area", "Area of the section.", "mm**2", "A"),
            positive("wall_width", "Clear width of the widest wall held along both edges.", "mm", "b", required=False),
            positive("wall_thickness", "Thickness of that wall.", "mm", "t", required=False),
            positive(
                "column_intercept", "Buckling constant B_c of table 3.3 for columns.", "MPa", "B_c", required=False
            ),
            positive("column_slope", "Buckling constant D_c.", "MPa", "D_c", required=False),
            positive("plate_intercept", "Buckling constant B_p for flat plates.", "MPa", "B_p", required=False),
            positive("plate_slope", "Buckling constant D_p.", "MPa", "D_p", required=False),
            load("force", "Factored compression.", "kN", "N_c", required=False),
        ),
        outputs=(
            Output("capacity", "Design compression that the column can carry.", "kN", "N_d"),
            Output("design_stress", "Lower of the two design stresses.", "MPa", "F_d"),
            Output("member_stress", "Design stress for buckling of the column.", "MPa", "F_L"),
            Output("wall_stress", "Design stress for buckling of the wall.", "MPa", "F_w"),
            Output("slenderness", "Slenderness of the column in the form of the code.", "1", "λ", intermediate=True),
            Output("first_limit", "Up to this slenderness the yield strength counts.", "1", "S_1", intermediate=True),
            Output("second_limit", "From this slenderness on the column is elastic.", "1", "S_2", intermediate=True),
            Output("capacity_factor", "Capacity factor.", "1", "φ_cc"),
            Output("utilization", "Compression over the capacity.", "1", "U"),
        ),
        formulas=(
            "λ = L_e/(π·r)·sqrt(F_cy/E), E = 70 000 MPa",
            "φ_cc = min(1 − 0.21·λ, 0.95) for λ ≤ 1.2, min(0.14·λ + 0.58, 0.95) above",
            "B_c = F_cy·(1 + sqrt(F_cy/6900)), D_c = B_c/20·sqrt(6·B_c/E) (other)",
            "S_1 = (B_c − F_cy)/D, D = π·D_c·sqrt(E/F_cy); S_2 = C_c/(π·sqrt(E/F_cy)), C_c = 2·B_c/(3·D_c) or 0.41·B_c/D_c",
            "F_L = φ_cc·F_cy (λ ≤ S_1), φ_cc·(B_c − D·λ), φ_cc·F_cy/λ² (λ ≥ S_2)",
            "B_p = F_cy·(1 + F_cy^(1/3)/14.5), D_p = B_p/20·sqrt(6·B_p/E) (other)",
            "F_w = min(0.95·F_cy, 0.85·(B_p − 1.6·D_p·b/t))",
            "F_d = min(F_L, F_w), N_d = F_d·A, U = N_c/N_d",
        ),
        assumptions=(
            "Follows AS/NZS 1664.1:1997 as a published design report applies it. The code itself was not read.",
            "The formulas for the constants give all values that the report prints for 1100-H12.",
            "The report shows the first two ranges. The elastic range uses Euler's stress with the same capacity factor.",
        ),
        limitations=(
            "Torsional buckling and buckling of open sections, outstands and round walls are not covered.",
            "For T5 to T9 enter the constants of table 3.3(D) of the code. They could not be read.",
            "Amendment 1 of the code was not compared.",
        ),
        sources=(
            Source(
                title="AS/NZS 1664.1:1997 aluminium member design report (worked example, 1100-H12 rectangular tube)",
                publisher="SkyCiv",
                license_status="method_cited",
                section="Clauses 3.4.8 and 3.4.10.1, table 3.3(C), as applied in the report",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-2301", "mechanical/A-2302", "mechanical/A-1606"),
        formula=_formula,
    )
)
