"""mechanical/J-1104 — flexural strength of masonry (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_PERPENDS, EC_SCOPE, EC_UNIT, en1996, missing, scope_error

CALC_ID = "mechanical/J-1104"


# Tables in 3.6.3, MPa: general purpose mortar below and from 5 MPa, thin layer, lightweight.
_BED = {
    "clay": (0.10, 0.10, 0.15, 0.10),
    "calcium_silicate": (0.05, 0.10, 0.20, None),
    "aggregate_concrete": (0.05, 0.10, 0.20, None),
    "aerated_concrete": (0.05, 0.10, 0.15, 0.10),
    "manufactured_stone": (0.05, 0.10, None, None),
    "natural_stone": (0.05, 0.10, 0.15, None),
}
_ACROSS = {
    "clay": (0.20, 0.40, 0.15, 0.10),
    "calcium_silicate": (0.20, 0.40, 0.30, None),
    "aggregate_concrete": (0.20, 0.40, 0.30, None),
    "aerated_concrete": (0.20, 0.40, 0.30, 0.15),
    "manufactured_stone": (0.20, 0.40, None, None),
    "natural_stone": (0.20, 0.40, 0.15, None),
}
_LIGHT_UNITS = (0.20, 0.20, 0.20, 0.15)  # aerated concrete below 400 kg/m³


def _formula(v, ctx):
    unit, mortar = v["unit_material"], v["mortar"]
    if unit == "aerated_concrete" and mortar == "thin_layer" and v["unit_strength"] is not None:
        bed = 0.035 * v["unit_strength"]
        across = (0.035 if v["perpend_joints"] == "filled" else 0.025) * v["unit_strength"]
    else:
        if mortar == "general":
            if v["mortar_strength"] is None:
                raise missing(CALC_ID, "general purpose mortar needs mortar_strength.", "Give f_m, 5 MPa for M5.")
            column = 1 if v["mortar_strength"] >= 5.0 else 0
        else:
            column = 2 if mortar == "thin_layer" else 3
        row = _ACROSS[unit]
        if unit == "aerated_concrete":
            if v["unit_density"] is None:
                raise missing(CALC_ID, "aerated concrete needs unit_density.", "Give the dry density of the units.")
            if v["unit_density"] < 400.0:
                row = _LIGHT_UNITS
        bed, across = _BED[unit][column], row[column]
        if bed is None or across is None:
            raise scope_error(CALC_ID, "the code gives no value for these units with this mortar.", "Use test values.")
    if v["unit_flexural_strength"] is not None:
        across = min(across, v["unit_flexural_strength"])
    return {"strength_bed": bed, "strength_across": across, "orthogonal_ratio": bed / across}


register(
    Calculation(
        id=CALC_ID,
        name="Flexural strength of masonry (Eurocode 6)",
        version="1.0.0",
        summary="Characteristic flexural strengths f_xk1 and f_xk2 of masonry for bending across and along the bed joints, with their ratio.",
        keywords=(
            "flexural strength of masonry",
            "fxk1",
            "fxk2",
            "bed joint",
            "bending",
            "orthogonal ratio",
            "砌体弯曲抗拉强度",
            "通缝",
            "齿缝",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            EC_UNIT,
            Param(
                "mortar",
                "general, thin_layer (bed joints of 0.5 to 3 mm) or lightweight. Thin layer and lightweight mortar must be M5 or stronger.",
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
                "unit_density",
                "Dry density of aerated concrete units.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_strength",
                "Normalised strength of aerated concrete units. With it, thin layer masonry uses the equations in place of the tables.",
                unit="MPa",
                symbol="f_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_PERPENDS,
            Param(
                "unit_flexural_strength",
                "Flexural strength of the units, an upper limit for f_xk2.",
                unit="MPa",
                symbol="f_bt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "strength_bed",
                "Strength where the crack runs along the bed joints (wall spans upright).",
                "MPa",
                "f_xk1",
            ),
            Output(
                "strength_across",
                "Strength where the crack runs across the bed joints (wall spans sideways).",
                "MPa",
                "f_xk2",
            ),
            Output("orthogonal_ratio", "Ratio of the two.", "1", "μ"),
        ),
        formulas=(
            "f_xk1, f_xk2 from the tables in 3.6.3",
            "aerated concrete in thin layer mortar: f_xk1 = 0.035·f_b, f_xk2 = 0.035·f_b (filled) or 0.025·f_b (unfilled)",
            "f_xk2 ≤ f_bt, μ = f_xk1/f_xk2",
        ),
        assumptions=("No test values are at hand; the code puts tests first.",),
        limitations=(
            EC_SCOPE,
            "Many National Annexes have their own tables, for example by water absorption of the bricks.",
            "Do not use f_xk1 for walls under earth pressure (6.3.4, note 1).",
        ),
        sources=(en1996("3.6.3, notes 2 to 4", "Tables and equations for the flexural strength."),),
        related=(
            "mechanical/J-2404",
            "mechanical/J-1101",
            "mechanical/J-1103",
            "mechanical/J-1005",
        ),
        formula=_formula,
    )
)
