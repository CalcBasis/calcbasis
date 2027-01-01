"""mechanical/A-6001 — bolts and rivets in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import hypot, pi

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6001"


def _formula(v, ctx):
    rivet = v["fastener"] == "rivet"
    if rivet:
        across = bearing = need(v, "hole_diameter", "A rivet")
        if v["tension"] > 0.0:
            raise bad("Aluminium rivets are not to be loaded in tension.", "Use bolts for tension.")
    else:
        bearing = need(v, "bolt_diameter", "A bolt")
        across = bearing
        if v["shear_plane"] == "thread":
            across = need(v, "stress_diameter", "Shear in the thread")
        if v["stress_diameter"] is not None and v["stress_diameter"] >= bearing:
            raise bad("The effective diameter in the thread is not below the bolt diameter.", "Check the diameters.")
    by_shear = v["shear_planes"] * pi * across**2 / 4.0 * v["fastener_shear_strength"] / 1.0e3
    by_bearing = bearing * v["bearing_thickness"] * v["bearing_strength"] / 1.0e3
    out = {
        "shear_resistance": by_shear,
        "bearing_resistance": by_bearing,
        "resistance": min(by_shear, by_bearing),
        "bearing_utilization": v["shear"] / by_bearing,
    }
    part = v["shear"] / by_shear
    use = max(part, v["shear"] / by_bearing)
    if v["tension"] > 0.0:
        stressed = need(v, "stress_diameter", "Tension")
        pull = pi * stressed**2 / 4.0 * need(v, "fastener_tension_strength", "Tension") / 1.0e3
        out["tension_resistance"] = pull
        out["interaction"] = hypot(part, v["tension"] / pull)
        use = max(use, out["interaction"])
        if v["punching_resistance"] is None:
            ctx.warn("punching_not_checked", "The parts under the head and nut can be punched through: check A-6002.")
        else:
            use = max(use, v["tension"] / v["punching_resistance"])
    passes(ctx, use, "The fastener")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Bolts and rivets in aluminium structures (GB 50429)",
        version="1.0.0",
        summary=(
            "Resistance of one ordinary bolt or aluminium rivet in an aluminium connection by GB 50429-2007: shear, "
            "bearing on the parts, tension, and shear and tension together."
        ),
        keywords=(
            "bolt in aluminium connection",
            "aluminum rivet shear bearing",
            "stainless bolt aluminium plate bearing",
            "铝合金 螺栓连接 承载力",
            "铝合金铆钉 抗剪 承压",
            "铝合金结构 普通螺栓",
        ),
        inputs=(
            choice("fastener", "Ordinary bolt or aluminium rivet.", "bolt", "rivet"),
            load("shear", "Shear force of one fastener.", "kN", "N_v"),
            load("tension", "Tension of one bolt, with prying.", "kN", "N_t"),
            positive("shear_planes", "Number of shear planes.", "1", "n_v", whole=True),
            choice(
                "shear_plane",
                "Where the shear plane cuts a bolt.",
                "shank",
                "thread",
                default="thread",
                default_reason="On the safe side.",
            ),
            positive("bolt_diameter", "Diameter of the bolt shank.", "mm", "d", required=False, metric_thread=True),
            positive("stress_diameter", "Effective diameter of the bolt in the thread.", "mm", "d_e", required=False),
            positive("hole_diameter", "Diameter of the rivet hole.", "mm", "d_0", required=False),
            positive(
                "bearing_thickness",
                "Smaller sum of the thicknesses that press on the fastener in one direction.",
                "mm",
                "t_s",
            ),
            positive("fastener_shear_strength", "Design shear strength of the bolt or rivet.", "MPa", "f_vb"),
            positive("bearing_strength", "Design bearing strength of the aluminium parts.", "MPa", "f_cb"),
            positive(
                "fastener_tension_strength", "Design tensile strength of the bolt.", "MPa", "f_tb", required=False
            ),
            positive(
                "punching_resistance",
                "Resistance of the parts to punching under the head or nut (A-6002).",
                "kN",
                "N_tpb",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("resistance", "Resistance to shear force: the smaller of shear and bearing.", "kN", "N_R"),
            Output("shear_resistance", "Shear resistance.", "kN", "N_vb"),
            Output("bearing_resistance", "Bearing resistance.", "kN", "N_cb"),
            Output("tension_resistance", "Tension resistance of the bolt.", "kN", "N_tb"),
            Output("bearing_utilization", "Shear force over bearing resistance.", "1", "U_c"),
            Output("interaction", "Shear and tension together.", "1", "U_vt"),
        ),
        formulas=(
            "N_vb = n_v·π·d_s²/4·f_vb, d_s = d (shank), d_e (thread) or d_0 (rivet)",
            "N_cb = d·t_s·f_cb, with d_0 for a rivet; N_R = min(N_vb, N_cb)",
            "N_tb = π·d_e²/4·f_tb",
            "U_vt = √((N_v/N_vb)² + (N_t/N_tb)²) ≤ 1, U_c = N_v/N_cb ≤ 1, N_t ≤ N_tpb",
        ),
        assumptions=("All fasteners of a short connection share the force evenly.",),
        limitations=(
            GB_NOTE,
            "Joints longer than 15 hole diameters, packing plates and joints on one side only need further reductions.",
            "The grip should be at most 4.5 times the bolt or rivet hole diameter.",
            "Steel bolts need protection against contact corrosion.",
        ),
        sources=(
            gb50429("9.1.1, 9.1.4 to 9.1.7", "Resistance of bolts and rivets, interaction of shear and tension."),
        ),
        related=("mechanical/A-6002", "mechanical/A-2001"),
        formula=_formula,
    )
)
