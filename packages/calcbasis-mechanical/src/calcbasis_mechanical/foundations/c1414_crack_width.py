"""mechanical/C-1414 — Crack width of reinforced concrete (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, SCOPE_CONCRETE, gb50010
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-1414"
SCOPE = SCOPE_CONCRETE
# factor of the member (Table 7.1.2-1)
_MEMBER = {"bending": 1.9, "eccentric_compression": 1.9, "eccentric_tension": 2.4, "tension": 2.7}


def _formula(v, ctx):
    member, given = v["member"], v["steel_stress"]
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective depth must be below the height.",
            hint="Take off the cover and half a bar.",
        )
    d = v["bar_diameter"]
    steel = v["bar_count"] * math.pi * d**2 / 4.0
    moment, force = v["moment"], v["axial_force"]
    result = {"steel_area": steel}
    if given is not None:
        stress = given
    else:
        if member != "tension" and moment is None or member != "bending" and force is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give steel_stress, or the moment and the axial force that this member needs.",
                hint="bending needs moment, tension needs axial_force, and the eccentric members need both.",
            )
        if member == "bending":
            stress = 1e6 * moment / (0.87 * h0 * steel)
        elif member == "tension":
            stress = 1e3 * force / steel
        else:
            offset = 1e3 * moment / force
            result["eccentricity"] = offset
            if member == "eccentric_tension":
                stress = 1e3 * force * (offset + h / 2.0 - (h - h0)) / (steel * (h0 - (h - h0)))
            else:
                if offset <= 0.55 * h0:
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: at an eccentricity up to 0.55 h0 the crack width need not be checked.",
                        hint="Note 3 of 7.1.2. The cracks stay narrow.",
                    )
                if v["effective_length"] is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: eccentric compression needs effective_length.",
                        hint="Up to 14 times the height it changes nothing; a slender column gets a larger eccentricity.",
                    )
                slender = v["effective_length"] / h
                growth = 1.0 if slender <= 14.0 else 1.0 + slender**2 / (4000.0 * offset / h0)
                e = growth * offset + h / 2.0 - (h - h0)
                z = min(0.87 - 0.12 * (h0 / e) ** 2, 0.87) * h0
                stress = 1e3 * force * (e - z) / (steel * z)
    if stress <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars are not in tension under these loads, so there is no crack width to check.",
            hint="Check the moment and the axial force.",
        )
    bond = {"ribbed": 1.0, "plain": 0.7, "epoxy": 0.8}[v["bar_surface"]]
    modulus = 2.1e5 if v["bar_surface"] == "plain" else 2.0e5
    ratio = steel / (b * h if member == "tension" else 0.5 * b * h)
    used = max(ratio, 0.01)
    uneven = 1.0
    if v["repeated_load"] == "no":
        uneven = min(max(1.1 - 0.65 * CONCRETE[v["concrete_grade"]][2] / (used * stress), 0.2), 1.0)
    cover = min(max(v["cover"], 20.0), 65.0)
    if cover != v["cover"]:
        ctx.warn("cover_limited", "The formula uses a cover between 20 and 65 mm, so it does not follow your cover.")
    crack = _MEMBER[member] * uneven * stress / modulus * (1.9 * cover + 0.08 * d / bond / used)
    if crack > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {crack:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    if stress > 400.0:
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above 400 MPa under a service load. Check the strength of the section first.",
        )
    result.update(
        {
            "steel_stress_used": stress,
            "steel_ratio": 100.0 * used,
            "strain_factor": uneven,
            "crack_width": crack,
            "utilization": 100.0 * crack / v["allowed_width"],
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of reinforced concrete (GB/T 50010)",
        version="1.0.1",
        summary="Largest crack width of a rectangular reinforced concrete section in bending, tension or eccentric compression under the quasi-permanent load, from GB/T 50010, 7.1.2 and 7.1.4.",
        keywords=(
            "底板裂缝",
            "基础底板裂缝",
            "裂缝有多宽",
            "crack width",
            "serviceability",
            "quasi-permanent load",
            "steel stress",
            "crack control",
            "raft slab crack",
            "footing crack",
            "裂缝宽度",
            "最大裂缝宽度",
            "裂缝验算",
            "准永久组合",
            "钢筋应力",
            "有效受拉配筋率",
            "裂缝控制",
            "GB 50010",
        ),
        inputs=(
            Param(
                "member",
                "How the section is loaded.",
                kind="choice",
                choices=("bending", "eccentric_compression", "eccentric_tension", "tension"),
            ),
            positive("width", "Width of the section; 1000 mm for a slab.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("effective_depth", "Effective depth of the tension steel.", "mm", "h_0"),
            positive("bar_diameter", "Diameter of the tension bars.", "mm", "d"),
            positive(
                "bar_count",
                "Number of tension bars in the width; for a slab the width over the spacing. In axial tension all bars.",
                "1",
                "n",
            ),
            positive("cover", "Concrete between the outermost tension bars and the surface.", "mm", "c_s"),
            not_negative("moment", "Moment under the quasi-permanent load.", "kN*m", "M_q", False),
            positive(
                "axial_force", "Axial force under the quasi-permanent load, as a positive number.", "kN", "N_q", False
            ),
            positive(
                "steel_stress",
                "Steel stress under the quasi-permanent load, when it is known. It replaces moment and axial_force.",
                "MPa",
                "σ_s",
                False,
            ),
            not_negative(
                "effective_length", "Effective length of the column, for eccentric compression.", "mm", "l_0", False
            ),
            Param("concrete_grade", "Concrete grade of GB/T 50010.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "bar_surface",
                "Surface of the bars. epoxy means ribbed bars with an epoxy coating.",
                kind="choice",
                choices=("ribbed", "plain", "epoxy"),
                default="ribbed",
                default_reason="usual bars in foundations",
            ),
            Param(
                "repeated_load",
                "Whether the load repeats, as below a crane or a machine.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="steady loads",
            ),
            Param(
                "allowed_width",
                "Largest crack width that is allowed: 0.3 mm in environment class 1, 0.2 mm in classes 2 and 3.",
                unit="mm",
                symbol="w_lim",
                default=0.2,
                default_reason="foundations in the ground belong to environment class 2 or 3",
                hard_min=0.05,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width with long-term effects.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress_used", "Steel stress behind the result.", "MPa", "σ_sq"),
            Output("strain_factor", "Factor for the uneven steel strain between cracks.", "1", "ψ"),
            Output("steel_ratio", "Steel over the tension area of the concrete, at least 1 %.", "percent", "ρ_te"),
            Output("steel_area", "Area of the tension steel.", "mm**2", "A_s"),
            Output("eccentricity", "Eccentricity of the axial force.", "mm", "e_0"),
        ),
        formulas=(
            "w_max = α_cr·ψ·σ_sq/E_s·(1.9·c_s + 0.08·d/(ν_i·ρ_te))",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_sq), 0.2 ≤ ψ ≤ 1",
            "ρ_te = A_s/A_te ≥ 0.01, A_te = 0.5·b·h, in axial tension b·h",
            "bending: σ_sq = M_q/(0.87·h_0·A_s); tension: σ_sq = N_q/A_s",
            "eccentric tension: σ_sq = N_q·(e_0 + h/2 − a_s)/(A_s·(h_0 − a_s))",
            "eccentric compression: σ_sq = N_q·(e − z)/(A_s·z), e = η_s·e_0 + h/2 − a_s",
            "z = (0.87 − 0.12·(h_0/e)²)·h_0, η_s = 1 + (l_0/h)²/(4000·e_0/h_0)",
            "α_cr = 1.9 bending and compression, 2.4 eccentric tension, 2.7 tension",
        ),
        assumptions=(
            "The section is rectangular and has one size of tension bars.",
            "The compression steel lies as deep as the tension steel, a_s = h − h_0.",
            "The cover counts as 20 to 65 mm (7.1.2).",
            "ν_i is 1.0 for ribbed bars, 0.7 for plain bars and 0.8 for ribbed bars with epoxy.",
        ),
        limitations=(
            SCOPE,
            "Cracks from shrinkage and heat are not covered; see C-9506.",
            "Tanks, chimneys and silos have their own limits (note 5 of Table 3.4.5).",
            "For a raft, large covers make the calculated crack wide although they protect the steel.",
        ),
        sources=(gb50010("7.1.2, 7.1.4, Tables 7.1.2-1, 7.1.2-2 and 3.4.5", "Crack width, steel stress and limits."),),
        related=(
            "mechanical/C-1415",
            "mechanical/C-1403",
            "mechanical/C-4101",
        ),
        formula=_formula,
    )
)
