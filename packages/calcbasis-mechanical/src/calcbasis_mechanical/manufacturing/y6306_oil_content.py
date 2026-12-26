"""mechanical/Y-6306 — oil content and open porosity of a sintered part."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import PORE_VOLUME, one_of, scope_error

CALC_ID = "mechanical/Y-6306"


def _formula(v, ctx):
    dry, soaked = v["dry_mass"], v["soaked_mass"]
    if soaked < dry:
        raise scope_error(CALC_ID, "the soaked part is lighter than the dry one.", "Swap the masses.")
    if one_of(CALC_ID, v, ("volume", "submerged_mass")) == "volume":
        volume = v["volume"]
    else:
        volume = (soaked - v["submerged_mass"]) / v["water_density"]
        if volume <= 0.0:
            raise scope_error(CALC_ID, "the part weighs as much in water as in air.", "Check submerged_mass.")
    oil = (soaked - dry) / v["oil_density"]
    share = oil / volume
    if share >= 1.0:
        raise scope_error(CALC_ID, "the oil fills more than the part.", "Check masses and volume.")
    out = {
        "oil_content": 100.0 * share,
        "oil_volume": oil,
        "dry_density": dry / volume,
        "wet_density": soaked / volume,
    }
    if v["solid_density"] is not None:
        pores = 1.0 - dry / (volume * v["solid_density"])
        if pores <= 0.0:
            raise scope_error(CALC_ID, "the part is denser than the solid metal.", "Check solid_density and volume.")
        if share > pores * (1.0 + 1e-6):
            ctx.warn(
                "more_oil_than_pores", "The oil takes more room than the pores: oil on the surface or a wrong density."
            )
        out |= {
            "total_porosity": 100.0 * pores,
            "closed_porosity": 100.0 * (pores - share),
            "filling": 100.0 * share / pores,
        }
    if v["least_content"] is not None and 100.0 * share < v["least_content"] * (1.0 - 1e-9):
        ctx.warn(
            "too_little_oil", "The oil content is below what is asked for: soak longer under vacuum or press less."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil content and open porosity of a sintered part",
        version="1.0.0",
        summary="Oil content of an impregnated sintered bearing from its mass dry and soaked, its density in both states, the open and closed porosity, and the oil that a new part of given density can take.",
        keywords=(
            "oil impregnation",
            "sintered bearing",
            "oil content",
            "interconnected porosity",
            "含油轴承",
            "浸油量",
            "含油率",
            "连通孔隙",
            "粉末冶金",
        ),
        inputs=(
            Param("dry_mass", "Mass without oil.", unit="g", symbol="m_d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "soaked_mass",
                "Mass with the pores full of oil.",
                unit="g",
                symbol="m_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume",
                "Volume of the part. Give this or submerged_mass.",
                unit="cm**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "submerged_mass",
                "Apparent mass of the soaked part hanging in water.",
                unit="g",
                symbol="m_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_density",
                "Density of the oil.",
                unit="g/cm**3",
                symbol="ρ_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_density",
                "Density of the water.",
                unit="g/cm**3",
                symbol="ρ_w",
                required=False,
                default=0.998,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solid_density",
                "Density of the metal without pores, for the total porosity.",
                unit="g/cm**3",
                symbol="ρ_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_content",
                "Oil content that is asked for.",
                unit="percent",
                symbol="P_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("oil_content", "Oil volume over the volume of the part.", "percent", "P_o"),
            Output("oil_volume", "Volume of oil in the part.", "cm**3", "V_o"),
            Output("dry_density", "Density without oil.", "g/cm**3", "ρ_d"),
            Output("wet_density", "Density with oil.", "g/cm**3", "ρ_i"),
            Output("total_porosity", "All pores over the volume of the part.", "percent", "P_t"),
            Output("closed_porosity", "Pores that the oil does not reach.", "percent", "P_c"),
            Output("filling", "Oil volume over the volume of all pores.", "percent", "S_o"),
        ),
        formulas=(
            "V = (m_s − m_w)/ρ_w",
            "P_o = 100·(m_s − m_d)/(ρ_o·V)",
            "P_t = 100·(1 − m_d/(V·ρ_s))",
            "P_c = P_t − P_o, S_o = 100·P_o/P_t",
        ),
        assumptions=("All open pores are full of oil and the surface is wiped dry.",),
        limitations=(
            "Mass lost by burning off or dissolving the old oil must be complete before the dry mass is taken.",
            "Standards for sintered bearings fix the way to soak and to weigh; follow the one in your order.",
        ),
        sources=(PORE_VOLUME,),
        related=(
            "mechanical/Y-6305",
            "mechanical/Y-6304",
            "mechanical/Y-6303",
        ),
        formula=_formula,
    )
)
