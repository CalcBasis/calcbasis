"""mechanical/K-6317 — lifting tower with guys and hydraulic jacks on top."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6317"


def _formula(v, ctx):
    height, load, own = v["height"], v["top_load"], v["tower_weight"]
    slope = math.radians(v["guy_angle"])
    run = v["guy_height"] / math.sin(slope)
    if v["guy_height"] > height * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: the guys are fixed above the tower.", hint="Check guy_height.")
    flat = math.cos(slope)
    spring = v["guys_per_side"] * v["guy_modulus"] * v["guy_area"] / run * flat**2  # kN/m, one side, level
    hold = v["guys_per_side"] * v["pretension"] * flat  # level pull of one side at rest
    arm = height / v["guy_height"]
    lean = load / v["lean_ratio"] + 0.5 * own / v["lean_ratio"]
    push = arm * (v["load_push"] * load + lean) + v["wind_load"] * height**2 / (2.0 * v["guy_height"])
    # Push for each metre that the tower moves at the height of the guys.
    soft = (load * height + 0.5 * own * height) / v["guy_height"] ** 2
    slack = False
    move = push / (2.0 * spring - soft) if 2.0 * spring > soft else math.inf
    if move * spring > hold:  # the lee guys go slack
        slack = True
        move = (push - hold) / (spring - soft) if spring > soft else math.inf
    if not math.isfinite(move) or move < 0.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the guys are too soft to hold the tower.", hint="Use thicker or flatter guys."
        )
    many = v["guys_per_side"]
    tight = (hold + spring * move) / flat / many
    loose = 0.0 if slack else (hold - spring * move) / flat / many
    planes = v["guy_planes"]
    across = many * v["pretension"] * 2.0 * (planes - 1.0)
    down = (many * (tight + loose) + across) * math.sin(slope)
    axial = load + own + down
    out = {
        "guy_force": tight,
        "lee_guy_force": loose,
        "top_movement": 1000.0 * move * arm,
        "level_force": push,
        "guy_down_force": down,
        "base_force": axial,
        "anchor_uplift": many * tight * math.sin(slope),
        "anchor_pull": many * tight * flat,
        "guy_stiffness": 2.0 * spring / 1000.0 if not slack else spring / 1000.0,
    }
    if slack:
        ctx.warn("lee_guy_slack", "The guys on the lee side go slack. Raise the pretension.")
    if v["guy_capacity"] is not None:
        out["guy_utilization"] = 100.0 * tight / v["guy_capacity"]
        if out["guy_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("guy_overloaded", "The guy force is above its permissible force.")
    if v["inertia"] is not None:
        euler = math.pi**2 * v["elastic_modulus"] * v["inertia"] * 0.01 / v["guy_height"] ** 2
        press = axial - 0.5 * own
        if press >= euler:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the tower buckles.", hint="Use a stiffer tower or guys at more levels."
            )
        bow = v["guy_height"] / v["bow_ratio"]
        moment = (v["wind_load"] * v["guy_height"] ** 2 / 8.0 + press * bow) / (1.0 - press / euler)
        out |= {"buckling_load": euler, "buckling_safety": euler / press, "tower_moment": moment}
        if v["chord_area"] is not None and v["chord_distance"] is not None:
            chord = axial / 4.0 + moment / (2.0 * v["chord_distance"])
            out |= {"chord_force": chord, "chord_stress": 10.0 * chord / v["chord_area"]}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Guyed tower for heavy lifting with jacks",
        version="1.0.1",
        summary="Guy forces, movement at the top, base force and buckling of a lifting tower that is hinged at its foot and held by guys, with lean, wind and the push of the load.",
        keywords=(
            "strand jack lifting tower guy force",
            "guyed lifting tower heavy lift",
            "hydraulic lifting tower stability",
            "tower with guys sway stiffness pretension",
            "液压提升 塔架 缆风绳",
            "提升塔架 稳定 缆风 预紧力",
            "液压同步提升 塔架 轴力",
            "门架 提升塔 缆风绳 拉力",
        ),
        inputs=(
            positive("height", "Height of the tower, from the foot to the jacks.", "m", "H"),
            positive("top_load", "Load on top, with jacks and top beam.", "kN", "P"),
            positive("tower_weight", "Weight of the tower.", "kN", "G"),
            positive("guy_height", "Height where the guys are fixed.", "m", "h"),
            Param("guy_angle", "Angle of the guys to the level.", unit="deg", symbol="α", hard_min=10.0, hard_max=80.0),
            Param(
                "guys_per_side",
                "Guys that pull to one side in the plane of the push.",
                symbol="n",
                whole=True,
                default=1.0,
                default_reason="one guy on each side",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "guy_planes",
                "Planes with guys: 2 if there are also guys square to the push.",
                symbol="k",
                whole=True,
                default=2.0,
                default_reason="guys to four sides",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("guy_area", "Metal area of one guy.", "mm**2", "A_s"),
            positive(
                "guy_modulus",
                "Elastic modulus of the guys.",
                "GPa",
                "E_s",
                default=110.0,
                default_reason="example for a wire rope with steel core, ask the maker",
            ),
            positive("pretension", "Pull of each guy at rest.", "kN", "T_0"),
            optional_zero("wind_load", "Wind on the tower for each metre of height.", "kN/m", "w", "no wind"),
            optional_zero("load_push", "Push of the load at the top, as part of the load.", "1", "μ", "no push"),
            positive(
                "lean_ratio",
                "Height over lean of the tower.",
                "1",
                "k_l",
                default=300.0,
                default_reason="example, use your tolerance",
            ),
            positive("guy_capacity", "Permissible force of one guy.", "kN", "T_a", required=False),
            positive("inertia", "Second moment of area of the tower, for buckling.", "cm**4", "I", required=False),
            positive(
                "bow_ratio",
                "Height over bow of the tower.",
                "1",
                "k_e",
                default=500.0,
                default_reason="example, use your tolerance",
            ),
            positive("chord_area", "Area of one of four chords.", "cm**2", "A_c", required=False),
            positive("chord_distance", "Distance of the chords.", "m", "b", required=False),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("guy_force", "Largest pull of a guy.", "kN", "T_1"),
            Output("lee_guy_force", "Pull of a guy on the lee side.", "kN", "T_2"),
            Output("guy_utilization", "Guy force in percent of the permissible one.", "percent", "η"),
            Output("top_movement", "Movement of the tower top.", "mm", "u"),
            Output("level_force", "Level force at the guys without the effect of the movement.", "kN", "F_h"),
            Output("base_force", "Vertical force at the foot.", "kN", "N"),
            Output("guy_down_force", "Part of it from the guys.", "kN", "N_s"),
            Output("anchor_pull", "Level pull on the anchor of one side.", "kN", "A_h"),
            Output("anchor_uplift", "Uplift of the anchor of one side.", "kN", "A_v"),
            Output("guy_stiffness", "Level stiffness of the guys that pull.", "kN/mm", "c_s"),
            Output("buckling_load", "Buckling load between foot and guys.", "kN", "N_E"),
            Output("buckling_safety", "Buckling load over the force in the tower.", "1", "ν"),
            Output("tower_moment", "Largest moment between foot and guys.", "kN*m", "M"),
            Output("chord_force", "Largest force of a chord.", "kN", "S"),
            Output("chord_stress", "Stress of this chord.", "MPa", "σ"),
        ),
        formulas=(
            "s = h/sin α, c = n·E_s·A_s·cos²α/s, Z_0 = n·T_0·cos α",
            "F_h = [H·(μ·P + (P + G/2)/k_l) + w·H²/2]/h, c_2 = (P + G/2)·H/h²",
            "v = F_h/(2·c − c_2) if c·v ≤ Z_0, or v = (F_h − Z_0)/(c − c_2), u = v·H/h",
            "T_1 = (Z_0 + c·v)/(n·cos α), T_2 = max(Z_0 − c·v, 0)/(n·cos α)",
            "N_s = n·[T_1 + T_2 + 2·T_0·(k − 1)]·sin α, N = P + G + N_s",
            "A_h = n·T_1·cos α, A_v = n·T_1·sin α, η = T_1/T_a",
            "N_E = π²·E·I/h², N_1 = N − G/2, ν = N_E/N_1",
            "M = (w·h²/8 + N_1·h/k_e)/(1 − N_1/N_E)",
            "S = N/4 + M/(2·b), σ = S/A_c",
        ),
        assumptions=(
            "The tower turns freely at its foot, so the guys alone hold it upright.",
            "The guys act as straight springs. Their sag is left out.",
            "The load follows the movement of the top and stays vertical. The change of the guy angle by this movement is left out.",
            "Wind and push act in the plane of the guys.",
            "The chord force takes the axial force at the foot together with the largest moment further up, which is a little on the safe side.",
        ),
        limitations=(
            "A slack or long guy sags and is softer at first. Give it enough pretension.",
            "Check the wind square to this plane and at 45 degrees too.",
            "The lattice of the tower makes it softer in shear. Use a reduced second moment of area.",
            "Two towers with a beam on top share the push. Look at the whole system.",
            "The settling of the ground and the order of the lift need their own plan.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-6301",
            "mechanical/K-7106",
            "mechanical/K-5005",
            "mechanical/K-6307",
        ),
        formula=_formula,
    )
)
