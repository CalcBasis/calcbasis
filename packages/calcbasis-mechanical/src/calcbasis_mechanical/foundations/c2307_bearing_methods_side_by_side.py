"""mechanical/C-2307 — Bearing capacity of a footing by five methods side by side."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import is6403, refuse_no_strength, ufc_mechanics
from ._gb import gb50007, hk_foundations, not_negative, positive
from .c2102_capacity_from_shear_strength import _formula as chinese
from .c2202_meyerhof_capacity import _formula as meyerhof
from .c2203_hansen_capacity import _formula as hansen
from .c2303_capacity_hong_kong import _formula as hong_kong
from .c2304_capacity_is6403 import _formula as indian

CALC_ID = "mechanical/C-2307"
SCOPE = "Each value comes from the calculation of that method (C-2202, C-2203, C-2304, C-2303, C-2102)."


class _Quiet:
    """The notes of the single methods are not repeated here."""

    def warn(self, *_):
        return None


def _formula(v, ctx):
    c, phi, gamma, depth = v["cohesion"], v["friction_angle"], v["unit_weight"], v["depth"]
    b, length, safety = v["width"], v["length"], v["safety_factor"]
    refuse_no_strength(c, phi, CALC_ID)
    if length < b:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: length must not be below width.", hint="width is the shorter side."
        )
    quiet, side = _Quiet(), gamma * depth
    both = dict(
        cohesion=c,
        friction_angle=phi,
        width=b,
        length=length,
        depth=depth,
        unit_weight=gamma,
        safety_factor=safety,
        water_depth=None,
    )
    level = dict(load_angle=0.0, depth_width=None)
    flat = dict(
        horizontal_force=0.0,
        vertical_load=None,
        base_adhesion=0.0,
        base_angle=0.0,
        ground_angle=0.0,
        force_direction="width",
        depth_width=None,
    )
    ultimate = {
        "meyerhof": meyerhof(both | level, quiet)["ultimate_capacity"],
        "hansen": hansen(both | flat, quiet)["ultimate_capacity"],
        "is6403": side
        + indian(
            both
            | dict(
                load_angle=0.0,
                shape="rectangle",
                unit_weight_above=gamma,
                unit_weight_below=gamma,
                backfill="loose",
                failure="general",
                density_index=None,
            ),
            quiet,
        )["net_ultimate_capacity"],
        "hong_kong": hong_kong(
            both
            | dict(
                base_tilt=0.0,
                slope_angle=0.0,
                width_eccentricity=0.0,
                length_eccentricity=0.0,
                vertical_load=1.0,
                horizontal_load=0.0,
                push_direction="width",
                crest_distance=None,
            ),
            quiet,
        )["ultimate_capacity"],
    }
    allowed = {name: (value - side) / safety + side for name, value in ultimate.items()}
    if phi <= 40.0:
        allowed["gb50007"] = chinese(
            dict(
                width=b,
                friction_angle=phi,
                eccentricity=0.0,
                width_factor=v["width_factor"],
                soil=v["soil"],
                unit_weight_below=gamma,
                unit_weight_above=gamma,
                depth=depth,
                cohesion=c,
            ),
            quiet,
        )["bearing_capacity"]
        if phi > 22.0 and v["width_factor"] is None:
            ctx.warn(
                "gb_width_factor",
                "Above 22° GB 50007 has a larger factor M_b in its table than the theory used here. Enter it as width_factor for the full value.",
            )
    else:
        ctx.warn("gb_left_out", "GB 50007 has no values above 40°, so its result is left out.")
    low, high = min(allowed.values()), max(allowed.values())
    return {
        "lowest": low,
        "highest": high,
        "spread": high / low,
        **{f"allowable_{name}": value for name, value in allowed.items()},
        **{f"ultimate_{name}": value for name, value in ultimate.items()},
        "surcharge": side,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of a footing by five methods side by side",
        version="1.0.0",
        summary="Bearing capacity of one footing under a centred vertical load by Meyerhof, Hansen, IS 6403, the Hong Kong code and GB 50007 (5.2.5), with the same safety factor, to show how far the methods differ.",
        keywords=(
            "哪种地基承载力公式最小",
            "which bearing capacity method gives the lowest value",
            "bearing capacity",
            "comparison",
            "Meyerhof",
            "Hansen",
            "IS 6403",
            "Hong Kong",
            "GB 50007",
            "bearing capacity factors",
            "method comparison",
            "地基承载力",
            "承载力比较",
            "多规范对比",
            "规范对比",
            "抗剪强度指标",
            "梅耶霍夫",
            "汉森",
            "香港规范",
            "印度规范",
        ),
        inputs=(
            not_negative("cohesion", "Cohesion, or the undrained strength with a friction angle of 0.", "kPa", "c"),
            not_negative("friction_angle", "Angle of friction.", "deg", "φ", hard_max=45.0),
            positive(
                "unit_weight",
                "Unit weight of the soil beside and below the footing. With ground water up to the base take less, on the safe side the submerged weight.",
                "kN/m**3",
                "γ",
            ),
            positive("width", "Width of the footing, the shorter side.", "m", "B"),
            positive("length", "Length of the footing.", "m", "L"),
            not_negative("depth", "Depth of the base below the ground.", "m", "D"),
            positive(
                "safety_factor",
                "Safety factor on the net ultimate pressure, the same for all methods but GB 50007.",
                "1",
                "F_S",
                default=3.0,
                default_reason="usual value for footings",
            ),
            Param(
                "soil",
                "sand lets GB 50007 count a width of at least 3 m.",
                kind="choice",
                choices=("other", "sand"),
                default="other",
                default_reason="clay, silt or mixed soil, on the safe side",
            ),
            positive("width_factor", "Factor M_b of GB 50007, Table 5.2.5.", "1", "M_b", False),
        ),
        outputs=(
            Output("lowest", "Lowest allowable pressure.", "kPa", "q_min"),
            Output("highest", "Highest allowable pressure.", "kPa", "q_max"),
            Output("spread", "Highest over lowest.", "1", "r_q"),
            Output("allowable_meyerhof", "Allowable pressure by Meyerhof.", "kPa", "q_a1"),
            Output("allowable_hansen", "Allowable pressure by Hansen.", "kPa", "q_a2"),
            Output("allowable_is6403", "Allowable pressure by IS 6403.", "kPa", "q_a3"),
            Output("allowable_hong_kong", "Allowable pressure by the Hong Kong code.", "kPa", "q_a4"),
            Output("allowable_gb50007", "Characteristic bearing capacity by GB 50007, 5.2.5.", "kPa", "f_a"),
            Output("ultimate_meyerhof", "Ultimate pressure by Meyerhof.", "kPa", "q_u1"),
            Output("ultimate_hansen", "Ultimate pressure by Hansen.", "kPa", "q_u2"),
            Output("ultimate_is6403", "Ultimate pressure by IS 6403.", "kPa", "q_u3"),
            Output("ultimate_hong_kong", "Ultimate pressure by the Hong Kong code.", "kPa", "q_u4"),
            Output("surcharge", "Pressure of the soil beside the base.", "kPa", "q_0"),
        ),
        formulas=(
            "q_a = (q_u − q_0)/F_S + q_0, q_0 = γ·D",
            "q_u = c·N_c·s_c·d_c + q_0·N_q·s_q·d_q + 0.5·γ·B·N_γ·s_γ·d_γ (with the factors of each method)",
            "f_a = M_b·γ·b + M_d·γ·D + M_c·c (GB 50007, 5.2.5)",
            "r_q = q_max/q_min",
        ),
        assumptions=(
            "The load is centred and upright, the ground and the base are level.",
            "The soil is the same beside and below the footing.",
            "IS 6403 is taken for general shear failure and without depth factors, as for backfill that is not compacted.",
        ),
        limitations=(
            SCOPE,
            "The comparison covers strength only. Settlement often decides, above all in sand (C-3000 and up).",
            "GB 50007 gives a characteristic value without a safety factor; it wants characteristic strengths c_k and φ_k from tests.",
            "The Hong Kong code counts the soil beside the base to 3 m at most and stops at 3000 kPa.",
            "Do not pick the highest value: use the method that the project asks for.",
        ),
        sources=(
            ufc_mechanics("5-3.2 to 5-3.4", "Methods of Meyerhof and Hansen."),
            is6403("5.1.2", "Ultimate net bearing capacity."),
            hk_foundations("2.2.4", "Bearing capacity from soil strength."),
            gb50007("5.2.5", "Bearing capacity from shear strength."),
        ),
        related=(
            "mechanical/C-2202",
            "mechanical/C-2203",
            "mechanical/C-2303",
            "mechanical/C-2304",
            "mechanical/C-2102",
        ),
        formula=_formula,
    )
)
