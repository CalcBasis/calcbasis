"""mechanical/K-3102 — bending of a crane rail between diaphragms (IS 807)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import INDIAN, STATICS, is807, positive

CALC_ID = "mechanical/K-3102"
LIMIT = 7600.0 * 0.0980665  # MPa, 7600 kgf/cm²


def _formula(v, ctx):
    load, modulus = 1e3 * v["wheel_load"], 1e3 * v["rail_modulus"]
    largest = LIMIT * modulus / load
    result = {
        "largest_spacing": largest,
        "required_modulus": None,
        "stress_at_limit": LIMIT / 6.0,
    }
    spacing = v["spacing"]
    if spacing is None:
        del result["required_modulus"]
        return result
    use = spacing / largest
    if use > 1.0 + 1e-9:
        ctx.warn("too_far_apart", "The diaphragms are too far apart for this rail and wheel load.")
    return result | {
        "utilization": 100.0 * use,
        "required_modulus": 1e-3 * load * spacing / LIMIT,
        "rail_stress": load * spacing / 6.0 / modulus,
        "simple_beam_stress": load * spacing / 4.0 / modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Diaphragm spacing below the rail of a box girder",
        version="1.0.0",
        summary="Largest distance between the diaphragms that carry a trolley rail in the middle of a box girder, and the bending stress in the rail between them, by IS 807.",
        keywords=(
            "diaphragm spacing box girder",
            "short diaphragm rail support",
            "rail bending stress between diaphragms",
            "trolley rail section modulus",
            "7600 S / W",
            "IS 807 22.1",
            "横隔板间距 轨道",
            "小隔板 间距",
            "中轨箱梁 轨道 弯曲应力",
        ),
        inputs=(
            positive("wheel_load", "Largest trolley wheel load, without impact.", "kN", "W"),
            positive("rail_modulus", "Section modulus of the rail, worn if it may wear.", "cm**3", "S"),
            positive(
                "spacing", "Distance between two diaphragms, full or short, for a check.", "mm", "a", required=False
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest distance between diaphragms.", "mm", "a_max"),
            Output("utilization", "Distance over largest distance.", "percent", "η"),
            Output("required_modulus", "Section modulus that this distance needs.", "cm**3", "S_req"),
            Output("rail_stress", "Bending stress of a rail that runs through.", "MPa", "σ_1"),
            Output("simple_beam_stress", "Bending stress of a rail with a joint at each diaphragm.", "MPa", "σ_2"),
            Output("stress_at_limit", "Stress of the running rail at the largest distance.", "MPa", "σ_lim"),
        ),
        formulas=(
            "a_max = 7600 kgf/cm²·S/W = 745.3 MPa·S/W",
            "η = a/a_max, S_req = W·a/745.3 MPa",
            "σ_1 = W·a/(6·S), σ_2 = W·a/(4·S), σ_lim = 745.3 MPa/6",
        ),
        assumptions=(
            "One wheel between two diaphragms. The moment W·a/6 stands for a rail that runs over many supports.",
        ),
        limitations=(
            INDIAN,
            "IS 807 names mm³ for S and gives no unit for the result. Only cm³, kg and cm give sensible distances, so the page reads the rule in this way.",
            "The rule does not count impact. The top plate must also carry the wheel load over to the diaphragms.",
            "Full diaphragms, stiffeners of the web and the welds of the diaphragms are separate checks.",
        ),
        sources=(
            is807("22.1", "Largest distance between adjacent diaphragms, long or short."),
            STATICS,
        ),
        related=(
            "mechanical/K-3101",
            "mechanical/K-2309",
            "mechanical/K-3007",
        ),
        formula=_formula,
    )
)
