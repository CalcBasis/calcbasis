"""mechanical/K-5210 — balance of a tower crane during climbing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5210"


def _formula(v, ctx):
    jack = v["jack_offset"]
    fixed = (
        (v["jib_mass"], v["jib_center"]),
        (v["counter_jib_mass"], -v["counter_jib_center"]),
        (v["counterweight"], -v["counterweight_radius"]),
        (v["head_mass"], v["head_center"]),
    )
    moving = v["trolley_mass"] + v["balance_mass"]
    if moving <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing can move to balance the crane.",
            hint="Enter the mass of the trolley, or a mast section as balance mass.",
        )
    static = sum(m * (x - jack) for m, x in fixed)
    needed = jack - static / moving
    lifted = sum(m for m, _ in fixed) + moving
    place = v["trolley_radius"] if v["trolley_radius"] is not None else needed
    rest = GRAVITY * (static + moving * (place - jack))
    if needed < v["smallest_radius"] or needed > v["largest_radius"]:
        ctx.warn("no_balance", "The trolley cannot reach the place of balance. Change the balance mass.")
    return {
        "balance_radius": needed,
        "lifted_mass": lifted,
        "jack_force": lifted * GRAVITY,
        "rest_moment": rest,
        "roller_force": abs(rest) / v["roller_distance"],
        "moment_per_metre": moving * GRAVITY,
        "empty_moment": GRAVITY * static,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane climbing: place of balance",
        version="1.0.0",
        summary="Trolley radius that balances the upper part of a tower crane on the climbing cylinder, the cylinder force, and the guide roller forces when it is not balanced.",
        keywords=(
            "tower crane climbing balance",
            "tower crane jacking trolley position",
            "climbing frame roller force",
            "top climbing balance moment",
            "塔吊 顶升 配平",
            "顶升 小车位置 平衡",
            "塔式起重机 顶升 套架 滚轮",
        ),
        inputs=(
            positive("jib_mass", "Mass of the jib with its ties.", "t", "m_j"),
            positive("jib_center", "Center of this mass from the axis of the mast.", "m", "x_j"),
            positive("counter_jib_mass", "Mass of the counter jib with the winch.", "t", "m_g"),
            positive("counter_jib_center", "Center of this mass behind the axis of the mast.", "m", "x_g"),
            optional_zero("counterweight", "Mass of the counterweight in place during climbing.", "t", "m_c", "none"),
            optional_zero(
                "counterweight_radius", "Center of the counterweight behind the axis.", "m", "x_c", "not used"
            ),
            optional_zero(
                "head_mass", "Mass of tower head, cab, slewing part and climbing frame.", "t", "m_h", "not counted"
            ),
            Param(
                "head_center",
                "Center of this mass from the axis. Positive toward the jib.",
                unit="m",
                symbol="x_h",
                default=0.0,
                default_reason="on the axis",
            ),
            optional_zero("trolley_mass", "Mass of trolley and hook block.", "t", "m_t", "none"),
            optional_zero("balance_mass", "Mass on the hook, often a mast section.", "t", "m_b", "empty hook"),
            Param(
                "jack_offset",
                "Climbing cylinder from the axis of the mast. Positive toward the jib.",
                unit="m",
                symbol="e",
                default=0.0,
                default_reason="on the axis",
            ),
            positive("roller_distance", "Vertical distance between upper and lower guide rollers.", "m", "h_r"),
            positive(
                "trolley_radius",
                "Real radius of the trolley. Empty: at the place of balance.",
                "m",
                "x",
                required=False,
            ),
            optional_zero("smallest_radius", "Smallest radius of the trolley.", "m", "x_min", "at the axis"),
            Param(
                "largest_radius",
                "Largest radius of the trolley.",
                unit="m",
                symbol="x_max",
                default=100.0,
                default_reason="longer than most jibs; enter the real one",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("balance_radius", "Radius of the trolley for balance.", "m", "x_0"),
            Output("lifted_mass", "Mass on the climbing cylinder.", "t", "m_u"),
            Output("jack_force", "Force of the climbing cylinder, without friction.", "kN", "F_c"),
            Output("rest_moment", "Moment that is left. Positive: toward the jib.", "kN*m", "M"),
            Output("roller_force", "Force of the upper and of the lower guide rollers from this moment.", "kN", "F_r"),
            Output("moment_per_metre", "Change of the moment when the trolley moves by one metre.", "kN", "M_x"),
            Output("empty_moment", "Moment without trolley and balance mass.", "kN*m", "M_0"),
        ),
        formulas=(
            "S = m_j·(x_j − e) − m_g·(x_g + e) − m_c·(x_c + e) + m_h·(x_h − e)",
            "x_0 = e − S/(m_t + m_b)",
            "m_u = m_j + m_g + m_c + m_h + m_t + m_b, F_c = m_u·g",
            "M = g·(S + (m_t + m_b)·(x − e)), M_0 = g·S",
            "F_r = |M|/h_r, M_x = (m_t + m_b)·g",
        ),
        assumptions=(
            "The jib points in the direction of the opening of the climbing frame and does not turn.",
            "No wind. All masses are known from the manual of the crane.",
        ),
        limitations=(
            "The manual of the crane sets the balance, the counterweights and the largest wind for climbing. This page does not replace it.",
            "Test the balance in practice: the rollers must come free of the mast before the crane rises.",
            "Rollers on several faces share the force. The page gives the sum on one side.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5108", "mechanical/K-5003", "mechanical/K-7002"),
        formula=_formula,
    )
)
