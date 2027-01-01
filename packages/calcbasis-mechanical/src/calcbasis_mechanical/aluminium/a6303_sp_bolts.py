"""mechanical/A-6303 — rivets, bolts and friction bolts to SP 128.13330."""

from __future__ import annotations

from math import ceil, pi

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, passes, positive
from ._sp128 import SP_NOTE, WORKING, sp128

CALC_ID = "mechanical/A-6303"
FRICTION = {"blasted": 0.45, "etched": 0.40, "degreased": 0.15}  # table 40
MORE = {"direct": 1.0, "packing_or_one_sided": 1.1, "angle_cleat": 1.5}  # 10.2.3


def _formula(v, ctx):
    count = v["count"]
    out = {}
    if v["fastener"] == "friction_bolt":
        area, strength = need(v, "net_bolt_area", "A friction bolt"), need(v, "tension_strength", "A friction bolt")
        gamma = need(v, "friction_factor", "A friction bolt")
        preload = strength * area / 1.0e3
        per_plane = preload * 0.8 * FRICTION[need(v, "surface", "A friction bolt")] / gamma
        one = v["planes"] * v["working_factor"] * per_plane
        out |= {"preload": preload, "friction_per_plane": per_plane}
    else:
        size = need(v, "diameter", "A rivet or bolt")
        shear = v["planes"] * pi * size**2 / 4.0 * need(v, "shear_strength", "A rivet or bolt") / 1.0e3
        bearing = (
            size
            * need(v, "bearing_thickness", "A rivet or bolt")
            * need(v, "bearing_strength", "A rivet or bolt")
            / 1.0e3
        )
        one = min(shear, bearing)
        out |= {"shear_resistance": shear, "bearing_resistance": bearing}
        if v["fastener"] == "bolt" and v["thread_diameter"] is not None:
            if v["thread_diameter"] > size * (1.0 + EPS):
                raise bad("The thread root is wider than the bolt.", "Check the two diameters.")
            tension = pi * v["thread_diameter"] ** 2 / 4.0 * need(v, "tension_strength", "A bolt in tension") / 1.0e3
            out["tension_resistance"] = tension
        elif v["fastener"] == "rivet" and v["head_strength"] is not None:
            out["tension_resistance"] = 0.4 * pi * size**2 * v["head_strength"] / 1.0e3
    out["resistance_one"] = one
    out["resistance"] = one * count / MORE[v["attachment"]]
    needed = v["shear"] / one * MORE[v["attachment"]]
    out["needed_count"] = float(max(1, ceil(needed - EPS)))
    uses = [v["shear"] / out["resistance"]]
    if v["tension"] > 0.0:
        if v["fastener"] == "friction_bolt":
            raise bad("Friction bolts in tension are not covered.", "Leave the tension at 0.")
        if "tension_resistance" not in out:
            name = "thread_diameter" if v["fastener"] == "bolt" else "head_strength"
            need(v, name, "A fastener in tension")
        uses.append(v["tension"] / (count * out["tension_resistance"]))
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Riveted, bolted and friction bolted joints in aluminium (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Strength of rivets, bolts and preloaded friction bolts in aluminium by SP 128.13330.2016: shear, bearing, "
            "tension, friction, and the number of fasteners needed."
        ),
        keywords=(
            "SP 128.13330 aluminium bolts rivets shear bearing",
            "Russian code friction bolt aluminium",
            "заклепочные и болтовые соединения алюминий СП 128",
            "высокопрочные болты трение алюминиевые конструкции",
            "俄标 铝合金 螺栓 铆钉 抗剪 承压",
            "俄罗斯规范 铝结构 高强螺栓 摩擦",
        ),
        inputs=(
            choice("fastener", "Kind of fastener.", "bolt", "rivet", "friction_bolt"),
            load("shear", "Design force along the joint, through its centroid.", "kN", "N"),
            load(
                "tension",
                "Design force that pulls the fasteners along their axis.",
                "kN",
                "N_t",
                default=0.0,
                default_reason="A joint in shear.",
            ),
            Param("count", "Number of fasteners.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "planes",
                "Shear planes, or friction surfaces, per fastener.",
                symbol="n_s",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
                default=1.0,
                default_reason="A lap joint of two parts.",
            ),
            positive(
                "diameter",
                "Outer diameter of the bolt shank, or diameter of the rivet hole.",
                "mm",
                "d",
                required=False,
                metric_thread=True,
            ),
            positive(
                "bearing_thickness",
                "Smallest sum of the thicknesses that are pressed in one direction.",
                "mm",
                "t",
                required=False,
            ),
            positive("shear_strength", "Design shear strength of the bolt or rivet.", "MPa", "R_bs", required=False),
            positive(
                "bearing_strength",
                "Design bearing strength of the joined metal. The tables give it for an edge distance of 2·d; for 1.5·d "
                "take 60 % of it.",
                "MPa",
                "R_bp",
                required=False,
            ),
            positive(
                "tension_strength",
                "Design tensile strength of the bolt, R_bt, or of the high strength bolt, R_bh.",
                "MPa",
                "R_bt",
                required=False,
            ),
            positive("thread_diameter", "Root diameter of the thread.", "mm", "d_0", required=False),
            positive(
                "head_strength", "Rivet: design strength against tearing off the head.", "MPa", "R_rs", required=False
            ),
            positive("net_bolt_area", "Friction bolt: net area of the thread.", "mm**2", "A_bn", required=False),
            choice("surface", "Friction bolt: treatment of the surfaces.", *FRICTION, required=False),
            positive(
                "friction_factor",
                "Friction bolt: factor γ_h of table 42 of SP 16.13330.",
                "1",
                "γ_h",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.5,
                required=False,
            ),
            choice(
                "attachment",
                "direct; packing_or_one_sided (through packing, or a cover plate on one side: 10 % more fasteners); "
                "angle_cleat (outstanding leg fixed by a cleat: 50 % more).",
                *MORE,
                default="direct",
                default_reason="No packing and no cleat.",
            ),
            WORKING,
        ),
        outputs=(
            Output("utilization", "Larger of the utilizations in shear and in tension.", "1", "U"),
            Output("resistance", "Shear force that all fasteners can carry.", "kN", "N_R"),
            Output("needed_count", "Fasteners needed for the shear force.", "1", "n_req"),
            Output("resistance_one", "Shear force that one fastener can carry.", "kN", "N_1", intermediate=True),
            Output("shear_resistance", "One fastener: shear.", "kN", "N_s"),
            Output("bearing_resistance", "One fastener: bearing.", "kN", "N_p"),
            Output("tension_resistance", "One fastener: tension.", "kN", "N_tR"),
            Output("preload", "Friction bolt: tension to apply.", "kN", "P"),
            Output("friction_per_plane", "Friction bolt: force per friction surface.", "kN", "Q_bh"),
        ),
        formulas=(
            "N_s = n_s·π·d²/4·R_bs",
            "N_p = d·t·R_bp",
            "N_tR = π·d_0²/4·R_bt (bolt), 0.4·π·d²·R_rs (rivet head)",
            "P = R_bt·A_bn, Q_bh = P·0.8·μ/γ_h, μ = 0.45, 0.40, 0.15",
            "N_1 = min(N_s, N_p), or n_s·γ_c·Q_bh for friction bolts",
            "N_R = n·N_1/k, k = 1, 1.1 or 1.5 by the attachment",
            "n_req = k·N/N_1, rounded up",
            "U = max(N/N_R, N_t/(n·N_tR))",
        ),
        assumptions=(
            SP_NOTE,
            "The force spreads evenly over the fasteners.",
            "The working condition factor counts for friction bolts only, as in the formulas of the code.",
        ),
        limitations=(
            "The strengths are inputs. The code has them in tables 5 to 7 and 9 for each alloy.",
            "Spacing and edge distances are not checked, nor is the net section (A-2005).",
            "Bolts in shear and tension at once are checked for each on its own, as the code says.",
        ),
        sources=(sp128("10.2, table 39; 10.3, table 40, formulas (88) to (92)", "Rivets, bolts and friction bolts."),),
        related=("mechanical/A-2005", "mechanical/A-6001", "mechanical/A-6004"),
        formula=_formula,
    )
)
