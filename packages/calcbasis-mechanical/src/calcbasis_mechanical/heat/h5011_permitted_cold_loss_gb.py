"""mechanical/H-5011 — permitted cold loss to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import scope_error
from ._gb50264 import AIR, DEW, HUMIDITY, SURFACE_FIXED, dew, gb50264

CALC_ID = "mechanical/H-5011"


COLD = gb50264(
    "Clause 5.4.2 and its notes, clause 5.9.4",
    "Read for the two equations of the permitted cold loss and the difference of 4.5 °C between them.",
)


def _formula(v, ctx):
    dewy = dew(CALC_ID, v)
    apart = v["ambient_temperature"] - dewy
    if apart <= 0.0:
        raise scope_error(
            CALC_ID, "the air is saturated.", "Every cold surface sweats: dry the air or heat the jacket."
        )
    used = min(apart, 4.5)
    if apart <= 4.5:
        ctx.warn(
            "damp_air", "The permitted loss puts the surface on the dew point: check condensation with 0.3 K more."
        )
    return {
        "used_dew_point": dewy,
        "dew_difference": apart,
        "permitted_loss": -used * v["surface_coefficient"],
        "surface_temperature": v["ambient_temperature"] - used,
        "surface_margin": apart - used,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Permitted cold loss of insulated equipment and pipes (GB 50264)",
        version="1.0.0",
        summary=(
            "Largest permitted cold loss per outer area of cold insulation from the temperature and the dew point "
            "of the air after GB 50264-2013, and the surface temperature that belongs to it."
        ),
        keywords=(
            "GB 50264 maximum allowable cold loss",
            "permitted cold loss insulation",
            "allowable heat gain cold insulation",
            "最大允许冷损失量",
            "允许冷损失",
            "保冷 冷损失量",
            "GB 50264 5.4.2",
            "露点 冷损失",
            "保冷层冷量损失",
        ),
        inputs=(
            AIR,
            DEW,
            HUMIDITY,
            SURFACE_FIXED,
        ),
        outputs=(
            Output("used_dew_point", "Dew point of the air.", "degC", "T_dw"),
            Output("dew_difference", "Air temperature less the dew point.", "delta_degC", "ΔT_a"),
            Output(
                "permitted_loss",
                "Largest permitted cold loss per outer area; negative, as heat flows in.",
                "W/m**2",
                "Q_m",
            ),
            Output("surface_temperature", "Temperature of the surface at this loss.", "degC", "T_s"),
            Output("surface_margin", "Surface temperature above the dew point.", "delta_degC", "ΔT_s"),
        ),
        formulas=(
            "ΔT_a = T_a − T_d",
            "Q_m = −ΔT_a·α_s for ΔT_a ≤ 4.5 K",
            "Q_m = −4.5 K·α_s for ΔT_a > 4.5 K",
            "T_s = T_a + Q_m/α_s, ΔT_s = T_s − T_d",
        ),
        assumptions=("The surface coefficient is the fixed one of the code, 8.141 W/(m²·K).",),
        limitations=(
            (
                "In damp air, up to 4.5 K, the surface at this loss lies on the dew point itself: check the thickness "
                "with the 0.3 K of mechanical/H-5005."
            ),
            (
                "The notes of the code allow the 4.5 K to be shifted with the ratio of the price of cold to that of "
                "insulation; here it is fixed."
            ),
            (
                "Take the design temperature of the air for air conditioning in summer and the mean humidity of the "
                "warmest month."
            ),
        ),
        sources=(COLD,),
        related=(
            "mechanical/H-5003",
            "mechanical/H-5005",
            "mechanical/H-5012",
            "mechanical/H-5015",
        ),
        formula=_formula,
    )
)
