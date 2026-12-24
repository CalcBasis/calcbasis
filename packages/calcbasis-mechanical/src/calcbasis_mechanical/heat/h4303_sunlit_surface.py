"""mechanical/H-4303 — temperature of a surface in the sun."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, scope_error, temperature
from ._radiation import AHTT_SKY, SIGMA, emissive_power, emissivity

CALC_ID = "mechanical/H-4303"


def _formula(v, ctx):
    air, inner, u = v["air_temperature"], v["inner_temperature"], v["inner_transmittance"]
    sky = v["sky_temperature"] if v["sky_temperature"] is not None else air
    if u > 0.0 and inner is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: inner_transmittance needs inner_temperature.", hint="Give both or neither."
        )
    inner = inner if u > 0.0 else air
    e, h = v["emissivity"], v["coefficient"]

    def surface(absorptance):
        low = min(air, sky, inner)
        # Radiation alone could carry the absorbed heat at the upper bound.
        high = max(air, sky, inner) + (absorptance * v["irradiance"] / (e * SIGMA)) ** 0.25
        for _ in range(100):
            t = (low + high) / 2.0
            out = h * (t - air) + e * (emissive_power(t) - emissive_power(sky)) + u * (t - inner)
            if out < absorptance * v["irradiance"]:
                low = t
            else:
                high = t
        return (low + high) / 2.0

    t = surface(v["absorptance"])
    if t > 3000.0:
        raise scope_error(CALC_ID, "the surface would melt.", "Check the irradiance.")
    out = {
        "surface_temperature": t,
        "rise": t - air,
        "absorbed_flux": v["absorptance"] * v["irradiance"],
        "convective_flux": h * (t - air),
        "radiant_flux": e * (emissive_power(t) - emissive_power(sky)),
        "inner_flux": u * (t - inner),
    }
    if v["other_absorptance"] is not None:
        out["other_temperature"] = surface(v["other_absorptance"])
        out["change"] = out["other_temperature"] - t
    if v["irradiance"] > 1500.0:
        ctx.warn("strong_sun", "Unfocused sunshine at the ground stays below about 1100 W/m².")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of a sunlit plate, roof, cabinet or tank wall",
        version="1.0.0",
        summary=(
            "Temperature that a surface reaches in the sun from the balance of absorbed sunshine, radiation to "
            "the sky, convection and heat passing inside, and how much a lighter paint would lower it: roofs, "
            "cabinets, tanks, steel parts, vehicles."
        ),
        keywords=(
            "surface temperature in the sun",
            "sunlit roof temperature",
            "solar heated plate equilibrium temperature",
            "white paint solar reflective temperature",
            "equipment cabinet solar gain",
            "太阳照射表面温度",
            "屋面温度 太阳",
            "箱体日晒温度",
            "罐顶温度 日照",
            "反射涂料降温",
        ),
        inputs=(
            Param("irradiance", "Solar irradiance on the surface.", unit="W/m**2", symbol="I", hard_min=0.0),
            fraction("absorptance", "Share of the sunshine that the surface absorbs.", "a_s"),
            emissivity("emissivity", "Emissivity in the infrared.", "ε"),
            temperature("air_temperature", "Air temperature.", "t_f"),
            temperature(
                "sky_temperature",
                "Radiant temperature of sky or surroundings; that of the air when left out. mechanical/H-4304 estimates it.",
                "t_k",
                required=False,
            ),
            Param("coefficient", "Coefficient of convection to the air.", unit="W/(m**2*K)", symbol="h", hard_min=0.0),
            Param(
                "inner_transmittance",
                "Coefficient from the surface to the inside, 0 for a well insulated back.",
                unit="W/(m**2*K)",
                symbol="U_i",
                required=False,
                default=0.0,
                default_reason="no heat passes inside, which gives the highest temperature",
                hard_min=0.0,
            ),
            temperature("inner_temperature", "Temperature inside.", "t_n", required=False),
            fraction(
                "other_absorptance",
                "Absorptance of another paint to compare with, of the same emissivity.",
                "a_o",
                required=False,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Temperature of the surface.", "degC", "t_s"),
            Output("rise", "Rise above the air.", "delta_degC", "Δt"),
            Output("absorbed_flux", "Absorbed sunshine.", "W/m**2", "q_s"),
            Output("convective_flux", "Heat given to the air.", "W/m**2", "q_c"),
            Output("radiant_flux", "Net heat radiated to sky and surroundings.", "W/m**2", "q_r"),
            Output("inner_flux", "Heat that passes inside.", "W/m**2", "q_i"),
            Output("other_temperature", "Temperature with the other paint.", "degC", "t_so"),
            Output("change", "Other paint less this one.", "delta_degC", "Δt_o"),
        ),
        formulas=(
            "q_s = a_s·I",
            "q_s = h·(t_s − t_f) + ε·σ·(T_s⁴ − T_k⁴) + U_i·(t_s − t_n), solved for t_s",
            "q_c = h·(t_s − t_f), q_r = ε·σ·(T_s⁴ − T_k⁴), q_i = U_i·(t_s − t_n)",
            "Δt = t_s − t_f, Δt_o = t_so − t_s, t_so from the same balance with a_o",
        ),
        assumptions=(
            "The surface has reached its steady temperature; thin sheets do so in minutes, concrete does not.",
            "The whole surface sees the same sky and air.",
        ),
        limitations=(
            "The irradiance on the tilted surface has to be given.",
            "Pipes with fluid at rest are in mechanical/P-815; the Chinese building code uses mechanical/H-7006.",
        ),
        sources=(AHTT_SKY,),
        related=(
            "mechanical/H-4304",
            "mechanical/H-7006",
            "mechanical/P-815",
        ),
        formula=_formula,
    )
)
