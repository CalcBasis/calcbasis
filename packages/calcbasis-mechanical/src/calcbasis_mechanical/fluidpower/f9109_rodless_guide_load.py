"""mechanical/F-9109 — guide load of a rodless cylinder."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

SMC_MY1 = Source(
    title="Mechanically jointed rodless cylinder, series MY1: model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Sum of guide load factors; calculation of guide load factor",
    url="https://ca01.smcworld.com/catalog/en/actuator/MY1_W-E/7-4-3-p1055-1081-MY1_en/data/7-4-3-p1055-1081-MY1_en.pdf",
    note="Read for the method: load factors of mass, static and dynamic moments added up to at most 1, impact speed 1.4 "
    "times the mean speed, impact force 0.014 times the mean speed in mm/s times the weight, one third of it for the mean "
    "dynamic moment, and the example of an MY1MW40-500 with a sum of 0.67.",
)
SMC_MY2 = Source(
    title="Mechanically jointed rodless cylinder, series MY2: model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Calculation of guide load factor, wall mounting",
    url="https://ca01.smcworld.com/catalog/en/actuator/MY2-E/7-4-3-p1083-1118-MY2_en/data/7-4-3-p1083-1118-MY2_en.pdf",
    note="Read for the example of an MY2H40G-500 on a wall: impact force 309.7 N at 300 mm/s with 7.525 kg.",
)
GRAVITY = 9.80665
MEAN_LOAD = 1.0 / 3.0

CALC_ID = "mechanical/F-9109"


def _formula(v, ctx):
    mass, weight = v["mass"], v["mass"] * GRAVITY
    along, across, height = v["offset_along"], v["offset_across"], v["offset_height"]
    impact_speed = v["speed_factor"] * v["mean_speed"]
    impact = v["impact_coefficient"] * impact_speed * weight
    if v["mounting"] == "horizontal":
        static = {"pitch": weight * along, "roll": weight * across, "yaw": 0.0}
    else:
        static = {"pitch": 0.0, "roll": weight * height, "yaw": weight * along}
    dynamic = {"pitch": MEAN_LOAD * impact * height, "yaw": MEAN_LOAD * impact * across}
    out = {
        "impact_speed": impact_speed,
        "impact_force": impact,
        **{f"static_{k}_moment": m / 1000.0 for k, m in static.items()},
        **{f"dynamic_{k}_moment": m / 1000.0 for k, m in dynamic.items()},
    }
    total = mass / v["allowed_mass"]
    for name, moment in [(f"static_{k}", m) for k, m in static.items()] + [
        (f"dynamic_{k}", m) for k, m in dynamic.items()
    ]:
        limit = v[f"allowed_{name}_moment"]
        if moment > 0.0 and limit is None:
            ctx.warn(
                f"no_limit_{name}",
                f"The {name.replace('_', ' ')} moment of {moment / 1000.0:.3g} N·m is not part of the "
                f"sum, because allowed_{name}_moment was not given.",
            )
        elif limit is not None:
            total += moment / 1000.0 / limit
    out["load_factor_sum"] = total
    out["largest_mass"] = mass / total
    if total > 1.0 + 1e-9:
        ctx.warn(
            "guide_overloaded",
            "The load factors add up to more than 1: take a larger cylinder, a stronger guide or a "
            "lower speed, or bring the load closer to the slide.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rodless cylinder: guide load factor from mass, offsets and speed",
        version="1.0.0",
        summary=(
            "Load on the guide of a rodless pneumatic cylinder: static moments of a load that sits off the slide, "
            "the dynamic moments when it hits the end of the stroke, and the sum of the load factors against the "
            "limits of the catalogue."
        ),
        keywords=(
            "rodless cylinder guide load",
            "guide load factor sum",
            "MY1 model selection moment",
            "rodless cylinder allowable moment",
            "slide table moment pneumatic",
            "无杆气缸 选型",
            "无杆气缸 许用力矩",
            "导向气缸 力矩",
            "负载率 之和 导轨",
            "滑台 偏心负载 气缸",
        ),
        inputs=(
            positive("mass", "Mass on the slide.", "kg", "m"),
            Param(
                "offset_along",
                "Distance of the centre of gravity from the middle of the slide, along the stroke.",
                unit="mm",
                symbol="X",
                required=False,
                default=0.0,
                default_reason="centred along the stroke",
                hard_min=0.0,
            ),
            Param(
                "offset_across",
                "The same across the stroke, in the plane of the slide.",
                unit="mm",
                symbol="Y",
                required=False,
                default=0.0,
                default_reason="centred across the stroke",
                hard_min=0.0,
            ),
            Param(
                "offset_height",
                "Height of the centre of gravity above the guide.",
                unit="mm",
                symbol="Z",
                required=False,
                default=0.0,
                default_reason="in the plane of the guide",
                hard_min=0.0,
            ),
            positive(
                "mean_speed",
                "Mean speed: stroke over stroke time.",
                "mm/s",
                "v_a",
                soft_max=3000.0,
                range_reason="rodless cylinders run at up to about 1000 to 3000 mm/s; check the unit",
            ),
            Param(
                "mounting",
                "horizontal: slide on top. wall: slide on the side, stroke horizontal.",
                kind="choice",
                choices=("horizontal", "wall"),
                required=False,
                default="horizontal",
                default_reason="usual position",
            ),
            positive("allowed_mass", "Largest mass in the catalogue at the mean speed.", "kg", "m_max"),
            positive(
                "allowed_static_pitch_moment", "Limit of the static pitching moment (M1).", "N*m", "M_1", required=False
            ),
            positive(
                "allowed_static_roll_moment", "Limit of the static rolling moment (M2).", "N*m", "M_2", required=False
            ),
            positive(
                "allowed_static_yaw_moment", "Limit of the static yawing moment (M3).", "N*m", "M_3", required=False
            ),
            positive(
                "allowed_dynamic_pitch_moment",
                "Limit of the pitching moment at the impact speed (M1E).",
                "N*m",
                "M_1E",
                required=False,
            ),
            positive(
                "allowed_dynamic_yaw_moment",
                "Limit of the yawing moment at the impact speed (M3E).",
                "N*m",
                "M_3E",
                required=False,
            ),
            positive(
                "speed_factor",
                "Impact speed over the mean speed.",
                "1",
                "k_v",
                required=False,
                default=1.4,
                default_reason="SMC, series MY1",
            ),
            positive(
                "impact_coefficient",
                "Impact force over weight, per speed.",
                "s/mm",
                "k_F",
                required=False,
                default=0.01,
                default_reason="SMC, series MY1: 0.014 per mm/s of mean speed",
            ),
        ),
        outputs=(
            Output("load_factor_sum", "Sum of the load factors; at most 1 is allowed.", "1", "Σα"),
            Output("largest_mass", "Largest mass with these offsets and this speed.", "kg", "m_a"),
            Output("impact_speed", "Speed at the end of the stroke.", "mm/s", "v_e"),
            Output("impact_force", "Force that stands for the impact.", "N", "F_E"),
            Output("static_pitch_moment", "Static pitching moment.", "N*m", "M_s1"),
            Output("static_roll_moment", "Static rolling moment.", "N*m", "M_s2"),
            Output("static_yaw_moment", "Static yawing moment.", "N*m", "M_s3"),
            Output("dynamic_pitch_moment", "Mean pitching moment at the impact.", "N*m", "M_e1"),
            Output("dynamic_yaw_moment", "Mean yawing moment at the impact.", "N*m", "M_e3"),
        ),
        formulas=(
            "v_e = k_v·v_a",
            "F_E = k_F·v_e·m·g",
            "horizontal: M_s1 = m·g·X, M_s2 = m·g·Y",
            "wall: M_s2 = m·g·Z, M_s3 = m·g·X",
            "M_e1 = F_E·Z/3, M_e3 = F_E·Y/3",
            "Σα = m/m_max + M_s1/M_1 + M_s2/M_2 + M_s3/M_3 + M_e1/M_1E + M_e3/M_3E",
            "m_a = m/Σα",
        ),
        assumptions=(("The load is fixed rigidly to the slide and nothing else guides it."),),
        limitations=(
            (
                "Take the limits from the catalogue at the right speed: mean speed for the mass and the static "
                "moments, impact speed for the dynamic ones."
            ),
            (
                "The energy at the end of the stroke must be checked too: the air cushion or a shock absorber has "
                "to take it, see mechanical/F-9104."
            ),
            ("The factors are those of one maker; others use their own."),
        ),
        sources=(
            SMC_MY1,
            SMC_MY2,
        ),
        related=(
            "mechanical/F-9104",
            "mechanical/F-9102",
        ),
        formula=_formula,
    )
)
