"""mechanical/M-8310 — metal insert in a plastic part."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8310"
CYLINDER = Source(
    title="Plastic sheared off around an insert",
    license_status="own_derivation",
    note="The knurl holds the plastic so firmly that it shears off on the cylinder around the insert. Pull and torque share the shear strength of this "
    "cylinder: τ² = [F/(π·D·L)]² + [2·T/(π·D²·L)]². A screw that clamps a part lying on the plastic pulls at the insert with its full preload; a part "
    "that lies on the insert is clamped between metal and does not load the plastic.",
)


def _formula(v, ctx):
    d, big = v["insert_diameter"], v["boss_diameter"]
    if big <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the boss is not thicker than the insert.",
            hint="Give the outer diameter of the plastic around the insert, mostly about twice the insert diameter.",
        )
    strength = v["shear_strength"] * v["bond_share"] / 100.0
    surface = math.pi * d * v["insert_length"]
    pull = strength * surface
    twist = pull * d / 2.0
    section = math.pi / 4.0 * (big**2 - d**2)
    out = {
        "pull_out_force": pull,
        "twist_out_torque": twist / 1e3,
        "wall_thickness": (big - d) / 2.0,
        "boss_ratio": big / d,
    }
    if v["tensile_strength"] is not None:
        out["boss_tear_force"] = v["tensile_strength"] * section
        # length at which the boss tears as easily as the insert pulls out
        out["useful_length"] = v["tensile_strength"] * section / (strength * math.pi * d)
        if out["boss_tear_force"] < pull:
            ctx.warn(
                "boss_tears",
                "The boss tears off before the insert pulls out. A longer insert does not help; make the wall thicker.",
            )
    load, torque = v["axial_load"], v["torque"] * 1e3
    if v["tightening_torque"] is not None:
        if v["thread_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: thread_diameter is needed with the tightening torque.",
                hint="Give the thread diameter of the screw.",
            )
        preload = v["tightening_torque"] * 1e3 / (v["nut_factor"] * v["thread_diameter"])
        out["screw_preload"] = preload
        torque += v["tightening_torque"] * 1e3 * v["thread_share"] / 100.0
        if v["clamped_part"] == "on_plastic":
            load += preload
    if load > 0.0 or torque > 0.0:
        stress = math.hypot(load / surface, 2.0 * torque / (d * surface))
        out["shear_stress"] = stress
        out["safety"] = strength / stress
        out["length_needed"] = v["insert_length"] * v["required_safety"] / out["safety"]
        if "boss_tear_force" in out and load > 0.0:
            out["boss_safety"] = out["boss_tear_force"] / load
        if out["safety"] < v["required_safety"] * (1.0 - 1e-9):
            ctx.warn(
                "insert_fails",
                "The insert pulls or twists out below the required safety. Use a longer or thicker insert.",
            )
    if big < 1.5 * d:
        ctx.warn(
            "thin_boss", "The wall around the insert is thin. Hoop stress from cooling or pressing in can crack it."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Threaded insert in plastic: pull-out and twist-out",
        version="1.0.0",
        summary="Pull-out force and twist-out torque of a knurled metal insert in a plastic boss, with the load from a tightened screw.",
        keywords=(
            "threaded insert plastic",
            "heat-set insert",
            "insert pull-out force",
            "insert torque-out",
            "brass insert boss",
            "moulded-in insert",
            "塑料嵌件",
            "铜螺母拉拔力",
            "热熔螺母",
            "嵌件拉出力",
            "螺母柱",
        ),
        inputs=(
            positive("insert_diameter", "Outside diameter of the insert over the knurl.", "mm", "D"),
            positive("insert_length", "Length of the knurl that sits in the plastic.", "mm", "L"),
            positive("boss_diameter", "Outside diameter of the boss.", "mm", "D_b"),
            positive(
                "shear_strength", "Shear strength of the plastic at its temperature and load duration.", "MPa", "τ_B"
            ),
            positive(
                "bond_share",
                "Share of the cylinder surface in which the plastic really fills the knurl.",
                "percent",
                "q",
                default=100.0,
                default_reason="fully filled knurl; take less for pressed-in inserts",
                hard_max=100.0,
            ),
            optional("tensile_strength", "Tensile strength of the plastic, to check the boss.", "MPa", "R_m"),
            Param(
                "axial_load",
                "Pull on the insert from outside.",
                unit="N",
                symbol="F",
                default=0.0,
                default_reason="no pull",
                hard_min=0.0,
            ),
            Param(
                "torque",
                "Torque on the insert from outside.",
                unit="N*m",
                symbol="T",
                default=0.0,
                default_reason="no torque",
                hard_min=0.0,
            ),
            optional("tightening_torque", "Tightening torque of the screw.", "N*m", "M_A"),
            optional("thread_diameter", "Thread diameter of the screw.", "mm", "d", metric_thread=True),
            positive(
                "nut_factor",
                "Tightening torque over preload and thread diameter.",
                None,
                "K",
                default=0.2,
                default_reason="dry steel screw",
            ),
            positive(
                "thread_share",
                "Share of the tightening torque that goes through the thread into the insert.",
                "percent",
                "q_G",
                default=50.0,
                default_reason="about half; the rest is friction under the head",
                hard_max=100.0,
            ),
            Param(
                "clamped_part",
                "on_insert: the clamped part lies on the face of the insert. on_plastic: it lies on the boss and the screw pulls the insert up.",
                kind="choice",
                choices=("on_insert", "on_plastic"),
                default="on_insert",
                default_reason="recommended design",
            ),
            positive(
                "required_safety",
                "Required safety.",
                None,
                "S_req",
                default=2.0,
                default_reason="usual for short loads",
            ),
        ),
        outputs=(
            Output("pull_out_force", "Force that pulls the insert out.", "N", "F_B"),
            Output("twist_out_torque", "Torque that twists the insert out.", "N*m", "T_B"),
            Output("safety", "Safety against pulling and twisting out together.", "1", "S"),
            Output("length_needed", "Knurl length for the required safety.", "mm", "L_req"),
            Output("shear_stress", "Shear stress on the cylinder around the insert.", "MPa", "τ"),
            Output("screw_preload", "Preload of the screw.", "N", "F_V"),
            Output("boss_tear_force", "Force that tears the boss off below the insert.", "N", "F_R"),
            Output("boss_safety", "Safety of the boss against tearing.", "1", "S_b"),
            Output("useful_length", "Knurl length beyond which the boss is the weaker part.", "mm", "L_max"),
            Output("wall_thickness", "Wall around the insert.", "mm", "s"),
            Output("boss_ratio", "Boss diameter over insert diameter.", "1", "u"),
        ),
        formulas=(
            "F_B = q·τ_B·π·D·L, T_B = F_B·D/2",
            "F_V = M_A/(K·d), T_g = T + q_G·M_A, F_g = F + F_V with the part on plastic, else F",
            "τ = √{F_g² + (2·T_g/D)²}/(π·D·L), S = q·τ_B/τ, L_req = L·S_req/S",
            "F_R = R_m·π·(D_b² − D²)/4, S_b = F_R/F_g, L_max = F_R/(q·τ_B·π·D)",
            "s = (D_b − D)/2, u = D_b/D",
        ),
        assumptions=(
            "The plastic fails, not the insert or the screw.",
            "The shear stress is even over the length of the knurl.",
        ),
        limitations=(
            "Test the joint: plastic, moulding, heating and pressing in change the strength a lot.",
            "Under lasting load plastics creep; use the strength for that time, which is much lower.",
            "Glass fibres around the insert lie across the shear face or along it, depending on the moulding.",
        ),
        sources=(CYLINDER,),
        related=("mechanical/M-8307", "mechanical/M-8305"),
        formula=_formula,
    )
)
