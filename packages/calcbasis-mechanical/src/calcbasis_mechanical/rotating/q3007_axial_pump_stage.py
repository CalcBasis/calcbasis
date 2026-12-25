"""mechanical/Q-3007 — stage of an axial flow pump: blade loading and angles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AXIAL_PUMPS, EULER, G, scope_error

CALC_ID = "mechanical/Q-3007"


def _formula(v, ctx):
    tip, hub = v["tip_diameter"] / 1000.0, v["hub_diameter"] / 1000.0
    if hub >= tip:
        raise CalcError("invalid_value", f"{CALC_ID}: the hub is not smaller than the tip.", hint="Check hub_diameter.")
    if (v["stator_blades"] is None) != (v["stator_chord"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a stator needs both its number of blades and its chord.",
            hint="Give both or none.",
        )
    turns = v["speed"] / 60.0
    axial = v["flow"] / 3600.0 / (math.pi / 4.0 * (tip**2 - hub**2) * (1.0 - v["blockage"]))
    mean = math.sqrt(0.5 * (tip**2 + hub**2))
    work = G * v["head"] / v["hydraulic_efficiency"]
    u_mean = math.pi * mean * turns
    rise = work / u_mean  # change of the swirl at the mean radius
    before = 0.0 if v["reaction"] is None else u_mean * (1.0 - v["reaction"]) - 0.5 * rise

    def row(diameter):
        """Diffusion factor and velocity ratio of rotor and stator, and the relative flow angles."""
        blade = math.pi * diameter * turns
        c1, c2 = before * mean / diameter, (before + rise) * mean / diameter
        w1, w2 = math.hypot(axial, blade - c1), math.hypot(axial, blade - c2)
        solid = v["rotor_blades"] * v["rotor_chord"] / 1000.0 / (math.pi * diameter)
        out = {
            "rotor": 1.0 - w2 / w1 + (c2 - c1) / (2.0 * solid * w1),
            "ratios": [w2 / w1],
            "angles": (math.atan2(blade - c1, axial), math.atan2(blade - c2, axial)),
            "solid": solid,
        }
        if v["stator_blades"] is not None:
            v2, v3 = math.hypot(axial, c2), math.hypot(axial, c1)
            still = v["stator_blades"] * v["stator_chord"] / 1000.0 / (math.pi * diameter)
            out["stator"] = 1.0 - v3 / v2 + (abs(c2) - abs(c1)) / (2.0 * still * v2)
            out["ratios"].append(v3 / v2)
        return out

    rows = {"hub": row(hub), "mean": row(mean), "tip": row(tip)}
    middle = rows["mean"]
    one, two = middle["angles"]
    slope = (0.23 * (2.0 * v["camber_position"]) ** 2 + 0.1 * math.degrees(two) / 50.0) / math.sqrt(middle["solid"])
    if slope >= 0.9:
        raise scope_error(
            CALC_ID, "the blades are too few for the rule of the deviation angle.", "Give more or longer blades."
        )
    camber = (math.degrees(one - two) - v["incidence"]) / (1.0 - slope)
    top = math.pi * tip * turns
    out = {
        "flow_coefficient": axial / top,
        "head_coefficient": G * v["head"] / top**2,
        "hub_ratio": hub / tip,
        "axial_velocity": axial,
        "tip_speed": top,
        "least_retardation": min(r for part in rows.values() for r in part["ratios"]),
        "equivalent_diffusion": math.cos(two)
        / math.cos(one)
        * (1.12 + 0.61 / middle["solid"] * math.cos(one) ** 2 * (math.tan(one) - math.tan(two))),
        "inlet_angle_mean": math.degrees(one),
        "outlet_angle_mean": math.degrees(two),
        "camber_mean": camber,
        "deviation_mean": slope * camber,
        "stagger_mean": math.degrees(one) - v["incidence"] - 0.5 * camber,
        "reaction_mean": 1.0 - (2.0 * before + rise) / (2.0 * u_mean),
        "blade_speed_mean": u_mean,
        "swirl_angle_before": math.degrees(math.atan2(before, axial)),
        "swirl_angle_behind": math.degrees(math.atan2(before + rise, axial)),
    }
    for place, part in rows.items():
        out[f"rotor_diffusion_{place}"] = part["rotor"]
        if "stator" in part and place != "mean":
            out[f"stator_diffusion_{place}"] = part["stator"]
    worst = max(x for part in rows.values() for x in (part["rotor"], part.get("stator", 0.0)))
    if worst >= 0.75 or out["least_retardation"] <= 0.5:
        ctx.warn(
            "stall", "The source takes a diffusion factor of 0.75 or a velocity ratio of 0.5 as the point of stall."
        )
    elif worst > 0.6:
        ctx.warn(
            "high_loading", "The diffusion factor is above 0.60, the most that the source advises at the design point."
        )
    if rows["hub"]["angles"][1] < 0.0:
        ctx.warn("past_axial", "At the hub the blades turn the flow past the axial direction.")
    if out["flow_coefficient"] < 0.25:
        ctx.warn("low_flow_coefficient", "The source advises a flow coefficient of at least 0.25.")
    if out["hub_ratio"] > 0.9:
        ctx.warn("large_hub", "The source advises a hub of no more than 0.9 of the tip diameter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stage of an axial flow pump: blade loading and angles",
        version="1.0.0",
        summary="Velocity triangles of an axial flow pump stage with a free vortex at hub, mean radius and tip, the diffusion and retardation factors of rotor and stator as a check against stall, and the camber and stagger of the rotor blades.",
        keywords=(
            "axial flow pump",
            "propeller pump",
            "blade loading",
            "diffusion factor",
            "stall margin",
            "free vortex",
            "deviation angle",
            "camber",
            "轴流泵",
            "叶片载荷",
            "扩散因子",
            "速度三角形",
            "自由涡",
            "叶片弯角",
            "失速裕度",
        ),
        inputs=(
            Param("flow", "Flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("head", "Head of the stage.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tip_diameter",
                "Diameter at the blade tips.",
                unit="mm",
                symbol="D_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_diameter", "Diameter of the hub.", unit="mm", symbol="D_h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "hydraulic_efficiency",
                "Head over the head that the blades give.",
                symbol="η_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blockage",
                "Share of the area between hub and casing that boundary layers take.",
                symbol="b",
                required=False,
                default=0.0,
                default_reason="the whole ring is open",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "reaction",
                "Degree of reaction at the mean radius. Without it the flow enters without swirl.",
                symbol="R_m",
                required=False,
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param("rotor_blades", "Number of rotor blades.", symbol="z_r", hard_min=1.0, whole=True, hard_max=60.0),
            Param(
                "rotor_chord",
                "Chord of the rotor blades, the same at all radii.",
                unit="mm",
                symbol="c_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stator_blades",
                "Number of stator blades.",
                symbol="z_s",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "stator_chord",
                "Chord of the stator blades.",
                unit="mm",
                symbol="c_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "incidence",
                "Incidence angle of the rotor blades.",
                unit="deg",
                symbol="i",
                required=False,
                default=0.0,
                default_reason="chosen for low loss in two pumps of the source",
                hard_min=-10.0,
                hard_max=15.0,
            ),
            Param(
                "camber_position",
                "Distance of the largest camber from the leading edge over the chord.",
                symbol="a_c",
                required=False,
                default=0.5,
                default_reason="circular arc",
                hard_min=0.2,
                hard_max=0.8,
            ),
        ),
        outputs=(
            Output("flow_coefficient", "Axial velocity over the tip speed.", "1", "φ"),
            Output("head_coefficient", "g·H over the square of the tip speed.", "1", "ψ"),
            Output("hub_ratio", "Hub over tip diameter.", "1", "ν"),
            Output("axial_velocity", "Axial velocity.", "m/s", "c_a"),
            Output("tip_speed", "Speed of the blade tips.", "m/s", "u_t"),
            Output("rotor_diffusion_hub", "Diffusion factor of the rotor at the hub.", "1", "DF_h"),
            Output("rotor_diffusion_mean", "Diffusion factor of the rotor at the mean radius.", "1", "DF_m"),
            Output("rotor_diffusion_tip", "Diffusion factor of the rotor at the tip.", "1", "DF_t"),
            Output("stator_diffusion_hub", "Diffusion factor of the stator at the hub.", "1", "DF_s"),
            Output("stator_diffusion_tip", "Diffusion factor of the stator at the tip.", "1", "DF_st"),
            Output("least_retardation", "Smallest velocity ratio over a blade row, rotor or stator.", "1", "RF"),
            Output(
                "equivalent_diffusion",
                "Equivalent diffusion factor of the rotor at the mean radius, for blades 10 % thick.",
                "1",
                "DF_e",
            ),
            Output(
                "inlet_angle_mean",
                "Angle of the relative flow before the rotor from the axis, mean radius.",
                "deg",
                "β_1",
            ),
            Output("outlet_angle_mean", "The same behind the rotor.", "deg", "β_2"),
            Output("camber_mean", "Camber of the rotor blade at the mean radius.", "deg", "θ"),
            Output("deviation_mean", "Deviation of the flow behind it.", "deg", "δ"),
            Output("stagger_mean", "Angle of its chord from the axis.", "deg", "γ"),
            Output("reaction_mean", "Degree of reaction at the mean radius.", "1", "R"),
            Output("blade_speed_mean", "Speed of the blades at the mean radius.", "m/s", "u"),
            Output(
                "swirl_angle_before", "Angle of the flow before the rotor from the axis, mean radius.", "deg", "α_1"
            ),
            Output(
                "swirl_angle_behind",
                "Angle of the flow behind the rotor, which the stator has to turn back.",
                "deg",
                "α_2",
            ),
        ),
        formulas=(
            "φ = c_a/u_t, ψ = g·H/u_t²",
            "c_u2 − c_u1 = g·H/(η_h·u), c_u·r = constant",
            "DF = 1 − w_2/w_1 + Δw_u/(2·σ·w_1), σ = z·c/(π·D)",
            "RF = w_2/w_1",
            "DF_e = (cos β_2/cos β_1)·[1.12 + (0.61/σ)·cos² β_1·(tan β_1 − tan β_2)]",
            "δ = [0.23·(2·a_c)² + 0.1·β_2/50]·θ/√σ, θ = β_1 − β_2 − i + δ",
        ),
        assumptions=(
            "Free vortex: the same axial velocity from hub to tip, before and behind the rotor.",
            "The stator turns the flow back to the swirl before the rotor. The mean radius halves the area.",
            "The chord is the same at all radii.",
        ),
        limitations=(
            "The limits come from rocket engine pumps with hubs above 0.8 of the tip; smaller hubs need tests of similar pumps.",
            "Losses, tip clearance and cavitation are not calculated: take the hydraulic efficiency from a similar pump.",
        ),
        sources=(
            AXIAL_PUMPS,
            EULER,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-6202",
            "mechanical/Q-7304",
            "mechanical/Q-2108",
        ),
        formula=_formula,
    )
)
