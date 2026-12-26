"""mechanical/J-1103 — shear strength of masonry (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, EC_UNIT, ec_shear_strength, en1996, missing, scope_error

CALC_ID = "mechanical/J-1103"


# Table 3.4, MPa: general purpose mortar from M10, from M2.5 and from M1, then thin layer mortar.
_INITIAL = {"clay": (0.30, 0.20, 0.10, 0.30), "calcium_silicate": (0.20, 0.15, 0.10, 0.40)}
_OTHERS = (0.20, 0.15, 0.10, 0.30)


def _table(v):
    row = _INITIAL.get(v["unit_material"], _OTHERS)
    if v["mortar"] == "thin_layer":
        return row[3]
    if v["mortar"] == "lightweight":
        return 0.15
    strength = v["mortar_strength"]
    if strength is None:
        raise missing(CALC_ID, "general purpose mortar needs mortar_strength.", "Give f_m, for example 5 MPa for M5.")
    if strength < 1.0:
        raise scope_error(CALC_ID, "Table 3.4 starts at mortar M1.", "Use a stronger mortar or a test value.")
    return row[0] if strength >= 10.0 else row[1] if strength >= 2.5 else row[2]


def _formula(v, ctx):
    initial = v["initial_strength"] if v["initial_strength"] is not None else _table(v)
    stress, units = v["compressive_stress"], v["unit_strength"]
    if v["joints"] == "shell_bedded":
        if v["mortar"] != "general":
            raise scope_error(CALC_ID, "shell bedding needs general purpose mortar.", "Choose another kind of joint.")
        if v["strip_width"] is None or v["wall_thickness"] is None:
            raise missing(CALC_ID, "shell bedding needs strip_width and wall_thickness.", "Give g and t.")
        if v["strip_width"] > v["wall_thickness"]:
            raise scope_error(CALC_ID, "the strips are wider than the wall.", "Check strip_width and wall_thickness.")
        strength, limit = ec_shear_strength(initial, stress, units, "unfilled")
        strength = min(strength, v["strip_width"] / v["wall_thickness"] * initial + 0.4 * stress)
    else:
        strength, limit = ec_shear_strength(initial, stress, units, v["joints"])
    return {"shear_strength": strength, "initial_strength_used": initial, "upper_limit": limit}


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of masonry (Eurocode 6)",
        version="1.0.0",
        summary="Characteristic shear strength f_vk of masonry from its initial shear strength and the pressure on the bed joints, for filled, unfilled and shell bedded joints.",
        keywords=(
            "masonry shear strength",
            "initial shear strength",
            "fvk",
            "fvk0",
            "shell bedded",
            "砌体抗剪强度",
            "初始抗剪强度",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            EC_UNIT,
            Param(
                "mortar",
                "general, thin_layer (bed joints of 0.5 to 3 mm) or lightweight.",
                kind="choice",
                choices=("general", "thin_layer", "lightweight"),
            ),
            Param(
                "mortar_strength",
                "Compressive strength of general purpose mortar.",
                unit="MPa",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_stress",
                "Design pressure on the bed joints, as mean over the compressed part of the wall.",
                unit="MPa",
                symbol="σ_d",
                hard_min=0.0,
            ),
            Param(
                "unit_strength",
                "Normalised mean compressive strength of the units.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joints",
                "filled: all joints. unfilled: upright joints without mortar, units touch. shell_bedded: units on two or more strips of general purpose mortar.",
                kind="choice",
                choices=("filled", "unfilled", "shell_bedded"),
                required=False,
                default="filled",
                default_reason="all joints filled with mortar",
            ),
            Param(
                "strip_width",
                "Total width of the mortar strips. Needed for shell bedding.",
                unit="mm",
                symbol="g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall. Needed for shell bedding.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_strength",
                "Initial shear strength from tests, in place of Table 3.4.",
                unit="MPa",
                symbol="f_vk0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_strength", "Characteristic shear strength of the masonry.", "MPa", "f_vk"),
            Output("initial_strength_used", "Initial shear strength without pressure.", "MPa", "f_vk0"),
            Output("upper_limit", "Limit from the strength of the units.", "MPa", "f_v,lim"),
        ),
        formulas=(
            "filled: f_vk = f_vk0 + 0.4·σ_d ≤ 0.065·f_b",
            "unfilled: f_vk = 0.5·f_vk0 + 0.4·σ_d ≤ 0.045·f_b",
            "shell bedded: f_vk = (g/t)·f_vk0 + 0.4·σ_d, not above the value for unfilled",
        ),
        assumptions=(
            "The mortar has no admixtures or additives (for Table 3.4).",
            "A mortar strength between two classes counts as the lower class.",
        ),
        limitations=(
            EC_SCOPE,
            "Some National Annexes use another upper limit f_vlt; then compare with it by hand.",
            "Each mortar strip of shell bedding is at least 30 mm wide.",
        ),
        sources=(en1996("3.6.2, Table 3.4", "Equations 3.5 to 3.7 and the initial shear strength."),),
        related=(
            "mechanical/J-2403",
            "mechanical/J-1101",
            "mechanical/J-1104",
            "mechanical/J-1005",
        ),
        formula=_formula,
    )
)
