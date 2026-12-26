"""mechanical/J-7012 — shear plate connector in glulam (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, GROUP_FACTOR, gb50708, scope_error, wrong

CALC_ID = "mechanical/J-7012"


# Table 6.3.2-2: least thickness, then P and Q in kN for the groups J1, J2, J3
_VALUES = {
    ("67", "1"): ((38.0, (18.5, 15.4, 13.9), (12.9, 10.7, 9.2)),),
    ("67", "2"): (
        (38.0, (14.4, 12.0, 10.4), (10.0, 8.4, 7.2)),
        (51.0, (18.9, 15.7, 13.6), (13.2, 10.9, 9.5)),
        (64.0, (19.8, 16.5, 14.3), (13.8, 11.4, 10.0)),
    ),
    ("102", "1"): (
        (38.0, (26.0, 21.7, 18.7), (18.1, 15.0, 12.9)),
        (44.0, (30.2, 25.2, 21.7), (21.0, 17.5, 15.2)),
    ),
    ("102", "2"): (
        (44.0, (20.1, 16.7, 14.5), (14.0, 11.6, 9.8)),
        (51.0, (22.4, 18.7, 16.1), (15.6, 13.0, 11.3)),
        (64.0, (25.5, 21.3, 18.4), (17.6, 14.8, 12.8)),
        (76.0, (28.6, 23.9, 20.6), (19.9, 16.6, 14.3)),
        (88.0, (29.9, 24.9, 21.5), (20.8, 17.4, 14.9)),
    ),
}
_STEEL = (1.11, 1.05, 1.00)  # Table 6.3.4


def _turn(along: float, across: float, angle: float) -> float:
    """Value at an angle between two directions in degrees."""
    turn = math.radians(angle)
    return along * across / (along * math.sin(turn) ** 2 + across * math.cos(turn) ** 2)


def _formula(v, ctx):
    density = v["relative_density"]
    group = 0 if density >= 0.49 else 1 if density >= 0.42 else 2  # Table 6.3.2-1
    rows = _VALUES[v["plate"], v["faces"]]
    fitting = [row for row in rows if v["thickness"] >= row[0] * (1.0 - 1e-9)]
    if not fitting:
        raise scope_error(CALC_ID, f"the member must be at least {rows[0][0]:.0f} mm thick.", "Use a thicker member.")
    _, along, across = fitting[-1]
    gain = _STEEL[group] if v["side_material"] == "steel" and v["plate"] == "102" else 1.0
    parallel, square = gain * along[group], across[group]
    end = 0.6 * square
    if v["cut_angle"] is None:
        if v["end_load_angle"] > 0.0:
            raise wrong(CALC_ID, "end_load_angle needs cut_angle.", "It belongs to plates in the end of a member.")
        value = _turn(parallel, square, v["angle"])
    else:
        if v["angle"] > 0.0:
            raise wrong(CALC_ID, "angle belongs to plates in the side of a member.", "Give end_load_angle.")
        value = _turn(_turn(parallel, end, v["cut_angle"]), _turn(square, end, v["cut_angle"]), v["end_load_angle"])
    total = value * v["group_factor"] * v["service_factor"] * v["plates"]
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear plates are not strong enough.")
    return {
        "plate_capacity": value,
        "capacity": total,
        "utilization": v["force"] / total,
        "parallel": parallel,
        "perpendicular": square,
        "density_group": group + 1,
        "steel_factor": gain,
        "end_value": end,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear plate connector in glulam (GB/T 50708)",
        version="1.0.0",
        summary="Capacity of shear plates of 67 or 102 mm for a load at any angle to the grain, also in the square or slanted end of a member.",
        keywords=(
            "shear plate",
            "connector",
            "angle to grain",
            "end grain",
            "剪板",
            "剪板连接",
            "受剪承载力",
            "斜切面",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param("plate", "Diameter of the shear plate in mm.", kind="choice", choices=("67", "102")),
            Param(
                "relative_density",
                "Relative density of the oven-dry timber, from Annex G.",
                symbol="G",
                hard_min=0.3,
                hard_max=0.8,
            ),
            Param(
                "faces", "Faces of the member that carry a plate on the same bolt.", kind="choice", choices=("1", "2")
            ),
            Param(
                "thickness",
                "Net thickness of the member.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the load and the grain in the side of the member.",
                unit="deg",
                symbol="θ",
                required=False,
                default=0.0,
                default_reason="load along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "cut_angle",
                "Angle between the cut end and the axis, 90 for a square end. Only for plates in the end of a member.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "end_load_angle",
                "Angle in the cut face between the load and its axis of symmetry.",
                unit="deg",
                symbol="φ",
                required=False,
                default=0.0,
                default_reason="load along the axis of the cut",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "side_material",
                "wood or steel side members.",
                kind="choice",
                choices=("wood", "steel"),
                required=False,
                default="wood",
                default_reason="timber on timber",
            ),
            Param(
                "plates",
                "Number of shear plates.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one plate",
                hard_min=1.0,
                whole=True,
            ),
            GROUP_FACTOR,
            Param(
                "service_factor",
                "Factors for moisture, heat, load and life, from mechanical/J-7011.",
                symbol="k_u",
                required=False,
                default=1.0,
                default_reason="ordinary use",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "force",
                "Design force on all plates. Brings the utilization.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("plate_capacity", "Design capacity of one plate for this load.", "kN", "N_θ"),
            Output("capacity", "Design capacity of all plates.", "kN", "F_u"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("parallel", "Value along the grain with the factor for steel sides.", "kN", "P"),
            Output("perpendicular", "Value across the grain.", "kN", "Q"),
            Output("density_group", "Group of the timber, 1 to 3.", "1", "J"),
            Output("steel_factor", "Factor for steel side members.", "1", "k_s"),
            Output("end_value", "Value in a square end.", "kN", "Q_90"),
        ),
        formulas=(
            "N_θ = P·Q/(P·sin²θ + Q·cos²θ)",
            "Q_90 = 0.6·Q",
            "P_α = P·Q_90/(P·sin²α + Q_90·cos²α), Q_α = Q·Q_90/(Q·sin²α + Q_90·cos²α)",
            "N_α = P_α·Q_α/(P_α·sin²φ + Q_α·cos²φ) (in the end)",
            "P includes k_s = 1.11, 1.05, 1.00 for groups J1, J2, J3 (102 mm on steel); F_u = n·k_g·k_u·N",
        ),
        assumptions=(
            "Bolts of 19 mm with plates of 67 mm, of 19 or 22 mm with plates of 102 mm. The distances to edges, ends and other plates are the full ones of 6.3.7.",
            "Between two thicknesses of the table the lower row counts, on the safe side. Timber denser than 0.60 counts as group J1.",
        ),
        limitations=(
            GLU_SCOPE,
            "The steel side plates, the bolt and the net section of the member need checks of their own.",
            "For closer plates or shorter ends the values go down; mechanical/J-7505 has such factors by the American rule.",
        ),
        sources=(gb50708("6.3.1 to 6.3.6, Tables 6.3.2-1, 6.3.2-2 and 6.3.4", "Equations 6.3.5 to 6.3.6-4."),),
        related=(
            "mechanical/J-7505",
            "mechanical/J-7011",
            "mechanical/J-7302",
            "mechanical/J-7014",
        ),
        formula=_formula,
    )
)
