"""mechanical/M-2406 — friction coefficients of interference fits by materials and way of joining (DIN 7190)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-2406"
HANDBOOK = Source(
    title="GWJ Technology, eAssistant handbook, chapter 15: Interference Fits According to DIN 7190 (tables of DIN 7190:2001-02)",
    publisher="GWJ Technology GmbH",
    license_status="method_cited",
    section="15.8 Coefficients of friction; 15.10 Subsidence",
    url="https://www.eassistant.eu/fileadmin/dokumente/eassistant/etc/HTMLHandbuch/en/eAssistantHandbch15.html",
    note="Read on 2026-12-23. The handbook gives the tables of DIN 7190:2001-02. The standard itself, and DIN 7190-1:2017-02 that "
    "replaced it, were not read.",
)
COULOMB = Source(
    title="Friction force of a pressed cylinder (own derivation)",
    license_status="own_derivation",
    note="F = ν·p·π·D·L and T = F·D/2 with an even pressure in the joint.",
)
# shrink fits: one coefficient for sliding along and around, as a range
SHRINK = {
    ("steel", "oil_pressure"): (0.12, 0.12),
    ("steel", "oil_pressure_degreased"): (0.18, 0.18),
    ("steel", "heated"): (0.14, 0.14),
    ("steel", "heated_degreased"): (0.20, 0.20),
    ("cast_iron", "oil_pressure"): (0.10, 0.10),
    ("cast_iron", "oil_pressure_degreased"): (0.16, 0.16),
    ("magnesium_aluminium", "dry"): (0.10, 0.25),
    ("brass", "dry"): (0.17, 0.25),
}
# press fits: loosening and sliding, dry and then lubricated
PRESS = {
    "steel_E335": ((0.11, 0.08), (0.08, 0.07)),
    "steel_S235": ((0.10, 0.09), (0.07, 0.06)),
    "cast_iron": ((0.12, 0.11), (0.06, 0.05)),
    "ductile_iron": ((0.10, 0.09), (0.06, 0.05)),
    "aluminium_AlSi12": ((0.07, 0.06), (0.05, 0.04)),
    "bronze_CuPb10Sn": ((0.07, 0.06), None),
    "titanium_TiAl6V4": (None, (0.05, None)),
}
MATERIALS = tuple(dict.fromkeys([m for m, _ in SHRINK] + list(PRESS)))
STATES = tuple(dict.fromkeys([s for _, s in SHRINK] + ["lubricated"]))


def _lookup(joint: str, material: str, state: str):
    """Loosening, sliding low, sliding high; None where the tables have no value."""
    if joint == "shrink":
        if (material, state) not in SHRINK:
            listed = ", ".join(f"{m} with {s}" for m, s in SHRINK)
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table for shrink fits has no value for {material} with {state}.",
                hint=f"It lists {listed}.",
            )
        return None, *SHRINK[material, state]
    if material not in PRESS or state not in ("dry", "lubricated") or PRESS[material][state != "dry"] is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for press fits has no value for {material} with {state}.",
            hint=f"It lists {', '.join(PRESS)}, dry or lubricated; bronze only dry and titanium only lubricated.",
        )
    loose, slide = PRESS[material][state != "dry"]
    return loose, slide, slide


def _formula(v, ctx):
    loose, low, high = _lookup(v["joint"], v["material"], v["surface"])
    out = {}
    if loose is not None:
        out["loosening_friction"] = loose
    if low is not None:
        out |= {"sliding_friction": low, "highest_sliding_friction": high}
    else:
        ctx.warn(
            "no_sliding_value",
            "The table has no value for sliding of this pair; only the value for loosening is known.",
        )
    sizes = [v[name] for name in ("joint_pressure", "joint_diameter", "joint_length")]
    if any(x is not None for x in sizes):
        if any(x is None for x in sizes):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: joint_pressure, joint_diameter and joint_length are needed together.",
                hint="Give all three for the force and the torque, or none.",
            )
        p, d, length = sizes
        normal = p * math.pi * d * length / 1000.0
        out["normal_force"] = normal
        if loose is not None:
            out["loosening_force"] = loose * normal
        if low is not None:
            out |= {"sliding_force": low * normal, "slip_torque": low * normal * d / 2.0}
    if v["shaft_roughness"] is not None or v["hub_roughness"] is not None:
        out["smoothing_loss"] = 0.8 * ((v["shaft_roughness"] or 0.0) + (v["hub_roughness"] or 0.0))
        if v["shaft_roughness"] is None or v["hub_roughness"] is None:
            ctx.warn("one_roughness", "Only one roughness is given; the other surface counts as smooth.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction coefficients of interference fits (DIN 7190)",
        version="1.0.0",
        summary="Friction coefficient of a shrink fit or press fit by the material of the hub, the lubrication and the way of joining, "
        "with the force and torque at which the joint slips and the interference lost by smoothing.",
        keywords=(
            "interference fit friction coefficient",
            "press fit friction coefficient",
            "shrink fit coefficient of friction",
            "coefficient of adhesion DIN 7190",
            "slip torque shrink fit",
            "oil pressed fit friction",
            "surface smoothing interference",
            "过盈配合 摩擦系数",
            "过盈连接 摩擦系数",
            "热装 摩擦系数",
            "压入 摩擦系数",
            "液压装配 过盈 摩擦系数",
        ),
        inputs=(
            Param(
                "joint",
                "shrink: hub heated, shaft cooled or hub widened with oil pressure; press: pushed together at room temperature.",
                kind="choice",
                choices=("shrink", "press"),
            ),
            Param(
                "material",
                "Material against the steel shaft. steel, magnesium_aluminium and brass are for shrink fits, cast_iron for both, the "
                "others for press fits.",
                kind="choice",
                choices=MATERIALS,
            ),
            Param(
                "surface",
                "Shrink fit: oil_pressure (mineral oil), oil_pressure_degreased (glycerine on clean surfaces), heated, "
                "heated_degreased or dry. Press fit: dry or lubricated.",
                kind="choice",
                choices=STATES,
            ),
            optional("joint_pressure", "Pressure in the joint. Give it with the diameter and the length.", "MPa", "p"),
            optional("joint_diameter", "Diameter of the joint.", "mm", "D"),
            optional("joint_length", "Length of the joint.", "mm", "L"),
            optional("shaft_roughness", "Average roughness depth Rz of the shaft.", "um", "Rz_i"),
            optional("hub_roughness", "Average roughness depth Rz of the hub bore.", "um", "Rz_a"),
        ),
        outputs=(
            Output("sliding_friction", "Friction coefficient against sliding, lower value.", "1", "ν_r"),
            Output("highest_sliding_friction", "Upper value of the same.", "1", "ν_r,max"),
            Output(
                "loosening_friction", "Friction coefficient at the start of the movement of a press fit.", "1", "ν_ll"
            ),
            Output("sliding_force", "Axial force at which the joint slides.", "kN", "F_r"),
            Output("loosening_force", "Axial force that starts the movement.", "kN", "F_ll"),
            Output("slip_torque", "Torque at which the joint slides.", "N*m", "T_r"),
            Output("smoothing_loss", "Interference that is lost as the surfaces smooth.", "um", "s"),
            Output("normal_force", "Pressure times the area of the joint.", "kN", "F_n", True),
        ),
        formulas=(
            "ν_r, ν_ll = table(joint, material, surface)",
            "F_n = p·π·D·L",
            "F_r = ν_r·F_n, F_ll = ν_ll·F_n",
            "T_r = F_r·D/2",
            "s = 0.8·(Rz_i + Rz_a)",
        ),
        assumptions=(
            "Shaft of steel; the values for press fits were measured with shafts of the tool steel X210CrW12.",
            "Steady load. The pressure is even along the joint, and the lower coefficient is used for the force and the torque.",
        ),
        limitations=(
            "The values are guide values on the safe side. Tests with your surfaces come first.",
            "A press fit should rest for about 24 hours before the first load.",
            "Heating beyond 300 °C, changing loads and fretting are not covered.",
        ),
        sources=(HANDBOOK, COULOMB),
        related=("mechanical/M-2401", "mechanical/M-2402", "mechanical/M-2404", "mechanical/M-2405"),
        formula=_formula,
    )
)
