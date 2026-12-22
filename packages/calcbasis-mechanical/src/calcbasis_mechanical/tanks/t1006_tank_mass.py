"""mechanical/T-1006 — steel mass of a storage tank and its load on the ground."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DIAMETER, GRAVITY, WATER, courses, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-1006"

TAKEOFF = Source(
    title="Mass of a tank from the area and thickness of its plates",
    license_status="own_derivation",
    note="Density times plate volume: a thin cylinder at its centreline diameter, a round bottom plate and a cone roof with the "
    "area A/cos θ. The liquid stands on the plan area at the same diameter.",
)


def _formula(v, ctx):
    d, rho = v["diameter"], v["density"]
    area = plan_area(d)
    shell = moment = z = 0.0
    for row in v["courses"]:
        part = rho * math.pi * d * row["height"] * row["thickness"] / 1000.0
        shell += part
        moment += part * (z + row["height"] / 2.0)
        z += row["height"]
    bottom = rho * plan_area(d + 2.0 * v["bottom_projection"] / 1000.0) * v["bottom_thickness"] / 1000.0
    roof_area = area / math.cos(math.radians(v["roof_slope"]))
    roof = rho * roof_area * v["roof_thickness"] / 1000.0
    structure = v["roof_structure"] * area
    extra = v["attachments"] / 100.0 * (shell + bottom + roof + structure)
    total = shell + bottom + roof + structure + extra
    result = {
        "total_mass": total / 1000.0,
        "shell_mass": shell / 1000.0,
        "bottom_mass": bottom / 1000.0,
        "roof_mass": roof / 1000.0,
        "structure_mass": structure / 1000.0,
        "attachment_mass": extra / 1000.0,
        "shell_height": z,
        "shell_centroid": moment / shell,
        "empty_pressure": total * GRAVITY / area / 1000.0,
    }
    if v["liquid_level"] is not None:
        level = v["liquid_level"]
        if level > z * (1.0 + 1e-9):
            ctx.warn("above_shell", f"The liquid level of {level:g} m is above the top of the shell at {z:g} m.")
        liquid, water = (g * WATER * area * level for g in (v["specific_gravity"], 1.0))
        result["liquid_mass"] = liquid / 1000.0
        result["operating_mass"] = (total + liquid) / 1000.0
        result["test_mass"] = (total + water) / 1000.0
        result["ground_pressure"] = (total + max(liquid, water)) * GRAVITY / area / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storage tank mass and ground pressure",
        version="1.0.0",
        summary=(
            "Steel mass of shell, bottom, roof and attachments of a storage tank from its plate thicknesses, with the filled and "
            "test mass and the mean pressure on the ground."
        ),
        keywords=(
            "tank weight",
            "steel take-off",
            "tank mass estimate",
            "hydrotest weight of tank",
            "tank ground pressure",
            "储罐重量",
            "储罐钢材用量",
            "罐体质量",
            "储罐自重",
            "充水重量",
        ),
        inputs=(
            DIAMETER,
            courses(),
            positive("bottom_thickness", "Nominal thickness of the bottom plates.", "mm", "t_b"),
            Param(
                "bottom_projection",
                "Width of the bottom plate outside the shell.",
                unit="mm",
                symbol="a",
                default=50.0,
                default_reason="the smallest projection of API 650, 5.4.2",
                hard_min=0.0,
            ),
            optional_zero("roof_thickness", "Nominal thickness of the roof plates.", "mm", "t_r", "open-top tank"),
            optional_zero(
                "roof_slope", "Slope of the cone roof to the horizontal.", "deg", "θ", "flat roof", hard_max=60.0
            ),
            optional_zero(
                "roof_structure",
                "Mass of rafters, girders and columns for each square metre of plan area.",
                "kg/m**2",
                "g_s",
                "no roof structure given",
            ),
            optional_zero(
                "attachments",
                "Nozzles, stairs, rings, laps and welds as a part of the rest.",
                "percent",
                "f_a",
                "only plates and roof structure",
                hard_max=100.0,
            ),
            Param(
                "density",
                "Density of the steel.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="usual value for carbon steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("liquid_level", "Liquid level, for the filled tank.", "m", "H", required=False),
            Param(
                "specific_gravity",
                "Specific gravity of the liquid.",
                symbol="G",
                default=1.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_mass", "Mass of the empty tank.", "t", "m"),
            Output("shell_mass", "Mass of the shell.", "t", "m_s"),
            Output("bottom_mass", "Mass of the bottom.", "t", "m_b"),
            Output("roof_mass", "Mass of the roof plates.", "t", "m_r"),
            Output("structure_mass", "Mass of the roof structure.", "t", "m_c"),
            Output("attachment_mass", "Mass of attachments.", "t", "m_a"),
            Output("shell_height", "Height of the shell.", "m", "H_s"),
            Output("shell_centroid", "Centre of gravity of the shell above the bottom.", "m", "z_s"),
            Output("empty_pressure", "Mean ground pressure of the empty tank.", "kPa", "q_0"),
            Output("liquid_mass", "Mass of the liquid.", "t", "m_L"),
            Output("operating_mass", "Mass of the tank with its liquid.", "t", "m_1"),
            Output("test_mass", "Mass of the tank with water to the same level.", "t", "m_2"),
            Output("ground_pressure", "Mean ground pressure, for the heavier of liquid and water.", "kPa", "q_1"),
        ),
        formulas=(
            "m_s = π·D·ρ·Σ W_i·t_i, z_s = Σ(W_i·t_i·z_i)/Σ(W_i·t_i)",
            "m_b = ρ·t_b·π·(D + 2·a)²/4",
            "m_r = ρ·t_r·A/cos θ, m_c = g_s·A, A = π·D²/4",
            "m = (1 + f_a)·(m_s + m_b + m_r + m_c)",
            "m_L = G·ρ_w·A·H, m_1 = m + m_L, m_2 = m + ρ_w·A·H, ρ_w = 1000 kg/m³",
            "q_0 = m·g/A, q_1 = max(m_1, m_2)·g/A",
        ),
        assumptions=("Plates of even thickness, and each course with the same centreline diameter.",),
        limitations=(
            "An estimate for purchase, foundation and stability checks, not a bill of materials.",
            "The pressure under the shell itself is higher than the mean value, because shell and roof stand on its edge.",
        ),
        sources=(TAKEOFF,),
        related=("mechanical/T-2001", "mechanical/T-5101", "mechanical/T-1004"),
        formula=_formula,
    )
)
