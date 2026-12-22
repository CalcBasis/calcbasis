"""mechanical/V-1309 — maximum allowable working pressure of one vessel component, ASME VIII-1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v1011_head_geometry import CROWN_RADIUS, HALF_APEX_ANGLE, HEAD_DEPTH, INSIDE_DIAMETER, KNUCKLE_RADIUS
from .v2002_cylinder_thickness import ALLOWABLE, CORROSION, JOINT_EFFICIENCY

CALC_ID = "mechanical/V-1309"

COMPONENTS = ("cylinder", "sphere", "ellipsoidal_head", "torispherical_head", "conical_shell")

UG98 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-98 (maximum allowable working "
    "pressure), with the shell and head formulas of UG-27, UG-32 and Appendix 1-4",
    license_status="method_cited",
    note="UG-98: the MAWP of a part is the pressure its thickness allows by the code formulas, with the "
    "corrosion allowance taken off and at the design temperature; the MAWP of the vessel is the lowest of its "
    "parts after subtracting the static head between the part and the top of the vessel. The formulas are "
    "those of mechanical/V-2002 to V-2201 solved for pressure, where their sources and checks are listed. "
    "Restated from general knowledge of the code; the code text was not read against the current edition.",
)

NOMINAL = Param(
    "nominal_thickness",
    "Nominal thickness of the component as built (for a formed head, the minimum thickness after forming).",
    unit="mm",
    symbol="t_n",
    hard_min=0.0,
    hard_min_exclusive=True,
)
SHAPE_INPUTS = (HEAD_DEPTH, CROWN_RADIUS, KNUCKLE_RADIUS, HALF_APEX_ANGLE)
PRESSURE = Output("allowable_pressure", "Pressure the component allows at its own location.", "MPa", "P_a")
FACTOR = Output(
    "shape_factor",
    "Factor K of the ellipsoidal head or M of the torispherical head; 1 for the other components.",
    "1",
    "K",
    intermediate=True,
)
FORMULAS = (
    "P_a = S·E·t/(R + 0.6·t)   (cylinder, R = D/2)",
    "P_a = 2·S·E·t/(R + 0.2·t)   (sphere and hemispherical head)",
    "P_a = 2·S·E·t/(K·D + 0.2·t), K = [2 + (D/2h)²]/6   (ellipsoidal head)",
    "P_a = 2·S·E·t/(L·M + 0.2·t), M = [3 + √(L/r)]/4   (torispherical head)",
    "P_a = 2·S·E·t·cos α/(D + 1.2·t·cos α)   (conical shell, α ≤ 30°)",
)


def allowable_pressure(v, ctx, calc_id: str, t: float, extra: float) -> tuple[float, float]:
    """Pressure allowed by thickness t; `extra` is the corrosion allowance added to the inside dimensions."""
    kind = v["component"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    d = v["inside_diameter"] + 2.0 * extra
    radius = d / 2.0

    def need(name: str) -> float:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{calc_id}: a {kind.replace('_', ' ')} needs {name}.",
                hint="A torispherical head needs crown_radius and knuckle_radius; a conical shell needs "
                "half_apex_angle.",
            )
        return v[name]

    factor = 1.0
    if kind == "cylinder":
        limit, p = 0.5 * radius, se * t / (radius + 0.6 * t)
    elif kind == "sphere":
        limit, p = 0.356 * radius, 2.0 * se * t / (radius + 0.2 * t)
    elif kind == "ellipsoidal_head":
        depth = d / 4.0 if v["head_depth"] is None else v["head_depth"] + extra
        ratio = d / (2.0 * depth)
        if not 1.0 - 1e-9 <= ratio <= 3.0 + 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{calc_id} does not apply to these inputs: D/2h = {ratio:.3g} is outside 1.0 to 3.0, the range "
                "of the factor K. No result is returned.",
                hint="head_depth is the depth of the dished part only; D/2h = 2 is the standard head.",
            )
        factor = (2.0 + ratio * ratio) / 6.0
        limit, p = 0.356 * radius, 2.0 * se * t / (factor * d + 0.2 * t)
    elif kind == "torispherical_head":
        crown, knuckle = need("crown_radius") + extra, need("knuckle_radius") + extra
        if knuckle > crown:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the knuckle radius cannot be larger than the crown radius.",
                hint="Check that the two radii are not exchanged.",
            )
        if crown < 0.5 * d * (1.0 - 1.0e-9) or knuckle >= 0.5 * d:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a torispherical head with a crown radius of {crown:g} mm and a knuckle radius of "
                f"{knuckle:g} mm cannot close a {d:g} mm diameter: the crown radius must be at least half the "
                "inside diameter and the knuckle radius less than half of it. No result is returned.",
                hint="Check the radii and the diameter, and their units.",
            )
        factor = (3.0 + math.sqrt(crown / knuckle)) / 4.0
        limit, p = 0.356 * crown, 2.0 * se * t / (crown * factor + 0.2 * t)
        if knuckle < 0.06 * crown * (1 - 1e-9):
            ctx.warn("small_knuckle", "The knuckle radius is below 6 % of the crown radius, the least the code allows.")
    else:
        alpha = need("half_apex_angle")
        if alpha > 30.0 + 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{calc_id} does not apply to these inputs: a half apex angle of {alpha:g}° is above 30°, the "
                "limit of the cone formula. No result is returned.",
                hint="Cones steeper than 30° need the special analysis of Appendix 1-5(g).",
            )
        cos_a = math.cos(math.radians(alpha))
        d = v["inside_diameter"] + 2.0 * extra / cos_a  # corrosion is normal to the wall
        limit, p = 0.5 * radius, 2.0 * se * t * cos_a / (d + 1.2 * t * cos_a)
        ctx.warn(
            "junction_not_checked",
            "The junctions of the cone with the cylinders at its ends may need reinforcement (Appendix 1-5); "
            "that check is not part of this rating.",
        )
    if t > limit:
        ctx.warn(
            "thick_wall",
            "The thickness is beyond the range of the thin-shell formula; the result is not a code value. Use "
            "mechanical/V-2004 for a thick cylinder or sphere.",
        )
    return p, factor


def _formula(v, ctx):
    c = v["corrosion_allowance"]
    t = v["nominal_thickness"] - c
    if t <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corrosion allowance uses up the whole nominal thickness.",
            hint="Check the nominal thickness and the corrosion allowance.",
        )
    p, factor = allowable_pressure(v, ctx, CALC_ID, t, c)
    head = v["static_head"] or 0.0
    if head >= p:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the static head of {head:g} MPa is not below the {p:.4g} MPa the component allows.",
            hint="Check the units of the static head.",
        )
    return {"allowable_pressure": p, "maximum_allowable_working_pressure": p - head, "shape_factor": factor}


register(
    Calculation(
        id=CALC_ID,
        name="MAWP of a vessel component (ASME VIII-1)",
        version="1.1.0",
        summary=(
            "Maximum allowable working pressure of one component by ASME VIII-1 UG-98: the pressure a "
            "cylinder, sphere, ellipsoidal or torispherical head or conical shell allows in the corroded "
            "condition at design temperature, less the static head down to the component."
        ),
        keywords=(
            "MAWP",
            "maximum allowable working pressure",
            "UG-98",
            "hot and corroded",
            "ASME VIII-1",
            "component rating",
            "最大允许工作压力",
            "最高允许工作压力",
            "元件 MAWP",
            "腐蚀后",
        ),
        inputs=(
            Param("component", "Component to rate.", kind="choice", choices=COMPONENTS),
            INSIDE_DIAMETER,
            NOMINAL,
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            *SHAPE_INPUTS,
            Param(
                "static_head",
                "Static head of the liquid between the top of the vessel and the component (see "
                "mechanical/V-1002). Optional: left out, none is subtracted.",
                unit="MPa",
                symbol="P_s",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "maximum_allowable_working_pressure",
                "Pressure at the top of the vessel that this component allows: the allowable pressure less "
                "the static head.",
                "MPa",
                "P_MAWP",
            ),
            PRESSURE,
            FACTOR,
        ),
        formulas=(*FORMULAS, "t = t_n − c, inside dimensions enlarged by c; P_MAWP = P_a − P_s"),
        assumptions=(
            "Inside dimensions as built; in the corroded condition the inside radius, head depth and head "
            "radii grow by the corrosion allowance.",
            "For the cylinder only the circumferential stress (long seam) is rated; it governs unless the "
            "girth seam efficiency is below half that of the long seam.",
            "Allowable stress at the design temperature.",
        ),
        limitations=(
            "The MAWP of the vessel is the lowest value over all its components, including flanges, nozzles, "
            "reinforcement and external loads, which need their own calculations.",
            "No external pressure.",
        ),
        sources=(UG98,),
        formula=_formula,
    )
)
