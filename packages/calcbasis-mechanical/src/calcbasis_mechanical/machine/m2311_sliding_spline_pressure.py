"""mechanical/M-2311 — pressure on the teeth of a sliding or flexible involute spline."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-2311"
PSI = 0.006894757293168
AUTODESK = Source(
    title="Autodesk Inventor Help, Allowable Compressive Stresses for Involute Splines",
    publisher="Autodesk",
    license_status="method_cited",
    url="https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-Help/files/GUID-8CF3131F-5FF5-4CE1-AC20-1059DCF4C6AB.htm",
    note="Read on 2026-12-23. The table is in psi, and the column for straight teeth is used. It prints the third hardness as 302 to 251 "
    "HB; 302 to 351 HB is meant, as in the table of the shear stresses.",
)
DEPTH = Source(
    title="Autodesk Inventor Help, Involute Spline Calculation Formulas in English Units",
    publisher="Autodesk",
    license_status="method_cited",
    section="Compressive stresses at the sides of the teeth",
    url="https://help.autodesk.com/cloudhelp/2025/ENU/Inventor-Help/files/GUID-6936BB65-F41D-48AA-9389-5B91A9055D0C.htm",
    note="Read on 2026-12-23: the depth of engagement of about 0.9 modules for a flat root and 1 module for a fillet root, and why the "
    "allowable stress is far below that of gears.",
)
OWN = Source(
    title="Pressure on the sides of spline teeth (own derivation)",
    license_status="own_derivation",
    note="The torque is carried at the pitch diameter by all teeth over the depth h and the length L; friction follows Coulomb's law.",
)
ALLOWABLE = {
    "steel_160_200_HB": 1500.0,
    "steel_230_260_HB": 2000.0,
    "steel_302_351_HB": 3000.0,
    "surface_hardened_48_53_HRC": 4000.0,
    "case_hardened_58_63_HRC": 5000.0,
}
DEPTHS = {"flat_root": 0.9, "fillet_root": 1.0}


def _formula(v, ctx):
    teeth, m = whole(CALC_ID, v["teeth"], "the number of teeth", 4), v["module"]
    d, h, length = m * teeth, DEPTHS[v["root"]] * m, v["engaged_length"]
    design = v["torque"] * v["application_factor"] * v["load_distribution_factor"] * 1000.0
    limit = ALLOWABLE[v["material"]] * PSI * v["wear_life_factor"]
    area = d * teeth * length * h / 2.0
    pressure = design / area
    out = {
        "tooth_pressure": pressure,
        "allowable_pressure": limit,
        "utilization": pressure / limit,
        "torque_capacity": v["torque"] * limit / pressure,
        "needed_length": length * pressure / limit,
        "pitch_diameter": d,
        "engaged_depth": h,
        "tooth_force": 2.0 * v["torque"] * 1000.0 / (d * teeth),
    }
    if v["friction_coefficient"] is not None:
        out["sliding_force"] = (
            v["friction_coefficient"] * 2.0 * v["torque"] / (d * math.cos(math.radians(v["pressure_angle"])))
        )
    if pressure > limit * (1.0 + 1e-9):
        ctx.warn(
            "pressure_too_high", "The pressure on the teeth is above the allowable value. The spline will wear fast."
        )
    if v["load_distribution_factor"] == 1.0:
        ctx.warn(
            "even_load",
            "The load is taken as even over all teeth and the whole length. Misalignment raises the pressure.",
        )
    if length > d * (1.0 + 1e-9):
        ctx.warn(
            "long_spline", "The spline is longer than its pitch diameter. The far end carries little of the torque."
        )
    return out


def _factor(name: str, text: str, symbol: str, reason: str) -> Param:
    return positive(name, text, "1", symbol, required=False, default=1.0, default_reason=reason)


register(
    Calculation(
        id=CALC_ID,
        name="Sliding involute spline: tooth pressure and wear limit",
        version="1.0.0",
        summary="Pressure on the tooth sides of a sliding or flexible involute spline against the allowable value for its hardness, with "
        "the torque it can carry, the length it needs and the force to slide it under torque.",
        keywords=(
            "sliding spline allowable pressure",
            "spline wear",
            "flexible spline compressive stress",
            "involute spline allowable compressive stress",
            "spline tooth pressure",
            "splined shaft sliding under load",
            "滑移花键 许用比压",
            "花键 磨损",
            "滑动花键 比压",
            "花键 齿面压力",
            "花键 滑动力",
        ),
        inputs=(
            positive("torque", "Torque that the spline carries.", "N*m", "T"),
            positive("module", "Module of the spline.", "mm", "m"),
            positive("teeth", "Number of teeth.", "1", "z"),
            positive("engaged_length", "Length over which the teeth touch.", "mm", "L"),
            Param(
                "material",
                "Steel and hardness of the softer part.",
                kind="choice",
                choices=tuple(ALLOWABLE),
            ),
            Param(
                "root",
                "flat_root: about 0.9 modules of the tooth touch; fillet_root: about 1 module.",
                kind="choice",
                choices=tuple(DEPTHS),
                default="flat_root",
                default_reason="gives the higher pressure",
            ),
            _factor("application_factor", "Factor for shocks of the drive.", "K_A", "steady torque"),
            _factor(
                "load_distribution_factor",
                "Highest load on a tooth over the mean one, from misalignment.",
                "K_m",
                "perfect alignment",
            ),
            _factor(
                "wear_life_factor",
                "Factor on the allowable pressure for the number of cycles, from tests or a standard.",
                "K_w",
                "the plain value of the table",
            ),
            optional(
                "friction_coefficient", "Friction of the tooth sides, for the force to slide the spline.", "1", "μ"
            ),
            Param(
                "pressure_angle",
                "Pressure angle of the spline, for the force to slide it.",
                unit="deg",
                symbol="α",
                default=30.0,
                default_reason="the usual angle of involute splines",
                hard_min=15.0,
                hard_max=45.0,
                range_reason="involute splines have angles in this range",
            ),
        ),
        outputs=(
            Output("tooth_pressure", "Pressure on the tooth sides with all factors.", "MPa", "p"),
            Output("allowable_pressure", "Allowable pressure.", "MPa", "p_zul"),
            Output("utilization", "Pressure over the allowable one.", "1", "u"),
            Output("torque_capacity", "Torque at which the allowable pressure is reached.", "N*m", "T_max"),
            Output("needed_length", "Engaged length that brings the pressure to the allowable one.", "mm", "L_req"),
            Output("sliding_force", "Axial force to slide the spline under the torque.", "kN", "F_a"),
            Output("pitch_diameter", "Pitch diameter.", "mm", "d"),
            Output("engaged_depth", "Depth over which the teeth touch.", "mm", "h", True),
            Output("tooth_force", "Mean force around the axis on one tooth.", "N", "F_z", True),
        ),
        formulas=(
            "d = m·z, h = 0.9·m (flat root) or 1.0·m (fillet root)",
            "p = 2·T·K_A·K_m/(d·z·L·h)",
            "u = p/(p_zul), p_zul = table(material)·K_w",
            "T_max = T/u, L_req = L·u",
            "F_a = μ·2·T/(d·cos α)",
        ),
        assumptions=(
            "Straight teeth, not crowned. All teeth share the torque; K_m raises the pressure where they do not.",
            "Lubricated steel on steel. The table is meant for splines that move or tilt under load.",
        ),
        limitations=(
            "No life in hours or cycles is given. The factor K_w has to come from tests or from a standard.",
            "Fixed splines may carry more; see mechanical/M-2307 for their strength.",
            "The shear strength of the teeth and the bursting of the hub are not checked.",
        ),
        sources=(AUTODESK, DEPTH, OWN),
        related=("mechanical/M-2307", "mechanical/M-1418", "mechanical/M-2005"),
        formula=_formula,
    )
)
