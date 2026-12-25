"""mechanical/C-3007 — Settlement of a raft with rebound of the pit (JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj6, positive
from ._ground import by_layers, corner, experience_factor, integral, step

CALC_ID = "mechanical/C-3007"

SCOPE = "Follows JGJ 6-2011. Regional codes and records of nearby buildings go first."
POINTS = {"centre": (4.0, 0.5), "corner": (1.0, 1.0)}


def _formula(v, ctx):
    b, length, p, soil = v["width"], v["length"], v["pressure"], v["soil_pressure"]
    count, part = POINTS[v["point"]]
    side_b, side_l = part * b, part * length
    scale = min(side_b, side_l)

    def stress(z):
        return count * corner(side_b, side_l, z)

    layers = v["layers"]
    limit = v["rebound_depth"] if v["rebound_depth"] is not None else v["excavation_depth"]
    if limit is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: excavation_depth or rebound_depth is missing.",
            hint="Without local records the rebound reaches as deep below the base as the pit is deep.",
        )
    back = min(p, soil)
    first = z = 0.0
    for row in layers:
        end = min(z + row["thickness"], limit)
        if end > z:
            first += integral(stress, z, end, scale) / row["rebound_modulus"]
        z += row["thickness"]
    if z < limit * (1.0 - 1e-9):
        ctx.warn(
            "layers_end_early",
            f"The layers end at {z:.4g} m, above the depth of {limit:.4g} m that the rebound reaches.",
        )
    if any(row["rebound_modulus"] < row["modulus"] for row in layers):
        ctx.warn(
            "moduli_swapped",
            "In a layer the modulus for recompression is below the one for first loading. It is usually several times higher.",
        )
    s1 = v["rebound_factor"] * back * first
    net = max(p - soil, 0.0)
    height = step(min(b, length))
    s = by_layers(stress, layers, scale, height)
    result = {
        "recompression": s1,
        "net_pressure": net,
        "rebound_reach": limit,
        "mean_modulus": s["modulus"],
        "lowest_share": s["share"],
    }
    s2 = 0.0
    if net > 0.0:
        psi = v["experience_factor"]
        if psi is None:
            if v["bearing_capacity"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: bearing_capacity or experience_factor is missing.",
                    hint="Give f_ak for Table 5.3.5 of GB 50007, or ψ_s from local records.",
                )
            psi = experience_factor(s["modulus"], net / v["bearing_capacity"])
        s2 = psi * net * s["settlement"]
        result["used_factor"] = psi
        if s["share"] > 2.5 * (1.0 + 1e-9):
            ctx.warn(
                "layers_too_shallow",
                f"The lowest {height:g} m still give {s['share']:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
            )
    else:
        ctx.warn(
            "recompression_only", "The building is not heavier than the excavated soil. Only recompression counts."
        )
    return result | {"settlement": s1 + s2, "extra_settlement": s2, "recompression_share": 100.0 * s1 / (s1 + s2)}


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a raft with rebound of the pit (JGJ 6)",
        version="1.0.0",
        summary="Settlement of a raft or box foundation in a deep pit from the compression moduli: the soil first takes back the weight of the excavated ground, then the extra pressure, to JGJ 6-2011, 5.4.2.",
        keywords=(
            "raft settlement",
            "box foundation",
            "recompression",
            "rebound",
            "excavation",
            "mat foundation",
            "筏形基础沉降",
            "箱形基础沉降",
            "回弹再压缩",
            "深基坑",
            "压缩模量",
            "JGJ 6",
        ),
        inputs=(
            positive(
                "pressure",
                "Mean pressure at the base from the quasi-permanent loads, with the weight of the raft.",
                "kPa",
                "p",
            ),
            positive(
                "soil_pressure",
                "Weight of the excavated soil per area at the level of the base, with the buoyant weight below the water table.",
                "kPa",
                "p_c",
            ),
            positive("width", "Width of the raft.", "m", "b"),
            positive("length", "Length of the raft.", "m", "l"),
            Param(
                "layers",
                "Soil layers below the base, from the top down to the depth of the calculation.",
                kind="table",
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "h_i"),
                    positive(
                        "modulus",
                        "Compression modulus of the layer for the pressure after the building is up.",
                        "MPa",
                        "E_si",
                    ),
                    positive("rebound_modulus", "Modulus of the layer for rebound and recompression.", "MPa", "E_ri"),
                ),
                max_rows=50,
            ),
            positive(
                "excavation_depth",
                "Depth of the pit. The rebound reaches as deep below the base, unless you give rebound_depth.",
                "m",
                "d",
                False,
            ),
            positive(
                "rebound_depth", "Depth below the base that the rebound reaches, from local records.", "m", "z_m", False
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity, for the experience factor of GB 50007, Table 5.3.5.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "experience_factor",
                "Experience factor for the extra pressure from local records. It replaces the table.",
                "1",
                "ψ_s",
                False,
            ),
            positive(
                "rebound_factor",
                "Experience factor for the recompression.",
                "1",
                "ψ_r",
                default=1.0,
                default_reason="JGJ 6, 5.4.2, without local records",
            ),
            Param(
                "point",
                "Point of the raft for which the settlement counts.",
                kind="choice",
                choices=("centre", "corner"),
                default="centre",
                default_reason="the largest settlement",
            ),
        ),
        outputs=(
            Output("settlement", "Final settlement.", "mm", "s"),
            Output("recompression", "Part from recompression after the rebound.", "mm", "s_1"),
            Output("extra_settlement", "Part from the pressure above the old soil weight.", "mm", "s_2"),
            Output("net_pressure", "Pressure above the old soil weight.", "kPa", "p_0"),
            Output("used_factor", "Experience factor that is used for the extra pressure.", "1", "ψ"),
            Output("mean_modulus", "Mean modulus of the layers, weighted with the stress.", "MPa", "E_m"),
            Output(
                "lowest_share", "Share of the lowest slice in the extra settlement; at most 2.5 %.", "percent", "δ_n"
            ),
            Output("rebound_reach", "Depth below the base in which recompression counts.", "m", "z_r"),
            Output("recompression_share", "Share of the recompression in the settlement.", "percent", "r_1"),
        ),
        formulas=(
            "s = s_1 + s_2",
            "s_1 = ψ_r·Σ min(p, p_c)·A_i/E_ri for the layers down to z_r",
            "s_2 = ψ·Σ p_0·A_i/E_si for all layers, p_0 = p − p_c ≥ 0",
            "A_i = z_i·α_i − z_(i−1)·α_(i−1), α for the chosen point",
            "z_r = z_m, or d without local records",
            "ψ = ψ_s from GB 50007, Table 5.3.5, by E_m = Σ A_i/Σ(A_i/E_si) and p_0/f_ak",
        ),
        assumptions=(
            "The raft is flexible and the stress is that of uniform elastic ground.",
            "If the building is lighter than the excavated soil, the recompression comes from the pressure p alone.",
        ),
        limitations=(
            SCOPE,
            "Without neighbouring buildings and without the tilt.",
            "A stiff raft or box settles more evenly than the values at the centre and the corner.",
            "Groundwater that is lowered for the pit adds settlement of its own.",
            "The moduli for rebound come from tests with unloading and reloading at the right pressures (JGJ 6, 4.3.1).",
        ),
        sources=(
            jgj6("5.4.2 and 4.3.1", "Settlement of rafts and boxes from compression moduli."),
            gb50007("5.3.5 to 5.3.7, Table 5.3.5, Appendix K", "Experience factor, stress and depth."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3003",
            "mechanical/C-3301",
            "mechanical/C-1301",
        ),
        formula=_formula,
    )
)
