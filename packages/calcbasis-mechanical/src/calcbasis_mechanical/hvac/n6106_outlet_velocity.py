"""mechanical/N-6106 — size of an inlet or an outlet and the velocity in it."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_OUTLETS

CALC_ID = "mechanical/N-6106"


_RANGES = {
    "natural_louver": (0.5, 1.0),
    "natural_exhaust": (0.5, 1.0),
    "natural_floor_outlet": (0.2, 0.5),
    "natural_ceiling_outlet": (0.5, 1.0),
    "natural_supply_shaft": (1.0, 1.2),
    "natural_horizontal_duct": (0.5, 1.0),
    "natural_exhaust_shaft": (0.5, 1.0),
    "natural_exhaust_duct": (1.0, 1.5),
    "fresh_air_inlet_building": (3.5, 4.5),
    "fresh_air_inlet_plant": (4.5, 5.0),
    "fan_inlet_building": (5.0, 10.5),
    "fan_inlet_plant": (8.0, 14.0),
}


def _formula(v, ctx):
    low, high = _RANGES[v["place"]]
    flow = v["flow"] / 3600.0
    ratio = v["free_area_ratio"]
    gross = v["gross_area"]
    if gross is None:
        velocity = v["design_velocity"] if v["design_velocity"] is not None else high
        gross = flow / (ratio * velocity)
    free = ratio * gross
    through = flow / free
    if through > high:
        ctx.warn("fast", "The velocity through the free area is above the range the code recommends for that place.")
    elif through < low:
        ctx.warn("slow", "The velocity through the free area is below the range the code recommends for that place.")
    return {
        "free_area": free,
        "free_velocity": through,
        "face_velocity": flow / gross,
        "gross_area": gross,
        "lower_limit": low,
        "upper_limit": high,
        "least_gross_area": flow / (ratio * high),
        "within_range": 1.0 if low <= through <= high else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name=("Size of a ventilation inlet or outlet: free area, face velocity and the velocities GB 50736 recommends"),
        version="1.0.0",
        summary=(
            "Size of an inlet or an outlet of a ventilation system: the free area that is left after the blades "
            "and the mesh, the velocity through it and the velocity over the whole face, checked against the "
            "velocities that tables 6.6.4-1, 6.6.4-2 and 6.6.5 of GB 50736 recommend for that place, with the "
            "gross area that the top of the range asks for."
        ),
        keywords=(
            "free area of a grille",
            "face velocity of an outlet",
            "effective area factor",
            "recommended velocity of an inlet",
            "louver velocity",
            "风口有效面积",
            "风口风速",
            "有效面积系数",
            "进排风口风速",
            "百叶风速",
        ),
        inputs=(
            Param(
                "flow",
                "Air that goes through the inlet or the outlet.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gross_area",
                "Area of the opening, measured over the frame.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "free_area_ratio",
                "Free area over the gross area: what is left between the blades and through the mesh. About 0.7 to 0.8 for a grille of straight blades, 0.4 to 0.6 for a weather louver with a mesh.",
                unit="1",
                symbol="k",
                hard_min=0.1,
                hard_max=1.0,
                default=0.7,
                default_reason="a grille of straight blades",
            ),
            Param(
                "place",
                "Where the opening is, which decides the velocity that is recommended. Tables 6.6.4-1 and 6.6.4-2 are for a natural system, table 6.6.5 for a mechanical one.",
                kind="choice",
                choices=[
                    "natural_louver",
                    "natural_exhaust",
                    "natural_floor_outlet",
                    "natural_ceiling_outlet",
                    "natural_supply_shaft",
                    "natural_horizontal_duct",
                    "natural_exhaust_shaft",
                    "natural_exhaust_duct",
                    "fresh_air_inlet_building",
                    "fresh_air_inlet_plant",
                    "fan_inlet_building",
                    "fan_inlet_plant",
                ],
                default="fresh_air_inlet_building",
                default_reason="the fresh air intake of a dwelling or a public building",
            ),
            Param(
                "design_velocity",
                "Velocity to size the opening for, where no area is given. Leave it out to use the top of the recommended range.",
                unit="m/s",
                symbol="v_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.0,
                required=False,
            ),
        ),
        outputs=(
            Output("free_area", "Free area of the opening.", "m**2", "A_f"),
            Output("free_velocity", "Velocity through the free area.", "m/s", "v_f"),
            Output("face_velocity", "Velocity over the whole face of the opening.", "m/s", "v_a"),
            Output("gross_area", "Gross area of the opening.", "m**2", "A"),
            Output("lower_limit", "Bottom of the velocity the code recommends there.", "m/s", "v_min"),
            Output("upper_limit", "Top of the velocity the code recommends there.", "m/s", "v_max"),
            Output("least_gross_area", "Gross area that the top of the range asks for.", "m**2", "A_min"),
            Output(
                "within_range",
                "1 when the velocity through the free area is inside the recommended range, 0 when it is not.",
                "1",
                "c",
            ),
        ),
        formulas=(
            "A_f = k·A",
            "v_f = L/(3600 s/h · A_f), v_a = L/(3600 s/h · A)",
            "A_min = L/(3600 s/h · k · v_max)",
        ),
        assumptions=(
            "The velocity of the tables is the one through the free area of the opening, not over its frame.",
            "The air is spread evenly over the opening.",
        ),
        limitations=(
            (
                "The tables recommend; they are not a rule. A velocity above the range is allowed where the noise and "
                "the pressure it costs are accepted."
            ),
            (
                "The noise an outlet makes is not worked out here. The code sets the limits of the noise in a room in "
                "section 10.1, but gives no expression for the noise of a grille."
            ),
            ("The throw and the drop of a supply outlet belong to mechanical/N-6101 and the calculations around it."),
            (
                "The free area ratio comes from the maker of the grille. The 0.7 that is used by default is only a "
                "usual value."
            ),
        ),
        sources=(GB_50736_OUTLETS,),
        related=(
            "mechanical/N-6201",
            "mechanical/N-3206",
            "mechanical/N-6101",
            "mechanical/Q-6109",
        ),
        formula=_formula,
    )
)
