"""mechanical/L-6407 — seismic loads of steel storage racks, ASCE 7-02 9.14.6.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6407"


def shear_and_moment(weights, heights, coefficient):
    """Base shear and base moment with a distribution by w h (k = 1)."""
    shear = coefficient * sum(weights)
    return shear, shear * sum(w * h * h for w, h in zip(weights, heights, strict=True)) / sum(
        w * h for w, h in zip(weights, heights, strict=True)
    )


def _formula(v, ctx):
    warn_edition(ctx)
    rows = v["levels"]
    top = max(range(len(rows)), key=lambda i: rows[i]["height"])
    heights = [r["height"] for r in rows]
    full = [r["rack_weight"] + 0.67 * r["rated_load"] for r in rows]
    upper = [r["rack_weight"] + (r["rated_load"] if i == top else 0.0) for i, r in enumerate(rows)]
    c = v["response_coefficient"]
    (va, ma), (vb, mb) = shear_and_moment(full, heights, c), shear_and_moment(upper, heights, c)
    out = {
        "base_shear_all": va,
        "moment_all": ma,
        "weight_all": sum(full),
        "base_shear_top": vb,
        "moment_top": mb,
        "weight_top": sum(upper),
    }
    if v["depth"] is not None:
        out["uplift_all"] = max(ma / v["depth"] - sum(full) / 2.0, 0.0)
        out["uplift_top"] = max(mb / v["depth"] - sum(upper) / 2.0, 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic loads of steel storage racks (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic base shear and overturning moment of a steel storage rack to ASCE 7-02 for its two load cases: all levels loaded to 67 % and only the top level loaded to 100 %.",
        keywords=(
            "ASCE 7-02",
            "storage rack seismic",
            "pallet rack earthquake",
            "67 percent loaded",
            "top level loaded",
            "rack overturning",
            "rack uplift",
            "美标地震",
            "货架抗震",
            "货架倾覆",
        ),
        inputs=(
            Param(
                "levels",
                "Storage levels.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "height",
                        "Height of the centre of mass of the load above the floor.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "rated_load",
                        "Rated load capacity of the level.",
                        unit="kN",
                        symbol="P_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "rack_weight",
                        "Weight of the rack at the level.",
                        unit="kN",
                        symbol="g_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "response_coefficient",
                "Seismic response coefficient (mechanical/L-6402 with R = 4, or as the rack standard asks).",
                symbol="C_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "depth",
                "Distance between the front and back posts, for the uplift.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("base_shear_all", "Base shear with all levels at 67 %.", "kN", "V_a"),
            Output("moment_all", "Overturning moment with all levels at 67 %.", "kN*m", "M_a"),
            Output("weight_all", "Operating weight with all levels at 67 %.", "kN", "W_a"),
            Output("base_shear_top", "Base shear with only the top level loaded.", "kN", "V_b"),
            Output("moment_top", "Overturning moment with only the top level loaded.", "kN*m", "M_b"),
            Output("weight_top", "Operating weight with only the top level loaded.", "kN", "W_b"),
            Output(
                "uplift_all", "Uplift of the post line with all levels at 67 %, full weight resisting.", "kN", "U_a"
            ),
            Output("uplift_top", "Uplift of the post line with only the top level loaded.", "kN", "U_b"),
        ),
        formulas=(
            "case a: w_i = g_i + 0.67 P_i; case b: w_i = g_i, with P added at the top level",
            "V = C_s Σ w_i",
            "F_i = V w_i h_i/Σ w_i h_i, M = Σ F_i h_i",
            "U = M/d − Σ w_i/2 ≥ 0",
        ),
        assumptions=(
            "The exponent k of the vertical distribution is 1.0, as the standard allows.",
            "Rack and load act at the same height in each level.",
        ),
        limitations=(
            "The uplift uses the weights without load factors and without the vertical seismic effect; apply the load combinations for design.",
            "Racks above the ground floor need at least the component force F_p.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02("9.14.6.3.1 to 9.14.6.3.3, 9.5.5.4", "Load cases and vertical distribution for storage racks."),
        ),
        related=(
            "mechanical/L-6402",
            "mechanical/L-6106",
        ),
        formula=_formula,
    )
)
