"""mechanical/L-7117 — seismic pressure of stored solids on silo walls, EN 1998-4:2006 3.3."""

from __future__ import annotations

from math import cos, radians

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-7117"


def _formula(v, ctx):
    if v["distance_from_bottom"] > v["silo_height"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the point lies above the stored solid.", hint="distance_from_bottom is at most silo_height.")  # fmt: skip
    width = min(v["silo_height"], v["inside_dimension"] / 2.0)
    length = min(width, 3.0 * v["distance_from_bottom"])
    reference = v["acceleration_ratio"] * v["bulk_weight"] * length
    if v["wall"] == "hopper":
        if v["hopper_angle"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a hopper needs hopper_angle.", hint="Angle of the hopper wall from the vertical.")  # fmt: skip
        reference /= cos(radians(v["hopper_angle"]))
    elif v["hopper_angle"] is not None:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: hopper_angle is only for a point in the hopper.", hint="Set wall to hopper, or leave the angle out.")  # fmt: skip
    if v["plan"] == "circular":
        extra = reference * cos(radians(v["angle"]))
    else:
        if v["angle"] not in (0.0, 90.0, 180.0):
            raise CalcError("invalid_value", f"{CALC_ID}: a rectangular silo has walls at 0°, 90° and 180°.", hint="0 leeward wall, 180 windward wall, 90 parallel walls.")  # fmt: skip
        extra = {0.0: reference, 90.0: 0.0, 180.0: -reference}[v["angle"]]
    out = {"seismic_pressure": extra, "reference_pressure": reference, "active_length": length}
    if v["static_pressure"] is not None:
        total = v["static_pressure"] + extra
        out["total_pressure"] = max(total, 0.0)
        if total < 0.0:
            ctx.warn("suction", "Static and seismic pressure add up to suction. Spread the seismic pressure anew so that no point is below zero while the total force stays the same (3.3(12)).")  # fmt: skip
    if v["contents_weight"] is not None:
        out["seismic_contents_weight"] = 0.8 * v["contents_weight"]
        out["horizontal_force"] = v["acceleration_ratio"] * out["seismic_contents_weight"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic pressure on silo walls (EN 1998-4)",
        version="1.0.0",
        summary="Additional pressure of a stored solid on the wall of a circular or rectangular silo or its hopper in an earthquake, and the share of the contents that takes part, to EN 1998-4.",
        keywords=(
            "EN 1998-4",
            "Eurocode 8 silo",
            "silo seismic pressure",
            "earthquake bulk solid pressure on wall",
            "silo effective mass 80 %",
            "hopper seismic pressure",
            "筒仓抗震",
            "筒仓地震附加压力",
            "欧标筒仓地震",
            "料仓 地震",
        ),
        inputs=(
            Param(
                "plan",
                "Plan of the silo: circular or rectangular.",
                kind="choice",
                choices=("circular", "rectangular"),
                default="circular",
                default_reason="Most silos.",
            ),
            Param(
                "acceleration_ratio",
                "Response acceleration of the silo at the level of the point divided by g; the value at the centre of gravity may be used.",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "bulk_weight",
                "Bulk unit weight of the solid in the seismic design situation.",
                unit="kN/m^3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "silo_height",
                "Height from the flat bottom, or the hopper outlet, to the equivalent surface of the solid.",
                unit="m",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_dimension",
                "Inside diameter, or inside width parallel to the earthquake for a rectangular silo.",
                unit="m",
                symbol="d_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance_from_bottom",
                "Vertical distance of the point from the flat bottom or the apex of the hopper.",
                unit="m",
                symbol="x",
                hard_min=0.0,
            ),
            Param(
                "angle",
                "Angle in plan between the point and the direction of the earthquake: 0 where the solid presses, 180 opposite, 90 on walls parallel to it.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="The most loaded side.",
                hard_min=0.0,
                hard_max=360.0,
            ),
            Param(
                "wall",
                "Vertical wall, or a point within the height of the hopper.",
                kind="choice",
                choices=("vertical", "hopper"),
                default="vertical",
                default_reason="The cylinder or bin.",
            ),
            Param(
                "hopper_angle",
                "Steepest angle of the hopper wall from the vertical.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_max=85.0,
            ),
            Param(
                "static_pressure",
                "Static pressure of the solid on the wall at this point.",
                unit="kPa",
                symbol="p_h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "contents_weight",
                "Weight of the whole contents, for the force on the supports.",
                unit="kN",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "seismic_pressure",
                "Additional pressure on the wall at the point; positive presses outwards.",
                "kPa",
                "Δ_ph,s",
            ),
            Output("reference_pressure", "Reference pressure at this level.", "kPa", "Δ_ph,so"),
            Output("active_length", "Length of solid that acts on the wall.", "m", "l_s", True),
            Output("total_pressure", "Static and seismic pressure together, not below zero.", "kPa", "p_t"),
            Output("seismic_contents_weight", "Weight of the contents that moves with the silo.", "kN", "W_s"),
            Output("horizontal_force", "Horizontal force of the contents.", "kN", "F_s"),
        ),
        formulas=(
            "Δ_ph,so = α γ min(r_s; 3 x), r_s = min(h_b; d_c/2)",
            "hopper: Δ_ph,so = α γ min(r_s; 3 x)/cos β",
            "circular: Δ_ph,s = Δ_ph,so cos θ",
            "rectangular: Δ_ph,s = Δ_ph,so at 0°, −Δ_ph,so at 180°, 0 on parallel walls",
            "W_s = 0.80 W, F_s = α W_s",
        ),
        assumptions=(
            "Contents and shell move together.",
            "For the horizontal force, the acceleration at the centre of gravity applies to all contents.",
        ),
        limitations=(
            "The acceleration comes from an analysis of the silo; take it with the behaviour factor of 3.4.",
            "Tanks with liquids, pipelines, the vertical earthquake and the strength of the shell are not included.",
        ),
        sources=(
            Source(
                title="EN 1998-4:2006 Eurocode 8: Design of structures for earthquake resistance, Part 4: Silos, tanks and pipelines",
                publisher="CEN",
                license_status="method_cited",
                section="3.3(4) to (12), expressions (3.1) to (3.7)",
                note="Effective mass of 80 % and the additional normal pressure.",
            ),
        ),
        related=("mechanical/L-7006", "mechanical/V-6403", "mechanical/L-7003"),
        formula=_formula,
    )
)
