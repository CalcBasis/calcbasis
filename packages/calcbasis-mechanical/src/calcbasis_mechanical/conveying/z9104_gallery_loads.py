"""mechanical/Z-9104 — loads on a conveyor gallery between two trestles."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GALLERY_BEAM, STRUCTURE_LOADS, G

CALC_ID = "mechanical/Z-9104"


def _formula(v, ctx):
    span = v["span"]
    moving = v["load_factor"] * G * (v["belt_line_mass"] + v["load_line_mass"]) / 1000.0
    dirt = v["dirt_share"] * G * v["load_line_mass"] / 1000.0
    spill = v["spillage_load"] * v["spillage_width"]
    walk = v["walkway_load"] * v["walkway_width"]
    total = v["dead_load"] + moving + dirt + spill + walk + v["roof_load"]
    if span > 20.0:
        ctx.warn("camber", "Above 20 m the code asks for a camber that takes up the deflection under dead load.")
    return {
        "conveyor_load": moving,
        "dirt_load": dirt,
        "spill_load": spill,
        "walk_load": walk,
        "total_load": total,
        "moment": total * span**2 / 8.0,
        "shear": total * span / 2.0,
        "trestle_load": (total - (1.0 - v["trestle_live_share"]) * walk) * span,
        "needed_inertia": 500.0 * total * v["deflection_ratio"] * span**3 / (384.0 * v["modulus"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Loads on a conveyor gallery between two trestles",
        version="1.0.0",
        summary="Load per length of a conveyor gantry from structure, belt, material, dirt, spillage, walkways and roof after IS 11592, with the moment, shear, trestle load and the stiffness for its deflection limit.",
        keywords=(
            "conveyor gallery",
            "conveyor gantry",
            "conveyor bridge",
            "walkway load",
            "trestle load",
            "栈桥",
            "通廊",
            "走道荷载",
            "桁架",
            "支架反力",
        ),
        inputs=(
            Param("span", "Span between the trestles.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "dead_load",
                "Dead load of steelwork, deck, cladding and equipment without belt and material.",
                unit="kN/m",
                symbol="g_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length, upper and lower strand together, with the idlers.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_line_mass",
                "Mass of the material per length.",
                unit="kg/m",
                symbol="q_G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_factor",
                "Factor on belt and material for their movement.",
                symbol="γ",
                required=False,
                default=1.1,
                default_reason="IS 11592:2000, clause 8.14.2.2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "dirt_share",
                "Material stuck to the structure over the material carried.",
                symbol="k_i",
                required=False,
                default=0.1,
                default_reason="IS 11592:2000, clause 8.14.2.2 c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "spillage_width",
                "Width of floor on which spilled material may lie.",
                unit="m",
                symbol="b_s",
                hard_min=0.0,
            ),
            Param(
                "spillage_load",
                "Load of spilled material.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=1.0,
                default_reason="IS 11592:2000, clause 8.14.2.3 c",
                hard_min=0.0,
            ),
            Param("walkway_width", "Width of all walkways together.", unit="m", symbol="b_w", hard_min=0.0),
            Param(
                "walkway_load",
                "Live load of the walkways.",
                unit="kPa",
                symbol="p_w",
                required=False,
                default=2.5,
                default_reason="IS 11592:2000, clause 8.14.1 f",
                hard_min=0.0,
            ),
            Param(
                "roof_load",
                "Live or snow load of the roof per length.",
                unit="kN/m",
                symbol="p_r",
                required=False,
                default=0.0,
                default_reason="no roof",
                hard_min=0.0,
            ),
            Param(
                "trestle_live_share",
                "Share of the walkway load that counts for the trestles.",
                symbol="k_t",
                required=False,
                default=0.8,
                default_reason="IS 11592:2000, clause 8.14.2.2 h",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "deflection_ratio",
                "Span over the allowed deflection.",
                symbol="n_f",
                required=False,
                default=325.0,
                default_reason="IS 11592:2000, clause 8.14.5 a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=210.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("conveyor_load", "Belt and material with their factor.", "kN/m", "q_c"),
            Output("dirt_load", "Dirt on the structure.", "kN/m", "q_i"),
            Output("spill_load", "Spilled material.", "kN/m", "q_s"),
            Output("walk_load", "Live load of the walkways.", "kN/m", "q_w"),
            Output("total_load", "Sum of all loads.", "kN/m", "q"),
            Output("moment", "Bending moment at mid span.", "kN*m", "M"),
            Output("shear", "Shear at the supports.", "kN", "V"),
            Output("trestle_load", "Load of one span on a trestle, half of it from each end.", "kN", "R_t"),
            Output(
                "needed_inertia", "Second moment of area of the whole gantry for the deflection limit.", "cm**4", "I_n"
            ),
        ),
        formulas=(
            "q_c = γ·g·(q_B + q_G), q_i = k_i·g·q_G",
            "q = g_d + q_c + q_i + p_s·b_s + p_w·b_w + p_r",
            "M = q·L²/8, V = q·L/2, R_t = (q − (1 − k_t)·q_w)·L",
            "I_n = 5·q·n_f·L³/(384·E)",
        ),
        assumptions=(
            "The gantry is a simple beam between the trestles; a trestle carries half a span from each side, both equal.",
            "All loads act at full value at the same time.",
        ),
        limitations=(
            "Wind, earthquake, temperature and belt pull are not in the sum. They need their own cases.",
            "The factors of the design code for steel structures are not applied: these are characteristic loads.",
            "The code also asks for a single load of 3 kN on the walkway, which governs its floor plates.",
        ),
        sources=(
            STRUCTURE_LOADS,
            GALLERY_BEAM,
        ),
        related=(
            "mechanical/Z-9101",
            "mechanical/Z-9106",
            "mechanical/G-3601",
        ),
        formula=_formula,
    )
)
