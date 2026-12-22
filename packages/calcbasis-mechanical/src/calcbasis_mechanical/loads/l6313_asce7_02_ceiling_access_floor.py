"""mechanical/L-6313 — seismic force of ceilings and access floors, ASCE 7-02 9.6.2.6 and 9.6.2.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6313"


def _formula(v, ctx):
    warn_edition(ctx)
    if v["component"] == "suspended_ceiling":
        weight = max(v["system_weight"] + v["fastened_weight"], 0.19)
        if v["area"] > 232.0 * (1.0 + 1e-9):
            ctx.warn(
                "separation_joint",
                "Ceiling above 232 m²: divide it by seismic joints or full height partitions (categories D to F).",
            )
        elif v["area"] > 92.9 * (1.0 + 1e-9):
            ctx.warn(
                "horizontal_restraint",
                "Ceiling above 92.9 m²: it needs horizontal restraint to the structure (categories D to F).",
            )
    else:
        weight = v["system_weight"] + v["fastened_weight"] + 0.25 * v["supported_weight"]
    sds, ip = v["s_ds"], v["component_importance"]
    raw = 0.4 * v["amplification"] * sds * weight / (v["response_factor"] / ip) * (1.0 + 2.0 * v["height_ratio"])
    pressure = min(max(raw, 0.3 * sds * ip * weight), 1.6 * sds * ip * weight)
    return {"total_force": pressure * v["area"], "force_per_area": pressure, "component_weight": weight}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force of suspended ceilings and access floors (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic weight and horizontal design force of a suspended ceiling or a raised access floor to ASCE 7-02, per area and in total, with the area limits for ceiling bracing.",
        keywords=(
            "ASCE 7-02",
            "suspended ceiling seismic",
            "access floor seismic",
            "raised floor",
            "ceiling grid bracing",
            "data centre floor",
            "4 psf ceiling",
            "美标地震",
            "吊顶抗震",
            "架空地板",
        ),
        inputs=(
            Param(
                "component",
                "Suspended ceiling or access floor.",
                kind="choice",
                choices=("suspended_ceiling", "access_floor"),
            ),
            Param(
                "system_weight",
                "Weight of the ceiling grid and panels, or of the floor system.",
                unit="kPa",
                symbol="g_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastened_weight",
                "Light fixtures and other parts held by the ceiling, or equipment fastened to the floor.",
                unit="kPa",
                symbol="g_2",
                default=0.0,
                default_reason="No such parts.",
                hard_min=0.0,
            ),
            Param(
                "supported_weight",
                "Equipment that stands on the access floor without being fastened.",
                unit="kPa",
                symbol="g_3",
                default=0.0,
                default_reason="No such equipment.",
                hard_min=0.0,
            ),
            Param(
                "area", "Area of the ceiling or floor.", unit="m^2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "amplification",
                "Component amplification factor, from Table 9.6.2.2.",
                symbol="a_p",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "response_factor",
                "Component response modification factor, from Table 9.6.2.2.",
                symbol="R_p",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "component_importance",
                "Component importance factor: 1.5 for life safety, hazardous content or continued operation of essential facilities, otherwise 1.0.",
                symbol="I_p",
                default=1.0,
                default_reason="Ordinary component.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "height_ratio",
                "Height of the attachment over the roof height.",
                symbol="z/h",
                default=1.0,
                default_reason="Roof level, on the safe side.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("total_force", "Horizontal seismic force of the whole area.", "kN", "F_p"),
            Output("force_per_area", "Horizontal seismic force per area.", "kPa", "f_p"),
            Output("component_weight", "Seismic weight per area.", "kPa", "w_p"),
        ),
        formulas=(
            "ceiling: w_p = g_1 + g_2 ≥ 0.19 kN/m²",
            "access floor: w_p = g_1 + g_2 + 0.25 g_3",
            "f_p = 0.4 a_p S_DS w_p/(R_p/I_p) (1 + 2 z/h), between 0.3 and 1.6 S_DS I_p w_p",
            "F_p = f_p A",
        ),
        assumptions=("The weight is spread evenly over the area.",),
        limitations=(
            "The construction rules for ceilings (closure angles, wires, sprinkler gaps) are not checked.",
            "The overturning of tall equipment on pedestals needs its own check.",
            "The minimum of 4 lb/ft² is printed as 19 N/m² in the 2002 edition; 0.19 kN/m² is the correct conversion and is used here.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.6.2.6.1, 9.6.2.6.2.2, 9.6.2.7.1, 9.6.1.3",
                "Seismic weight of ceilings and access floors and the area limits.",
            ),
        ),
        related=("mechanical/L-6301",),
        formula=_formula,
    )
)
