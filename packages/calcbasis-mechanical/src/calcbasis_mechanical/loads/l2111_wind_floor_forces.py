"""mechanical/L-2111 — floor forces, storey shears and diaphragm loads from wall pressures."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-2111"


def floor_forces(rows, width):
    """Force at the top of each storey: half of its own wall band and half of the band above."""
    bands = [r["height"] * (r["windward"] + r["leeward"]) * width for r in rows]
    return [b / 2.0 + (bands[i + 1] / 2.0 if i + 1 < len(bands) else 0.0) for i, b in enumerate(bands)], bands


def _formula(v, ctx):
    rows, width = v["storeys"], v["width"]
    level = int(v["level"])
    if level > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: floor {level} was asked for, but there are {len(rows)} storeys.",
            hint="Count the floors from 1, the top of the lowest storey, up to the roof.",
        )
    forces, bands = floor_forces(rows, width)
    if v["parapet_force"]:
        forces[-1] += v["parapet_force"]
    levels, z = [], 0.0
    for r in rows:
        z += r["height"]
        levels.append(z)
    total = sum(forces)
    n = level - 1
    below = levels[n] - rows[n]["height"]
    span = v["diaphragm_span"] or width
    load = forces[n] / width
    return {
        "floor_force": forces[n],
        "diaphragm_load": load,
        "diaphragm_moment": load * span**2 / 8.0,
        "diaphragm_reaction": load * span / 2.0,
        "storey_shear": sum(forces[n:]),
        "storey_moment": sum(f * (zi - below) for f, zi in zip(forces[n:], levels[n:], strict=True)),
        "base_shear": total + bands[0] / 2.0,
        "frame_base_shear": total,
        "overturning_moment": sum(f * zi for f, zi in zip(forces, levels, strict=True)),
        "roof_force": forces[-1],
        "building_height": z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind force at each floor, storey shear and diaphragm load",
        version="1.0.0",
        summary="Collects the windward and leeward wall pressures of each storey into floor forces, storey shears, overturning moment and the line load, moment and reaction of a floor diaphragm between two walls.",
        keywords=(
            "wind floor force",
            "storey shear wind",
            "diaphragm wind load",
            "tributary height",
            "overturning moment wind",
            "base shear wind",
            "楼层风力",
            "楼板隔板风荷载",
            "风荷载倾覆力矩",
            "风荷载分配",
        ),
        inputs=(
            Param(
                "storeys",
                "Storeys from the ground up, each with its height and mean wall pressures.",
                kind="table",
                fields=(
                    Param("height", "Storey height.", unit="m", symbol="h_i", hard_min=0.0, hard_min_exclusive=True),
                    Param("windward", "Pressure on the windward wall.", unit="kN/m^2", symbol="p_w,i", hard_min=0.0),
                    Param(
                        "leeward",
                        "Suction on the leeward wall, as a positive number.",
                        unit="kN/m^2",
                        symbol="p_l,i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "width",
                "Width of the building across the wind.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "level",
                "Floor for the detailed results: 1 is the top of the lowest storey, the last one is the roof.",
                symbol="n",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "parapet_force",
                "Wind force of the parapets on the roof level.",
                unit="kN",
                symbol="F_par",
                default=0.0,
                default_reason="No parapets.",
                hard_min=0.0,
            ),
            Param(
                "diaphragm_span",
                "Span of the diaphragm between two shear walls or frames; the width of the building when left out.",
                unit="m",
                symbol="L_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("floor_force", "Wind force at the floor.", "kN", "F_n"),
            Output("storey_shear", "Shear in the storey below the floor.", "kN", "V_n"),
            Output("storey_moment", "Moment of the wind forces about the bottom of that storey.", "kN*m", "M_n"),
            Output("diaphragm_load", "Line load on the diaphragm of the floor.", "kN/m", "w_n"),
            Output("diaphragm_moment", "Bending moment of the diaphragm as a simple beam.", "kN*m", "M_d"),
            Output("diaphragm_reaction", "Reaction of the diaphragm at one support.", "kN", "R_d"),
            Output("frame_base_shear", "Sum of the floor forces.", "kN", "V_f"),
            Output(
                "base_shear",
                "Total wind force, with the lower half of the lowest storey that goes directly into the ground.",
                "kN",
                "V_0",
            ),
            Output("overturning_moment", "Moment of the floor forces about the ground.", "kN*m", "M_0"),
            Output("roof_force", "Wind force at the roof.", "kN", "F_r"),
            Output("building_height", "Sum of the storey heights.", "m", "H"),
        ),
        formulas=(
            "F_n = B [h_n (p_w,n + p_l,n) + h_{n+1} (p_w,n+1 + p_l,n+1)]/2",
            "V_n = Σ F_i (i ≥ n), M_n = Σ F_i (z_i − z_{n−1})",
            "M_0 = Σ F_i z_i, V_0 = Σ F_i + B h_1 (p_w,1 + p_l,1)/2",
            "w_n = F_n/B, M_d = w_n L_d²/8, R_d = w_n L_d/2",
        ),
        assumptions=(
            "The walls span between floors as simple beams, so each floor takes half of the storey above and below.",
            "The pressure is constant over each storey.",
            "The diaphragm is a simple beam between two supports.",
        ),
        limitations=(
            "Torsion and combined directions are not included; see mechanical/L-2105.",
            "The internal pressure cancels out in the horizontal force and is not needed.",
        ),
        sources=(
            Source(
                title="Own derivation from statics",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Tributary heights and equilibrium; no code coefficient is used.",
            ),
        ),
        related=(
            "mechanical/L-2101",
            "mechanical/L-2105",
            "mechanical/L-2104",
        ),
        formula=_formula,
    )
)
