"""mechanical/A-6301 — bolts and rivets (IS 8147:1976)."""

from __future__ import annotations

from math import ceil, pi

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, choice, load, need, outside, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-6301"


def _formula(v, ctx):
    size, plate = v["diameter"], v["plate_thickness"]
    least = 10.0 if v["tension_force"] else 6.0
    if size < least * (1.0 - EPS):
        ctx.warn("too_small", f"The code asks for a diameter of at least {least:.0f} mm here.")
    sheared = 3.0 if v["edge"] == "sheared" else 0.0
    if v["edge_distance"] < (1.5 * size + sheared) * (1.0 - EPS):
        raise outside(
            CALC_ID,
            "the edge distance is below 1.5 diameters (3 mm more for sheared edges).",
            "Move the fastener inwards.",
        )
    edge = min(1.0, v["edge_distance"] / (2.0 * size + sheared))
    planes = 2.0 if v["planes"] == "double" else 1.0
    fit = 0.9 if v["hole"] == "clearance" else 1.0
    shear = v["shear_permissible"] * fit * planes * pi / 4.0 * size**2 / 1.0e3
    if v["countersink_depth"] > max(0.0, plate - 4.0) * (1.0 + EPS):
        raise outside(CALC_ID, "the countersink is deeper than the plate thickness less 4 mm.", "Use a thicker plate.")
    inner = 1.1 if v["planes"] == "double" else 1.0
    bearing = v["bearing_permissible"] * inner * edge * size * (plate - 0.5 * v["countersink_depth"]) / 1.0e3
    if v["outer_thickness"] is not None:
        bearing = min(bearing, v["bearing_permissible"] * edge * size * planes * v["outer_thickness"] / 1.0e3)
    grip = v["grip"] or 0.0
    if grip > 5.0 * size * (1.0 + EPS):
        raise outside(CALC_ID, "the grip is longer than five diameters.", "Use thicker fasteners.")
    extra = 1.0 + 0.01 * max(0.0, grip - 4.0 * size) / 1.5
    packing = 1.0 + 0.02 * max(0.0, v["packing"] - 6.0) / 1.5
    single = min(shear, bearing)
    out = {
        "shear_load": shear,
        "bearing_load": bearing,
        "permissible_load": single,
        "edge_factor": edge,
        "grip_factor": extra,
        "packing_factor": packing,
        "least_spacing": 2.5 * size,
    }
    uses = []
    if v["force"] is not None:
        count = max(v["force"] / shear * extra * packing, v["force"] / bearing * extra)
        out["fasteners"] = float(ceil(count * (1.0 - EPS)))
        if v["count"] is not None:
            uses.append(count / v["count"])
    if v["tension_force"]:
        area = need(v, "root_area", "Tension")
        pull = (
            need(v, "tension_permissible", "Tension")
            * area
            / 1.0e3
            * (2.0 / 3.0 if v["countersink_depth"] > 0.0 else 1.0)
        )
        out["tension_load"] = pull
        uses.append(v["tension_force"] / pull)
    if uses:
        out["utilization"] = max(uses)
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The fasteners are too weak.")
    if v["tension_force"] and v["force"]:
        ctx.warn(
            "combined", "The code gives no rule for shear and tension in the same fastener; both are checked alone."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolts and solid rivets in aluminium joints (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible shear, bearing and tension load of bolts and rivets in aluminium, with the rules "
            "for edge distance, countersinking, long grip and packing, by IS 8147."
        ),
        keywords=(
            "IS 8147 bolt rivet permissible stress aluminium",
            "aluminium bolted joint bearing edge distance permissible",
            "long grip packing countersunk rivet aluminium",
            "铝合金 印标 螺栓 铆钉 许用应力",
            "铝合金 IS 8147 沉头 长夹持 填板",
        ),
        inputs=(
            positive(
                "diameter",
                "Shank diameter of the bolt; for a solid rivet the hole diameter.",
                "mm",
                "d",
                metric_thread=True,
            ),
            choice("planes", "single or double shear.", "single", "double"),
            choice(
                "hole", "close for close-fitting bolts and rivets, clearance for bolts with play.", "close", "clearance"
            ),
            positive(
                "plate_thickness", "Thickness of the plate in bearing; in double shear the inner plate.", "mm", "t"
            ),
            positive(
                "outer_thickness",
                "Thickness of one outer plate in double shear, or of the other plate in single shear.",
                "mm",
                "t_1",
                required=False,
            ),
            positive(
                "edge_distance",
                "Distance from the middle of the fastener to the edge in the direction of the force.",
                "mm",
                "e",
            ),
            choice(
                "edge",
                "smooth for extruded, rolled or machined edges, sheared for cut edges.",
                "smooth",
                "sheared",
                default="smooth",
                default_reason="Extruded and machined edges are common.",
            ),
            positive(
                "shear_permissible",
                "Permissible shear stress of a close-fitting fastener: table 13, or shear strength/3.",
                "MPa",
                "p_s",
            ),
            positive(
                "bearing_permissible",
                "Permissible bearing stress of the plate alloy in single shear: table 4, or 0.9·f_u/1.4.",
                "MPa",
                "p_b",
            ),
            load(
                "countersink_depth",
                "Depth of the countersink in the plate.",
                "mm",
                "c",
                default=0.0,
                default_reason="Plain heads.",
            ),
            positive("grip", "Total thickness of the joined parts.", "mm", "g", required=False),
            load(
                "packing",
                "Thickness of packing plates; for packing on both sides the thicker one.",
                "mm",
                "p",
                default=0.0,
                default_reason="No packing.",
            ),
            load("force", "Shear force on the group, for the number of fasteners.", "kN", "V", required=False),
            Param(
                "count",
                "Number of fasteners in the group.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                required=False,
            ),
            load(
                "tension_force", "Tensile force in one fastener.", "kN", "T", default=0.0, default_reason="Shear joint."
            ),
            positive(
                "root_area",
                "Area at the root of the thread; for a rivet the area of the hole.",
                "mm**2",
                "A_r",
                required=False,
            ),
            positive(
                "tension_permissible",
                "Permissible tensile stress: table 13, or proof stress/4.",
                "MPa",
                "p_t",
                required=False,
            ),
        ),
        outputs=(
            Output("permissible_load", "Permissible shear load of one fastener.", "kN", "P"),
            Output("shear_load", "Value for shear.", "kN", "P_s"),
            Output("bearing_load", "Value for bearing.", "kN", "P_b"),
            Output("fasteners", "Number of fasteners needed.", "1", "n_req"),
            Output("tension_load", "Permissible tension in one fastener.", "kN", "P_t"),
            Output("utilization", "Largest use of the fasteners; at most 1.", "1", "U"),
            Output("edge_factor", "Factor for a small edge distance.", "1", "k_e"),
            Output("grip_factor", "Factor on the number for a long grip.", "1", "k_g"),
            Output("packing_factor", "Factor on the number for packing, shear only.", "1", "k_p"),
            Output("least_spacing", "Least spacing.", "mm", "s_min"),
        ),
        formulas=(
            "P_s = m·k·p_s·π·d²/4, m = 1 or 2 planes, k = 0.9 with play",
            "P_b = p_b·k_i·k_e·d·(t − c/2), k_i = 1.1 for the inner plate, else 1",
            "outer plates: P_b ≤ p_b·k_e·d·m·t_1",
            "k_e = e/(2·d) ≤ 1; sheared edge: e/(2·d + 3 mm)",
            "k_g = 1 + 0.01·(g − 4·d)/1.5 mm, g ≤ 5·d",
            "k_p = 1 + 0.02·(p − 6 mm)/1.5 mm",
            "n_req = max(V·k_g·k_p/P_s, V·k_g/P_b)",
            "P_t = p_t·A_r, countersunk 2/3 of it",
            "s_min = 2.5·d",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "All fasteners of the group carry the same share.",
        ),
        limitations=(
            IS_NOTE,
            "Cold-driven aluminium rivets should not carry tension.",
            "The plates must be checked too (A-2004). The maximum spacing is in A-6302.",
            "Hollow rivets: a third of the strength from tests.",
            "The part of the grip or packing below a full step of 1.5 mm counts in proportion.",
        ),
        sources=(is8147("9.2 and F-2.5", "Bolted and riveted joints."),),
        related=(
            "mechanical/A-6302",
            "mechanical/A-6001",
            "mechanical/A-6201",
            "mechanical/A-2004",
        ),
        formula=_formula,
    )
)
