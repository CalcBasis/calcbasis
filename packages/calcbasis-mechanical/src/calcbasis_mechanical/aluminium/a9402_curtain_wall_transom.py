"""mechanical/A-9402 — aluminium transoms of curtain walls (JGJ 102-2003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import YOUNG, choice, load, need, passes, positive
from ._sheet_shell import FACADE_NOTE, JGJ, mechanics

CALC_ID = "mechanical/A-9402"
GAMMA = 1.05  # 6.2.4


def _formula(v, ctx):
    strength, span = v["design_strength"], v["span"]
    out = {"stress": v["moment_x"] * 1.0e6 / (GAMMA * v["net_modulus_x"])}
    if v["moment_y"]:
        out["stress"] += v["moment_y"] * 1.0e6 / (GAMMA * need(v, "net_modulus_y", "A moment about y"))
    uses = [out["stress"] / strength]
    twist = 0.0
    if v["torsion"]:
        twist = v["torsion"] * 1.0e6 / (2.0 * need(v, "enclosed_area", "Torsion") * need(v, "least_wall", "Torsion"))
        out["torsion_stress"] = twist
    for side, name in (("y", "shear_stress_y"), ("x", "shear_stress_x")):
        axis = "x" if side == "y" else "y"
        force = v["shear_" + side]
        if force:
            why = "A shear force along " + side
            first, inertia, wall = (
                need(v, "first_moment_" + axis, why),
                need(v, "inertia_" + axis, why),
                need(v, "wall_" + axis, why),
            )
            out[name] = force * 1.0e3 * first / (inertia * wall)
        elif not twist:
            continue
        uses.append((out.get(name, 0.0) + twist) / need(v, "shear_strength", "A shear stress"))
    limit = span / 180.0 if v["support"] == "simple" else 2.0 * span / 180.0
    share = 5.0 / 384.0 if v["support"] == "simple" else 1.0 / 8.0
    for load_, axis, name in (("wind_load", "x", "wind_deflection"), ("weight_load", "y", "weight_deflection")):
        if v[load_]:
            out[name] = share * v[load_] * span**4 / (YOUNG * need(v, "inertia_" + axis, "The deflection"))
            uses.append(out[name] / limit)
    out["deflection_limit"] = limit
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The transom")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium curtain wall transom (JGJ 102)",
        version="1.0.0",
        summary=(
            "Strength in bending about two axes, shear with torsion and deflection of an aluminium transom "
            "of a curtain wall, by JGJ 102-2003."
        ),
        keywords=(
            "curtain wall transom check aluminium",
            "aluminum transom biaxial bending glass weight",
            "facade horizontal member shear torsion",
            "玻璃幕墙 横梁 校核",
            "铝合金幕墙横梁 双向受弯 受剪 扭转",
            "JGJ 102 6.2",
        ),
        inputs=(
            load("moment_x", "Design moment from wind and earthquake.", "kN*m", "M_x"),
            load(
                "moment_y",
                "Design moment from the weight of glass and transom.",
                "kN*m",
                "M_y",
                default=0.0,
                default_reason="No weight.",
            ),
            positive("design_strength", "Design strength of the alloy for bending and axial force.", "MPa", "f"),
            positive("shear_strength", "Design strength of the alloy in shear.", "MPa", "f_v", required=False),
            positive("net_modulus_x", "Net section modulus for the wind.", "mm**3", "W_nx"),
            positive("net_modulus_y", "Net section modulus for the weight.", "mm**3", "W_ny", required=False),
            load(
                "shear_y",
                "Design shear force from wind and earthquake.",
                "kN",
                "V_y",
                default=0.0,
                default_reason="Not checked.",
            ),
            load(
                "shear_x",
                "Design shear force from the weight.",
                "kN",
                "V_x",
                default=0.0,
                default_reason="Not checked.",
            ),
            positive(
                "first_moment_x", "First moment of area at mid-depth for the wind.", "mm**3", "S_x", required=False
            ),
            positive(
                "first_moment_y", "First moment of area at mid-depth for the weight.", "mm**3", "S_y", required=False
            ),
            positive("wall_x", "Sum of the walls that carry V_y.", "mm", "t_x", required=False),
            positive("wall_y", "Sum of the walls that carry V_x.", "mm", "t_y", required=False),
            positive("inertia_x", "Second moment of area for the wind.", "mm**4", "I_x", required=False),
            positive("inertia_y", "Second moment of area for the weight.", "mm**4", "I_y", required=False),
            load(
                "torsion",
                "Design torsion from glass set off the axis of the transom.",
                "kN*m",
                "T",
                default=0.0,
                default_reason="No torsion.",
            ),
            positive(
                "enclosed_area",
                "Torsion: area inside the mid-line of a closed section.",
                "mm**2",
                "A_k",
                required=False,
            ),
            positive("least_wall", "Torsion: least wall of the closed section.", "mm", "t_k", required=False),
            positive("span", "Span of the transom, or length of a cantilever.", "mm", "l"),
            choice(
                "support",
                "Support of the transom.",
                "simple",
                "cantilever",
                default="simple",
                default_reason="Pinned to two mullions.",
            ),
            load(
                "wind_load",
                "Characteristic wind load along the transom, for the deflection.",
                "kN/m",
                "w_k",
                default=0.0,
                default_reason="Not checked.",
            ),
            load(
                "weight_load",
                "Characteristic weight along the transom, for the deflection.",
                "kN/m",
                "g_k",
                default=0.0,
                default_reason="Not checked.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the checks; at most 1.", "1", "U"),
            Output("stress", "Stress from bending about both axes.", "MPa", "σ"),
            Output("shear_stress_y", "Shear stress from V_y.", "MPa", "τ_y"),
            Output("shear_stress_x", "Shear stress from V_x.", "MPa", "τ_x"),
            Output("torsion_stress", "Shear stress from torsion.", "MPa", "τ_T"),
            Output("wind_deflection", "Deflection from wind.", "mm", "d_x"),
            Output("weight_deflection", "Sag from weight.", "mm", "d_y"),
            Output("deflection_limit", "Largest deflection allowed.", "mm", "d_lim"),
        ),
        formulas=(
            "σ = M_x/(γ·W_nx) + M_y/(γ·W_ny) ≤ f, γ = 1.05",
            "τ_y = V_y·S_x/(I_x·t_x), τ_x = V_x·S_y/(I_y·t_y); τ + τ_T ≤ f_v",
            "τ_T = T/(2·A_k·t_k) for a closed section",
            "d = 5·q·l⁴/(384·E·I) ≤ l/180; cantilever: q·l⁴/(8·E·I) ≤ 2·l/180",
            "U = largest of σ/f, (τ + τ_T)/f_v and d/d_lim",
        ),
        assumptions=(
            "Glass and seals hold the transom against sideways buckling.",
            ("The stress from torsion is added in full to the largest shear stress, which is on the safe side."),
            "E = 70000 MPa.",
        ),
        limitations=(
            FACADE_NOTE,
            "Torsion of open sections and thin walls are not covered.",
            "The sag that glass and seals can take may be smaller than l/180.",
        ),
        sources=(
            JGJ("6.2.4 to 6.2.7", "Transoms in biaxial bending and shear; deflection."),
            mechanics(
                "Torsion of thin closed sections", "Bredt's formula for the shear stress in a thin closed section."
            ),
        ),
        related=(
            "mechanical/A-9401",
            "mechanical/A-3001",
            "mechanical/A-1002",
        ),
        formula=_formula,
    )
)
