"""mechanical/L-6205 — vertical structural irregularities, ASCE 7-02 Table 9.5.2.3.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6205"

EPS = 1e-9


def ratios(rows):
    """Worst ratios of neighbouring storeys: stiffness to above, to the mean of three above, mass, width, strength."""
    n = len(rows)
    stiffness = min(rows[i]["stiffness"] / rows[i + 1]["stiffness"] for i in range(n - 1))
    mean = [3.0 * rows[i]["stiffness"] / sum(r["stiffness"] for r in rows[i + 1 : i + 4]) for i in range(n - 3)]
    mass = []
    for i in range(n - 1):
        low, high = rows[i]["weight"], rows[i + 1]["weight"]
        if i == n - 2 and high < low:
            continue  # a roof lighter than the floor below does not count
        mass.append(max(low, high) / min(low, high))
    width = max(
        max(rows[i]["width"], rows[i + 1]["width"]) / min(rows[i]["width"], rows[i + 1]["width"]) for i in range(n - 1)
    )
    strength = min(rows[i]["strength"] / rows[i + 1]["strength"] for i in range(n - 1))
    return stiffness, min(mean) if mean else None, max(mass) if mass else 1.0, width, strength


def _formula(v, ctx):
    warn_edition(ctx)
    stiffness, mean, mass, width, strength = ratios(v["storeys"])
    average = 1.0 if mean is None else mean
    count = 0
    if stiffness < 0.6 - EPS or average < 0.7 - EPS:
        count += 1
        ctx.warn("extreme_soft_storey", "Type 1b, extreme soft storey: not permitted in categories E and F.")
    elif stiffness < 0.7 - EPS or average < 0.8 - EPS:
        count += 1
        ctx.warn("soft_storey", "Type 1a, soft storey.")
    if mass > 1.5 + EPS:
        count += 1
        ctx.warn("mass", "Type 2, weight (mass) irregularity.")
    if width > 1.3 + EPS:
        count += 1
        ctx.warn("geometry", "Type 3, vertical geometric irregularity.")
    if v["in_plane_offset"] == "yes":
        count += 1
        ctx.warn("in_plane_offset", "Type 4, in-plane discontinuity: supporting members need the special seismic load.")
    if strength < 0.8 - EPS:
        count += 1
        ctx.warn("weak_storey", "Type 5, weak storey: not permitted in categories E and F.")
        if strength < 0.65 - EPS:
            ctx.warn(
                "weak_storey_height",
                "Below 65 % the building is limited to 2 storeys or 9 m, unless the storey resists Ω_0 times the design force.",
            )
    out = {
        "irregularity_count": float(count),
        "stiffness_ratio": stiffness,
        "mass_ratio": mass,
        "width_ratio": width,
        "strength_ratio": strength,
    }
    if mean is not None:
        out["mean_stiffness_ratio"] = mean
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vertical irregularities of a building for earthquake loads (ASCE 7-02)",
        version="1.0.0",
        summary="Check of a building against the vertical structural irregularities of ASCE 7-02: soft and extreme soft storey, mass, geometry, in-plane discontinuity and weak storey.",
        keywords=(
            "ASCE 7-02",
            "vertical irregularity",
            "soft storey",
            "soft story",
            "weak storey",
            "mass irregularity",
            "70 % of the stiffness",
            "in-plane discontinuity",
            "美标地震",
            "竖向不规则",
            "软弱层",
            "薄弱层",
        ),
        inputs=(
            Param(
                "storeys",
                "Storeys from the bottom to the top.",
                kind="table",
                min_rows=2,
                max_rows=100,
                fields=(
                    Param(
                        "stiffness",
                        "Lateral stiffness of the storey.",
                        unit="kN/mm",
                        symbol="k_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "weight",
                        "Effective seismic weight of the storey.",
                        unit="kN",
                        symbol="w_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "width",
                        "Horizontal dimension of the lateral-force-resisting system.",
                        unit="m",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "strength",
                        "Lateral strength of the storey.",
                        unit="kN",
                        symbol="V_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "in_plane_offset",
                "In-plane offset of a lateral element greater than its length, or an element that is less stiff in the storey below.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Elements run through.",
            ),
        ),
        outputs=(
            Output(
                "irregularity_count", "Number of irregularity types found; 0 means regular over the height.", "1", "n"
            ),
            Output("stiffness_ratio", "Smallest stiffness ratio to the storey above.", "1", "k_i/k_i+1"),
            Output(
                "mean_stiffness_ratio",
                "Smallest stiffness ratio to the mean of the three storeys above.",
                "1",
                "k_i/k_avg",
            ),
            Output("mass_ratio", "Largest weight ratio of neighbouring storeys.", "1", "w_i/w_j"),
            Output("width_ratio", "Largest width ratio of neighbouring storeys.", "1", "b_i/b_j"),
            Output("strength_ratio", "Smallest strength ratio to the storey above.", "1", "V_i/V_i+1"),
        ),
        formulas=(
            "1a: k_i < 0.7 k_i+1 or < 0.8 k_avg; 1b: < 0.6 k_i+1 or < 0.7 k_avg",
            "2: w_i > 1.5 w_j of a neighbouring storey",
            "3: b_i > 1.3 b_j of a neighbouring storey",
            "5: V_i < 0.8 V_i+1",
        ),
        assumptions=("A roof that is lighter than the floor below does not count as mass irregularity.",),
        limitations=(
            "Types 1a, 1b and 2 do not apply where no storey drift ratio exceeds 130 % of that of the storey above, to one-storey buildings, and to two-storey buildings in categories A to D; check this first.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.2.3.3, 9.5.2.6.2.4, Table 9.5.2.3.3", "Limits of the vertical irregularities and their exceptions."
            ),
        ),
        related=(
            "mechanical/L-6204",
            "mechanical/L-6206",
        ),
        formula=_formula,
    )
)
