"""mechanical/M-3507 — life and static safety of a ball spline under torque and radial load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import whole
from ._linear import CONTACT, LOAD, STROKES, TEMPERATURE, hours, short_stroke
from ._strength import need, optional

CALC_ID = "mechanical/M-3507"
THK_SPLINE = Source(
    title="THK General Catalog, Ball Spline: Point of Selection",
    publisher="THK Co., Ltd.",
    license_status="method_cited",
    section="A3-6 ff., formulas 7 to 15",
    url="https://tech.thk.com/en/products/pdf/en_a03_006.pdf",
    note="Read for the equivalent radial load, the life under torque and radial load and the static safety. Life for 50 km.",
)


def _formula(v, ctx):
    torque, radial, tilt = v["torque"], v["radial_load"], v["tilting_moment"]
    if torque == 0.0 and radial == 0.0 and tilt == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no load is given.",
            hint="Give torque, radial_load, tilting_moment or several of them.",
        )
    share = v["temperature_factor"] * v["contact_factor"] / v["load_factor"]
    still = v["temperature_factor"] * v["contact_factor"]
    out = {}
    if radial == 0.0 and tilt == 0.0:
        need(CALC_ID, v, "the life under torque", "torque_rating")
        ratio = v["torque_rating"] / torque
        if v["static_torque_rating"] is not None:
            out["static_safety"] = still * v["static_torque_rating"] / (v["overload"] * torque)
    else:
        need(CALC_ID, v, "the life under radial load", "dynamic_load_rating")
        load = radial
        if tilt > 0.0:
            need(CALC_ID, v, "the tilting moment", "moment_factor")
            load += v["moment_factor"] * tilt / 1e3
        if torque > 0.0:
            need(CALC_ID, v, "torque and radial load together", "ball_centre_diameter", "loaded_rows", "contact_angle")
            rows = whole(CALC_ID, v["loaded_rows"], "the number of loaded rows", 1)
            load += 4.0 * torque / (rows * v["ball_centre_diameter"] * math.cos(math.radians(v["contact_angle"])))
        out["equivalent_load"] = load
        ratio = v["dynamic_load_rating"] / load
        if v["static_load_rating"] is not None:
            out["static_safety"] = still * v["static_load_rating"] / (v["overload"] * load)
    life = 50.0 * (share * ratio) ** 3
    out.update(life=life, basic_life=50.0 * ratio**3, load_ratio=ratio)
    out.update(hours(CALC_ID, v, life))
    if out.get("static_safety", 1.0) < 1.0:
        ctx.warn(
            "static_rating_exceeded",
            "The largest load is above the static rating; the balls press marks into the grooves.",
        )
    short_stroke(ctx, v)
    return out


def _load(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="no such load", hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Ball spline life and static safety",
        version="1.0.0",
        summary="Life in kilometres and hours and static safety of a ball spline that carries torque, radial load and a tilting moment, with the "
        "equivalent radial load when they act together.",
        keywords=(
            "ball spline",
            "ball spline life",
            "ball spline torque rating",
            "rotary spline",
            "滚珠花键",
            "滚珠花键寿命",
            "花键额定扭矩",
            "滚珠花键选型",
        ),
        inputs=(
            _load("torque", "Torque on the nut.", "N*m", "T"),
            _load("radial_load", "Radial load on the nut.", "kN", "P_r"),
            _load("tilting_moment", "Moment that tilts the nut.", "N*m", "M"),
            optional("torque_rating", "Dynamic torque rating, for torque alone.", "N*m", "C_T"),
            optional("dynamic_load_rating", "Dynamic radial load rating, for all other cases.", "kN", "C"),
            optional("static_torque_rating", "Static torque rating.", "N*m", "C_0T"),
            optional("static_load_rating", "Static radial load rating.", "kN", "C_0"),
            optional("ball_centre_diameter", "Diameter of the circle through the ball centres.", "mm", "d_p"),
            optional("loaded_rows", "Number of ball rows that carry the torque.", None, "i"),
            Param(
                "contact_angle",
                "Contact angle of the balls in the grooves against the tangent, from the maker.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            optional(
                "moment_factor",
                "Radial load that is as severe as one unit of tilting moment, from the maker.",
                "1/m",
                "K",
            ),
            Param(
                "overload",
                "Largest load over the load above, for the static safety.",
                symbol="k_max",
                default=1.0,
                default_reason="steady load",
                hard_min=1.0,
            ),
            TEMPERATURE,
            CONTACT,
            LOAD,
            *STROKES,
        ),
        outputs=(
            Output("life", "Distance that 90 % of the nuts reach.", "km", "L"),
            Output("life_hours", "The same in hours.", "h", "L_h"),
            Output("static_safety", "Static rating over largest load.", "1", "S_0"),
            Output("equivalent_load", "Radial load that is as severe as all loads together.", "kN", "P_E"),
            Output("basic_life", "Life without the factors.", "km", "L_10"),
            Output("load_ratio", "Rating over load.", "1", "C/P"),
            Output("mean_speed", "Mean speed along the shaft.", "m/min", "v_m"),
        ),
        formulas=(
            "P_E = P_r + K·M + 4·T/(i·d_p·cos α)",
            "torque alone: L_10 = 50 km·(C_T/T)³; otherwise L_10 = 50 km·(C/P_E)³",
            "L = L_10·(f_T·f_C/f_W)³",
            "S_0 = f_T·f_C·C_0T/(k_max·T) or f_T·f_C·C_0/(k_max·P_E)",
            "v_m = 2·s·n, L_h = 1000·L/(60·v_m)",
        ),
        assumptions=(
            "The rows given as loaded share the torque evenly.",
            "The ratings hold for 50 km of travel.",
        ),
        limitations=(
            "Check the spline shaft itself for bending, torsion and critical speed too, mechanical/M-2006 and mechanical/M-2107.",
            "With strokes shorter than about twice the nut the formula does not hold.",
            "Other makers use other equivalent loads; take the rule that belongs to the ratings.",
        ),
        sources=(THK_SPLINE,),
        related=("mechanical/M-3501", "mechanical/M-2307", "mechanical/M-2006"),
        formula=_formula,
    )
)
