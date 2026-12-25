"""mechanical/R-7107 — Local pressure behind a tendon anchor (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    STEEL,
)
from ._beam import cube as cube_of
from ._prestress import (
    CONCRETE,
    CONTROL,
    SCOPE,
    gb50010,
    interpolate,
)

CALC_ID = "mechanical/R-7107"


def _formula(v, ctx):
    cube = v["cube_strength"]
    if not 20.0 * (1.0 - 1e-9) <= cube <= 80.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cube strength must lie between 20 and 80 MPa.",
            hint="The tables run from C20 to C80.",
        )
    fc = interpolate([(cube_of(g), values[0]) for g, values in CONCRETE.items()], cube)
    high = max(cube - 50.0, 0.0) / 30.0
    crush, soft = 1.0 - 0.2 * high, 1.0 - 0.15 * high
    force = 1.2 * v["control_stress"] * v["tendon_area"]
    if v["unbonded"] == "yes":
        if v["strength"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: unbonded tendons need strength.", hint="1860 MPa for the usual strands."
            )
        force = max(force, v["strength"] * v["tendon_area"])
    size = min(v["anchor_diameter"] + 2.0 * v["plate_thickness"], v["plate_side"])
    if v["edge_distance"] < v["plate_side"] / 2.0 * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate reaches over the edge of the concrete.",
            hint="edge_distance is measured from the centre of the anchor.",
        )
    room = v["edge_distance"]
    if v["anchor_spacing"] is not None:
        room = min(room, v["anchor_spacing"] / 2.0)
    reach = min(size, room - size / 2.0)
    if reach < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pressed areas of neighbouring anchors overlap.",
            hint="Raise anchor_spacing or enter a common plate.",
        )
    loaded = math.pi * size**2 / 4.0
    net = loaded - math.pi * v["duct_diameter"] ** 2 / 4.0
    if net <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the duct is as large as the pressed area.", hint="Check duct_diameter."
        )
    base = math.pi * (size + 2.0 * reach) ** 2 / 4.0
    gain = math.sqrt(base / loaded)
    bar = math.pi * v["bar_diameter"] ** 2 / 4.0
    core_size, pitch = v["core_size"], v["pitch"]
    if v["steel_type"] == "mesh":
        if v["mesh_bars"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a mesh needs mesh_bars.", hint="Number of bars in each direction."
            )
        core = core_size**2
        ratio = 2.0 * v["mesh_bars"] * bar / (core_size * pitch)
    else:
        core = math.pi * core_size**2 / 4.0
        ratio = 4.0 * bar / (core_size * pitch)
    if core <= loaded:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the core inside the steel must be larger than the pressed area.",
            hint="Make the mesh or the spiral wider.",
        )
    core_gain = 1.0 if core <= 1.25 * loaded else math.sqrt(min(core, base) / loaded)
    fyv = STEEL[v["steel"]][1]
    limit = 1.35 * crush * gain * fc * net
    strength = 0.9 * (crush * gain * fc + 2.0 * soft * ratio * core_gain * fyv) * net
    needed = max((force / (0.9 * net) - crush * gain * fc) / (2.0 * soft * core_gain * fyv), 0.005)
    use = force / min(limit, strength)
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The force is above the limit of the concrete area. More steel does not help. Use a larger plate or stronger concrete.",
        )
    elif use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The force is above the strength. Use more steel behind the anchor.")
    if ratio < 0.005 * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The steel ratio is below the smallest value of 0.5 %.")
    if not 30.0 <= pitch <= 80.0:
        ctx.warn("pitch", "The pitch of the mesh or spiral should be 30 to 80 mm.")
    return {
        "design_force": force / 1e3,
        "capacity": min(limit, strength) / 1e3,
        "utilization": 100.0 * use,
        "section_limit": limit / 1e3,
        "steel_capacity": strength / 1e3,
        "pressed_size": size,
        "net_area": net,
        "base_area": base,
        "gain": gain,
        "core_gain": core_gain,
        "steel_ratio": 100.0 * ratio,
        "needed_ratio": 100.0 * needed,
        "concrete_strength": fc,
        "steel_depth": core_size,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Local pressure behind a tendon anchor (GB/T 50010)",
        version="1.0.0",
        summary="Pressure of a post-tensioning anchor on the concrete behind its plate, with a steel mesh or a spiral, for the strength on the day of stressing, to GB/T 50010, 6.6 and 10.3.8.",
        keywords=(
            "anchorage zone",
            "local bearing",
            "bearing plate",
            "post-tensioning",
            "spiral",
            "steel mesh",
            "GB/T 50010",
            "锚固区局部受压",
            "锚垫板",
            "间接钢筋",
            "方格网",
            "螺旋筋",
        ),
        inputs=(
            CONTROL,
            positive("tendon_area", "Area of the tendon at this anchor.", "mm**2", "A_p"),
            Param(
                "unbonded",
                "Whether the tendon stays unbonded. Then the full strength of the tendon counts too.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a grouted tendon",
            ),
            positive("strength", "Characteristic strength of the unbonded tendon.", "MPa", "f_ptk", False),
            positive("anchor_diameter", "Diameter of the anchor head on the plate.", "mm", "D"),
            positive("plate_thickness", "Thickness of the plate.", "mm", "t"),
            positive("plate_side", "Shorter side of the plate, or its diameter.", "mm", "a_1"),
            zero("duct_diameter", "Diameter of the duct behind the plate.", "mm", "d_d", "no duct taken off"),
            positive(
                "edge_distance",
                "Distance from the centre of the anchor to the nearest edge of the concrete.",
                "mm",
                "c",
            ),
            positive("anchor_spacing", "Distance between the centres of neighbouring anchors.", "mm", "s_a", False),
            positive(
                "cube_strength", "Cube strength of the concrete on the day of stressing, 20 to 80 MPa.", "MPa", "f_cur"
            ),
            Param("steel_type", "spiral or mesh of bars behind the plate.", kind="choice", choices=("spiral", "mesh")),
            positive("bar_diameter", "Diameter of the bars of the spiral or mesh.", "mm", "d_v"),
            positive("pitch", "Pitch of the spiral, or distance between the layers of the mesh.", "mm", "s"),
            positive(
                "core_size",
                "Inner diameter of the spiral, or side of a square mesh inside its outer bars.",
                "mm",
                "d_c",
            ),
            positive("mesh_bars", "Number of bars of the mesh in each direction.", "1", "n", False),
            Param(
                "steel",
                "Grade of these bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HPB300",
                default_reason="the usual steel of spirals",
            ),
        ),
        outputs=(
            Output("capacity", "Force that the zone behind the anchor carries.", "kN", "F_u"),
            Output("design_force", "Design force of the anchor.", "kN", "F_l"),
            Output("utilization", "Force over this strength.", "percent", "η"),
            Output("section_limit", "Limit from the size of the concrete area.", "kN", "F_max"),
            Output("steel_capacity", "Strength of concrete and steel together.", "kN", "F_s"),
            Output("pressed_size", "Diameter of the pressed area behind the plate.", "mm", "d_l"),
            Output("net_area", "Pressed area without the duct.", "mm**2", "A_ln"),
            Output("base_area", "Area to which the load spreads.", "mm**2", "A_b"),
            Output("gain", "Gain from the concrete around the plate.", "1", "β_l"),
            Output("core_gain", "Gain for the core inside the steel.", "1", "β_cor"),
            Output("steel_ratio", "Volume of the steel over the volume of the core.", "percent", "ρ_v"),
            Output("needed_ratio", "Needed ratio of steel, at least 0.5 %.", "percent", "ρ_req"),
            Output("concrete_strength", "Design strength of the concrete on that day.", "MPa", "f_cr"),
            Output("steel_depth", "Smallest depth of the spiral or mesh behind the plate.", "mm", "h_c"),
        ),
        formulas=(
            "F_l = 1.2·σ_con·A_p, unbonded: at least f_ptk·A_p",
            "d_l = min(D + 2·t, a_1), A_l = π·d_l²/4, A_ln = A_l − π·d_d²/4",
            "A_b = π·(d_l + 2·r)²/4, r = min(d_l, c − d_l/2, s_a/2 − d_l/2), β_l = √(A_b/A_l)",
            "F_max = 1.35·β_c·β_l·f_cr·A_ln",
            "F_s = 0.9·(β_c·β_l·f_cr + 2·α·ρ_v·β_cor·f_yv)·A_ln",
            "Spiral: ρ_v = 4·A_v/(d_c·s). Mesh: ρ_v = 2·n·A_v/(d_c·s), A_v = π·d_v²/4",
            "β_cor = √(A_cor/A_l) with A_cor ≤ A_b, or 1 if A_cor ≤ 1.25·A_l; A_cor = π·d_c²/4 or d_c²",
            "F_u = min(F_max, F_s), η = F_l/F_u",
            "ρ_req = max{[F_l/(0.9·A_ln) − β_c·β_l·f_cr]/(2·α·β_cor·f_yv), 0.5 %}",
            "β_c = 1 to 0.8 and α = 1 to 0.85 for 50 to 80 MPa, h_c = d_c",
        ),
        assumptions=(
            "The plate spreads the force of the anchor head at 45 degrees.",
            "The pressed area is a circle around the tendon, also on a square plate. This is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "For plain steel plates. Cast anchors with ribs are tested by their maker and follow those tests (10.3.8).",
            "The steel must reach at least as deep as the core is wide.",
            "Splitting further inside needs its own bars (mechanical/R-7108).",
        ),
        sources=(
            gb50010("10.3.8", "Force, spread of the plate and smallest steel ratio."),
            gb50010("6.6.1, 6.6.2, 6.6.3", "Local pressure with spirals and meshes."),
        ),
        related=(
            "mechanical/R-7108",
            "mechanical/R-7001",
            "mechanical/C-1408",
        ),
        formula=_formula,
    )
)
