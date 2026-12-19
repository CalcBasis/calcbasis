"""mechanical/G-5208 — GB 50017 local compressive stress at the edge of the web under a concentrated load."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5208"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.1.4",
    note="Local compressive stress at the edge of the effective web depth, σ_c = ψ·F/(t_w·l_z) ≤ f, with the "
    "distribution length l_z = 3.25·((I_R + I_f)/t_w)^(1/3) or, simplified, l_z = a + 5·h_y + 2·h_R. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def distribution_length(v) -> tuple[float, str]:
    """l_z and the way it was found: 'given', 'stiffness' (6.1.4-2) or 'simplified' (6.1.4-3)."""
    direct = v["distribution_length"]
    rail, flange = v["rail_inertia"], v["flange_inertia"]
    a, hy = v["bearing_length"], v["flange_distance"]
    stiffness = rail is not None or flange is not None
    simplified = a is not None or hy is not None
    if sum((direct is not None, stiffness, simplified)) != 1:
        raise CalcError(
            "invalid_value",
            "Give the data for exactly one way of finding the distribution length l_z.",
            hint="Enter either bearing_length and flange_distance (with rail_height when there is a rail) for "
            "the simplified expression, or flange_inertia (with rail_inertia when there is a rail) for the "
            "stiffness expression, or distribution_length itself.",
        )
    if direct is not None:
        return direct, "given"
    if stiffness:
        total = (rail or 0.0) + (flange or 0.0)
        if total <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The sum of the rail and flange second moments of area has to be positive.",
                hint="Enter flange_inertia, the second moment of area of the top flange about its own mid-plane.",
            )
        return 3.25 * (total / v["web_thickness"]) ** (1.0 / 3.0), "stiffness"
    if a is None or hy is None:
        raise CalcError(
            "invalid_value",
            "The simplified expression needs both the bearing length and the distance from the loaded face "
            "to the edge of the effective web depth.",
            hint="Enter both bearing_length and flange_distance.",
        )
    return a + 5.0 * hy + 2.0 * v["rail_height"], "simplified"


def _formula(v, ctx):
    lz, _ = distribution_length(v)
    stress = v["amplification"] * v["load"] * 1e3 / (v["web_thickness"] * lz)
    out = {"local_stress": stress, "distribution_length": lz, "utilization": stress / v["design_strength"]}
    if out["utilization"] > 1.0:
        ctx.warn(
            "strength_exceeded",
            f"σ_c = {stress:.0f} MPa exceeds f = {v['design_strength']:.0f} MPa: provide a bearing stiffener "
            "or a thicker web.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local compressive stress in a beam web under a concentrated load (GB 50017)",
        version="1.0.0",
        summary=(
            "Local bearing check of a beam web without a bearing stiffener under a concentrated load on the "
            "flange, GB 50017 clause 6.1.4: σ_c = ψ·F/(t_w·l_z) ≤ f at the edge of the effective web depth. "
            "The distribution length l_z comes from the stiffness of rail and flange, from the simplified "
            "expression a + 5·h_y + 2·h_R, or is entered directly."
        ),
        keywords=(
            "GB 50017 local compression",
            "web local bearing stress",
            "concentrated load on beam flange",
            "crane wheel load web stress",
            "distribution length lz",
            "腹板局部承压",
            "局部压应力",
            "集中荷载分布长度",
            "吊车轮压腹板",
            "腹板计算高度边缘",
        ),
        inputs=(
            Param(
                "load",
                "Design value of the concentrated load; include the dynamic factor for dynamic loads.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "design_strength",
                "Compressive design strength f of the steel, for example 215 MPa for Q235 and 305 MPa for Q355 "
                "up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param(
                "amplification",
                "Amplification factor ψ of the concentrated load: 1.35 for crane girders of heavy duty class, "
                "1.0 for other beams and at supports.",
                symbol="ψ",
                default=1.0,
                default_reason="the value for beams other than heavy-duty crane girders",
                hard_min=1.0,
                hard_max=1.35,
            ),
            Param(
                "bearing_length",
                "Bearing length of the load along the span, for the simplified expression; 50 mm for a wheel "
                "on a rail.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "flange_distance",
                "Distance from the top of the beam to the edge of the effective web depth: the flange "
                "thickness for a welded beam, the distance to the end of the root fillet for a rolled beam.",
                unit="mm",
                symbol="h_y",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "rail_height",
                "Height of the rail; 0 for a beam without a rail.",
                unit="mm",
                symbol="h_R",
                default=0.0,
                default_reason="a beam without a rail",
                hard_min=0.0,
            ),
            Param(
                "rail_inertia",
                "Second moment of area of the rail about its own centroidal axis, for the stiffness expression.",
                unit="mm**4",
                symbol="I_R",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "flange_inertia",
                "Second moment of area of the top flange about its own mid-plane, for the stiffness expression.",
                unit="mm**4",
                symbol="I_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "distribution_length",
                "Distribution length l_z, when it is set from the actual support dimensions.",
                unit="mm",
                symbol="l_z",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("local_stress", "Local compressive stress at the edge of the effective web depth.", "MPa", "σ_c"),
            Output("utilization", "Local stress divided by the design strength.", "1", "σ_c/f"),
            Output("distribution_length", "Assumed distribution length of the load.", "mm", "l_z"),
        ),
        formulas=(
            "σ_c = ψ·F/(t_w·l_z) ≤ f",
            "l_z = 3.25·((I_R + I_f)/t_w)^(1/3)",
            "l_z = a + 5·h_y + 2·h_R",
        ),
        assumptions=(
            "The load acts in the plane of the web on a flange without a bearing stiffener at that point.",
            "When data for the stiffness expression (6.1.4-2) is given it is used; with bearing length and "
            "flange distance the simplified expression (6.1.4-3) is used.",
        ),
        limitations=(
            "At a support without a bearing stiffener the standard asks for l_z from the actual support "
            "dimensions with ψ = 1.0; enter that length as distribution_length when the simplified expression "
            "does not fit, for example at the end of a beam where the load can spread to one side only.",
            "The equivalent stress check where σ_c acts together with bending and shear stress is G-3203, and "
            "the stability of the web panel under σ_c is not covered here.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3203", "mechanical/G-3202", "mechanical/G-5206"),
        formula=_formula,
    )
)
