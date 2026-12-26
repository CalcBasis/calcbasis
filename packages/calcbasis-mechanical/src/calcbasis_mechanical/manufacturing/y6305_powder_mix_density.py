"""mechanical/Y-6305 — theoretical density of a powder mixture and porosity."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIXTURE, need, scope_error

CALC_ID = "mechanical/Y-6305"


def _formula(v, ctx):
    rows = v["components"]
    mass = sum(r["mass_share"] for r in rows)
    volume = sum(r["mass_share"] / r["density"] for r in rows)
    solid = mass / volume
    out = {
        "theoretical_density": solid,
        "first_volume_share": 100.0 * rows[0]["mass_share"] / rows[0]["density"] / volume,
    }
    part, dry, soaked = v["part_density"], v["dry_mass"], v["soaked_mass"]
    if (dry is None) != (soaked is None):
        need(CALC_ID, v, ("dry_mass", "soaked_mass"), "the open porosity")
    if part is None:
        if dry is not None:
            need(CALC_ID, v, ("part_density",), "the open porosity")
        return out
    if part > solid * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the part is denser than the mixture without pores.", "Check shares and densities.")
    pores = max(1.0 - part / solid, 0.0)
    out |= {"relative_density": 100.0 * part / solid, "porosity": 100.0 * pores}
    if dry is not None:
        if soaked < dry:
            raise scope_error(CALC_ID, "the soaked part is lighter than the dry one.", "Exchange the masses.")
        opened = (soaked - dry) * part / (v["liquid_density"] * dry)
        if opened > pores * (1.0 + 1e-6) + 1e-9:
            raise scope_error(CALC_ID, "the liquid needs more room than all pores have.", "Check masses and densities.")
        out |= {"open_porosity": 100.0 * opened, "closed_porosity": 100.0 * max(pores - opened, 0.0)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Theoretical density of a powder mixture and porosity",
        version="1.0.0",
        summary="Pore-free density of a mixture from the mass fractions and densities of its parts, with relative density and porosity of a compact and its share of open pores.",
        keywords=(
            "theoretical density",
            "pore-free density",
            "porosity",
            "powder mixture",
            "理论密度",
            "孔隙率",
            "相对密度",
            "混合粉",
        ),
        inputs=(
            Param(
                "components",
                "Components of the mixture.",
                kind="table",
                fields=(
                    Param(
                        "mass_share",
                        "Share of the mass; only the proportions count.",
                        symbol="w_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "density",
                        "Density of the solid component.",
                        unit="g/cm**3",
                        symbol="ρ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "part_density",
                "Density of the part, from mass and outer dimensions.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dry_mass",
                "Mass of the part, dry.",
                unit="g",
                symbol="m_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soaked_mass",
                "Mass with all open pores full of liquid.",
                unit="g",
                symbol="m_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_density",
                "Density of that liquid.",
                unit="g/cm**3",
                symbol="ρ_l",
                required=False,
                default=0.998,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("theoretical_density", "Density without pores.", "g/cm**3", "ρ_t"),
            Output("relative_density", "Density over density without pores.", "percent", "D_r"),
            Output("porosity", "Share of pores in the volume.", "percent", "P"),
            Output("open_porosity", "Share of open pores in the volume.", "percent", "P_o"),
            Output("closed_porosity", "Share of closed pores in the volume.", "percent", "P_c"),
            Output("first_volume_share", "Share of the first component in the solid volume.", "percent", "φ_1"),
        ),
        formulas=(
            "ρ_t = Σ w_i/Σ(w_i/ρ_i)",
            "D_r = ρ/ρ_t, P = 1 − D_r",
            "P_o = (m_w − m_d)·ρ/(ρ_l·m_d), P_c = P − P_o",
            "φ_1 = (w_1/ρ_1)/Σ(w_i/ρ_i)",
        ),
        assumptions=(
            "The components do not react or dissolve in each other.",
            "Lubricant counts as a component as long as it is in the part.",
        ),
        limitations=(
            "During sintering carbon dissolves in iron and the pore-free density changes slightly.",
            "Rolled density data of alloys may include some pores.",
        ),
        sources=(MIXTURE,),
        related=(
            "mechanical/Y-6301",
            "mechanical/Y-6304",
        ),
        formula=_formula,
    )
)
