"""mechanical/A-6005 — bearing-type high-strength bolts in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import hypot, pi

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6005"


def _formula(v, ctx):
    bolt, stressed = v["bolt_diameter"], v["stress_diameter"]
    if stressed >= bolt:
        raise bad("The effective diameter in the thread is not below the bolt diameter.", "Check the diameters.")
    across = bolt if v["shear_plane"] == "shank" else stressed
    by_shear = v["shear_planes"] * pi * across**2 / 4.0 * v["bolt_shear_strength"] / 1.0e3
    by_bearing = bolt * v["bearing_thickness"] * v["bearing_strength"] / 1.0e3
    pull = pi * stressed**2 / 4.0 * v["bolt_tension_strength"] / 1.0e3
    shear, tension = v["shear"], v["tension"]
    together = hypot(shear / by_shear, tension / pull)
    bearing_limit = by_bearing / 1.2 if tension > 0.0 else by_bearing
    use = max(together, shear / bearing_limit)
    if tension > 0.0:
        punching = need(v, "punching_resistance", "Tension", "Work it out with A-6002.")
        use = max(use, tension / punching)
    passes(ctx, use, "The bolt")
    return {
        "utilization": use,
        "resistance": min(by_shear, by_bearing),
        "shear_resistance": by_shear,
        "bearing_resistance": by_bearing,
        "tension_resistance": pull,
        "interaction": together,
        "bearing_utilization": shear / bearing_limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing-type high-strength bolts in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Resistance of one high-strength bolt that bears on aluminium parts, in shear, tension and both together, "
            "by GB 50429-2007."
        ),
        keywords=(
            "high-strength bolt bearing type aluminium",
            "8.8 bolt aluminum plate shear tension",
            "bolt interaction aluminium 9.1.3",
            "铝合金 高强度螺栓 承压型",
            "铝合金 承压型连接 拉剪",
        ),
        inputs=(
            load("shear", "Shear force of one bolt.", "kN", "N_v"),
            load("tension", "Tension of one bolt, with prying.", "kN", "N_t"),
            positive("shear_planes", "Number of shear planes.", "1", "n_v", whole=True),
            choice(
                "shear_plane",
                "Where the shear plane cuts the bolt.",
                "shank",
                "thread",
                default="thread",
                default_reason="On the safe side.",
            ),
            positive("bolt_diameter", "Diameter of the bolt shank.", "mm", "d", metric_thread=True),
            positive("stress_diameter", "Effective diameter of the bolt in the thread.", "mm", "d_e"),
            positive(
                "bearing_thickness",
                "Smaller sum of the thicknesses that press on the bolt in one direction.",
                "mm",
                "t_s",
            ),
            positive("bolt_shear_strength", "Design shear strength of the bolt.", "MPa", "f_vb"),
            positive("bolt_tension_strength", "Design tensile strength of the bolt.", "MPa", "f_tb"),
            positive("bearing_strength", "Design bearing strength of the aluminium parts.", "MPa", "f_cb"),
            positive(
                "punching_resistance",
                "Resistance of the aluminium to punching under the head or nut (A-6002).",
                "kN",
                "N_tpb",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("resistance", "Resistance to shear alone: the smaller of shear and bearing.", "kN", "N_R"),
            Output("shear_resistance", "Shear resistance.", "kN", "N_vb"),
            Output("bearing_resistance", "Bearing resistance.", "kN", "N_cb"),
            Output("tension_resistance", "Tension resistance.", "kN", "N_tb"),
            Output("interaction", "Shear and tension together.", "1", "U_vt"),
            Output("bearing_utilization", "Bearing, with 1.2 if the bolt is in tension.", "1", "U_c"),
        ),
        formulas=(
            "N_vb = n_v·π·d_s²/4·f_vb, d_s = d (shank) or d_e (thread)",
            "N_cb = d·t_s·f_cb, N_tb = π·d_e²/4·f_tb, N_R = min(N_vb, N_cb)",
            "U_vt = √((N_v/N_vb)² + (N_t/N_tb)²) ≤ 1",
            "U_c = c·N_v/N_cb ≤ 1, c = 1.2 with tension, 1 without; N_t ≤ N_tpb",
        ),
        assumptions=("The factor 1.2 on bearing applies as soon as the bolt carries tension.",),
        limitations=(
            GB_NOTE,
            "Long joints, packing plates and joints on one side need further reductions (A-6006).",
            "The bolts are tightened to the same preload as friction-type bolts, but the joint can slip before it "
            "bears. Do not use it where slip does harm.",
        ),
        sources=(gb50429("9.1.3 with 9.1.1", "Resistance and interaction of bearing-type high-strength bolts."),),
        related=("mechanical/A-6001", "mechanical/A-6002", "mechanical/A-6004"),
        formula=_formula,
    )
)
