"""mechanical/M-6003 — tight and slack side tension of a friction belt."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._drive import BELT_MASS, EYTELWEIN, FRICTION, positive, tension_ratio

CALC_ID = "mechanical/M-6003"


def _formula(v, ctx):
    friction, ratio = tension_ratio(v)
    speed, power = v["belt_speed"], v["power"]
    pull = 1000.0 * power / speed
    centrifugal = v["mass_per_length"] * speed**2
    slack = centrifugal + pull / (ratio - 1.0)
    tight = slack + pull
    out = {
        "tight_side_tension": tight,
        "slack_side_tension": slack,
        "effective_pull": pull,
        "centrifugal_tension": centrifugal,
        "tension_ratio": ratio,
        "effective_friction": friction,
    }
    limit = v["allowable_tension"]
    if limit is not None:
        most = max(0.0, (limit - centrifugal) * (1.0 - 1.0 / ratio))
        out["power_capacity"] = most * speed / 1000.0
        out["tension_utilisation"] = tight / limit
        if tight > limit * (1.0 + 1e-9):
            ctx.warn(
                "tension_too_high",
                f"The tight side carries {tight:.4g} N, more than the allowable {limit:.4g} N. At this speed the belt can "
                f"transmit {most * speed / 1000.0:.4g} kW.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt tensions on the tight and slack side",
        version="1.0.0",
        summary=(
            "Tensions on the tight and slack side that a flat belt or V-belt needs at least to transmit a power without "
            "slipping (Euler belt formula with centrifugal force), and the power an allowable tension permits."
        ),
        keywords=(
            "Euler belt formula",
            "capstan equation",
            "Eytelwein",
            "belt friction",
            "tight side",
            "slack side",
            "belt tension",
            "effective pull",
            "V-belt groove angle",
            "欧拉公式",
            "紧边拉力",
            "松边拉力",
            "有效拉力",
            "带传动",
            "皮带打滑",
        ),
        inputs=(
            positive("power", "Power to transmit, with the service factor if one applies.", "kW", "P"),
            positive("belt_speed", "Speed of the belt.", "m/s", "v"),
            *FRICTION,
            BELT_MASS,
            positive("allowable_tension", "Largest tension the belt may carry.", "N", "T_zul", required=False),
        ),
        outputs=(
            Output("tight_side_tension", "Tension on the tight side.", "N", "T_1"),
            Output("slack_side_tension", "Tension on the slack side.", "N", "T_2"),
            Output("effective_pull", "Effective pull, the difference of the two.", "N", "F_u"),
            Output("centrifugal_tension", "Share of the tension from centrifugal force.", "N", "T_c"),
            Output("tension_ratio", "Ratio of the tensions without the centrifugal share.", "1", "m"),
            Output("effective_friction", "Friction coefficient with the wedge effect of the groove.", "1", "μ'"),
            Output("power_capacity", "Largest power at the allowable tension.", "kW", "P_max"),
            Output("tension_utilisation", "Tight side tension over allowable tension.", "1", "T_1/T_zul"),
        ),
        formulas=(
            "F_u = P/v, T_c = q·v²",
            "μ' = μ/sin(φ/2), m = e^(μ'·β)",
            "T_2 = T_c + F_u/(m − 1)",
            "T_1 = T_2 + F_u",
            "P_max = (T_zul − T_c)·(1 − 1/m)·v",
        ),
        assumptions=(
            "The belt is on the point of slipping on the pulley with the given arc of contact, so these are the smallest "
            "tensions that carry the load.",
            "Constant friction coefficient; the belt is thin and bends freely.",
        ),
        limitations=(
            "Not for synchronous belts, which carry the load with their teeth.",
            "Real drives are tensioned higher than this minimum; see mechanical/M-6005.",
            "Bending stress over the pulley comes on top and governs the life of the belt.",
        ),
        sources=(EYTELWEIN,),
        related=("mechanical/M-6001", "mechanical/M-6004", "mechanical/M-6005", "mechanical/M-6103"),
        formula=_formula,
    )
)
