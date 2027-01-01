"""mechanical/A-9412 — brackets, screws and bolts of curtain walls (JGJ 102-2003)."""

from __future__ import annotations

from math import hypot, pi

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, need, passes, positive
from ._jgj import J102_NOTE, jgj102

CALC_ID = "mechanical/A-9412"


def _formula(v, ctx):
    holes = [(row["x"], row["y"]) for row in v["fasteners"]]
    count = len(holes)
    cx, cy = sum(x for x, _ in holes) / count, sum(y for _, y in holes) / count
    polar = sum((x - cx) ** 2 + (y - cy) ** 2 for x, y in holes)
    side, down = v["force_x"], v["force_y"]
    torque = down * (v["load_x"] - cx) - side * (v["load_y"] - cy)
    if polar <= 0.0 and abs(torque) > EPS * (abs(side) + abs(down) + EPS):
        raise bad("One fastener cannot carry a torque.", "Use two or more fasteners, or move the load to the fastener.")
    turn = torque / polar if polar else 0.0
    each = max(hypot(side / count - turn * (y - cy), down / count + turn * (x - cx)) for x, y in holes)
    size = v["diameter"]
    core = v["core_diameter"] or size
    if core > size * (1.0 + EPS):
        raise bad("The core is thicker than the fastener.", "Check core_diameter.")
    shear = v["shear_planes"] * pi * core**2 / 4.0 * v["fastener_shear_strength"] / 1.0e3
    bearing = size * v["thickness"] * v["bearing_strength"] / 1.0e3
    out = {
        "fastener_force": each,
        "shear_resistance": shear,
        "bearing_resistance": bearing,
        "torque": torque / 1.0e3,
        "polar_sum": polar,
    }
    uses = [each / shear, each / bearing]
    if v["joint"] == "transom":
        if need(v, "bracket_thickness", "The bracket of a transom") < 3.0 * (1.0 - EPS):
            ctx.warn("thin_bracket", "The bracket is thinner than 3 mm.")
    else:
        if count < 2:
            ctx.warn("too_few_bolts", "Each load-bearing joint needs at least two bolts.")
        if size < 10.0 * (1.0 - EPS):
            ctx.warn("small_bolts", "The bolts should not be smaller than 10 mm.")
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The fastener")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screws and bolts of curtain wall brackets under an offset load (JGJ 102)",
        version="1.0.0",
        summary=(
            "Largest shear on the screws or bolts that fix a transom bracket to a mullion, or a mullion to "
            "the building, with the torque of an offset load, and the detail rules of JGJ 102."
        ),
        keywords=(
            "curtain wall transom bracket screws",
            "mullion anchor bolts offset load",
            "eccentric bolt group facade bracket aluminum",
            "幕墙 横梁 角码 螺钉",
            "立柱 连接螺栓 抗剪 抗扭 JGJ 102",
        ),
        inputs=(
            choice(
                "joint",
                ("transom for the bracket between transom and mullion, building for the fixing of the mullion."),
                "transom",
                "building",
            ),
            Param(
                "fasteners",
                "Positions of the fasteners in the leg.",
                kind="table",
                symbol="i",
                max_rows=20,
                fields=(
                    Param("x", "Horizontal position.", unit="mm", symbol="x"),
                    Param("y", "Vertical position.", unit="mm", symbol="y"),
                ),
            ),
            Param(
                "force_x",
                "Design force, horizontal in the plane of the leg, such as wind.",
                unit="kN",
                symbol="V_x",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            Param(
                "force_y",
                "Design force, vertical, positive upwards. Weight has a minus sign.",
                unit="kN",
                symbol="V_y",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            Param("load_x", "Horizontal position of the force.", unit="mm", symbol="x_F"),
            Param("load_y", "Vertical position of the force.", unit="mm", symbol="y_F"),
            positive("diameter", "Diameter of the fastener.", "mm", "d", metric_thread=True),
            positive(
                "core_diameter", "Diameter in the shear plane, if the thread is there.", "mm", "d_e", required=False
            ),
            positive(
                "shear_planes",
                "Shear planes per fastener.",
                "1",
                "n_v",
                whole=True,
                default=1,
                default_reason="Bracket on one side.",
            ),
            positive("fastener_shear_strength", "Design shear strength of the fastener.", "MPa", "f_v"),
            positive("thickness", "Smaller thickness that presses on the fastener.", "mm", "t"),
            positive("bearing_strength", "Design bearing strength of that part.", "MPa", "f_c"),
            positive("bracket_thickness", "Thickness of the bracket of a transom.", "mm", "t_b", required=False),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("fastener_force", "Largest shear on one fastener.", "kN", "N_max"),
            Output("shear_resistance", "Shear resistance of one fastener.", "kN", "N_v"),
            Output("bearing_resistance", "Bearing resistance at one fastener.", "kN", "N_c"),
            Output("torque", "Torque about the centre of the fasteners.", "kN*m", "T"),
            Output("polar_sum", "Sum of the squared distances from the centre.", "mm**2", "Σr²"),
        ),
        formulas=(
            "T = V_y·(x_F − x_c) − V_x·(y_F − y_c), Σr² = Σ((x_i − x_c)² + (y_i − y_c)²)",
            "N_x = V_x/n − T·(y_i − y_c)/Σr², N_y = V_y/n + T·(x_i − x_c)/Σr²",
            "N_max = max √(N_x² + N_y²)",
            "N_v = n_v·(π·d_e²/4)·f_v",
            "N_c = d·t·f_c",
            "transom: t_b ≥ 3 mm; building: at least 2 bolts, d ≥ 10 mm",
            "U = max(N_max/N_v, N_max/N_c)",
        ),
        assumptions=("The bracket is stiff, and all fasteners are equal.",),
        limitations=(
            J102_NOTE,
            ("Pull on the fasteners from forces out of the plane of the leg is not covered: see A-6001."),
            "Check the bracket itself for bending. Part both metals where steel touches aluminium.",
            "The strengths come from GB 50429 for aluminium and from the steel code for steel parts.",
        ),
        sources=(
            jgj102(
                "6.3.11 to 6.3.13",
                "Brackets and bolts must carry shear and torsion; least thickness, number and size. The fastener forces follow from statics.",
            ),
        ),
        related=(
            "mechanical/A-6001",
            "mechanical/A-9402",
            "mechanical/A-9401",
        ),
        formula=_formula,
    )
)
