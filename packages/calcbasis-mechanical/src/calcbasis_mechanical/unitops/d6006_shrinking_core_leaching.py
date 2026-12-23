"""mechanical/D-6006 — leaching time of a particle by the shrinking core model."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import SHRINKING_CORE, bisect, one_of, positive, share

CALC_ID = "mechanical/D-6006"


def _parts(x: float) -> tuple[float, float, float]:
    """Dimensionless times of film, product layer and reaction at the conversion x."""
    c = (1.0 - x) ** (1.0 / 3.0)
    return x, (1.0 - c) ** 2 * (1.0 + 2.0 * c), 1.0 - c


def _formula(v, ctx):
    steps = ("film_coefficient", "layer_diffusivity", "reaction_constant")
    if all(v[n] is None for n in steps):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one of {', '.join(steps)}.",
            hint="A step that is left out counts as infinitely fast.",
        )
    r = v["particle_diameter"] / 2000.0  # m
    load = v["solid_concentration"] / (v["stoichiometry"] * v["liquid_concentration"])
    film = load * r / (3.0 * v["film_coefficient"]) if v["film_coefficient"] else 0.0
    layer = load * r**2 / (6.0 * v["layer_diffusivity"]) if v["layer_diffusivity"] else 0.0
    surface = load * r / v["reaction_constant"] if v["reaction_constant"] else 0.0

    def seconds(x: float) -> float:
        a, b, c = _parts(x)
        return film * a + layer * b + surface * c

    full = film + layer + surface
    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
    else:
        given = v["time"] * 3600.0
        x = 1.0 if given >= full else bisect(lambda q: seconds(q) - given, 0.0, 1.0)
    used = seconds(x)
    out = {
        "leaching_time": used / 3600.0,
        "conversion_result": x,
        "complete_time": full / 3600.0,
        "core_diameter": v["particle_diameter"] * (1.0 - x) ** (1.0 / 3.0),
        "film_time": film / 3600.0,
        "layer_time": layer / 3600.0,
        "reaction_time": surface / 3600.0,
    }
    if used > 0.0:
        out["layer_share"] = layer * _parts(x)[1] / used
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaching time by the shrinking core model",
        version="1.0.0",
        summary=(
            "Time for a round particle to be leached to a given conversion, or the conversion after a given time, "
            "when the liquid film, diffusion through the leached layer and the reaction at the core each take "
            "their part."
        ),
        keywords=(
            "shrinking core model",
            "leaching kinetics",
            "leaching time",
            "ore leaching",
            "diffusion through product layer",
            "reaction controlled leaching",
            "缩核模型",
            "收缩核模型",
            "浸出动力学",
            "浸出时间",
            "浸出率",
            "内扩散控制",
        ),
        inputs=(
            positive("particle_diameter", "Diameter of the particle.", "mm", "d"),
            positive(
                "solid_concentration",
                "Substance to be leached per volume of the particle, in mol/m³: mass fraction times density over molar mass.",
                "mol/m**3",
                "ρ_B",
            ),
            positive("liquid_concentration", "Reagent in the liquid, which stays constant.", "mol/m**3", "C_A"),
            positive(
                "stoichiometry",
                "Moles of the solid substance that react with one mole of reagent.",
                "1",
                "b",
                required=False,
                default=1.0,
                default_reason="one to one",
            ),
            positive("film_coefficient", "Mass transfer coefficient of the liquid film.", "m/s", "k_l", required=False),
            positive(
                "layer_diffusivity", "Effective diffusivity in the leached layer.", "m**2/s", "D_e", required=False
            ),
            positive(
                "reaction_constant",
                "Rate constant of a first order reaction at the surface of the core.",
                "m/s",
                "k_s",
                required=False,
            ),
            share("conversion", "Share to be leached. Give this or the time.", "X", required=False),
            positive("time", "Leaching time.", "hour", "t", required=False),
        ),
        outputs=(
            Output("leaching_time", "Time for the conversion.", "hour", "t_x"),
            Output("conversion_result", "Share leached.", "1", "X_t"),
            Output("complete_time", "Time until nothing is left.", "hour", "t_f"),
            Output("core_diameter", "Diameter of the core that is left.", "mm", "d_c"),
            Output("film_time", "Time to the end if the film alone counted.", "hour", "t_1"),
            Output("layer_time", "Time to the end if diffusion through the layer alone counted.", "hour", "t_2"),
            Output("reaction_time", "Time to the end if the reaction alone counted.", "hour", "t_3"),
            Output("layer_share", "Share of the time due to diffusion through the layer.", "1", "y_d"),
        ),
        formulas=(
            "r = d/2000, a = ρ_B/(b·C_A)",
            "t_1 = a·r/(3·k_l)/3600, t_2 = a·r²/(6·D_e)/3600, t_3 = a·r/k_s/3600",
            "c = (1 − X_t)^(1/3), d_c = c·d",
            "t_x = t_1·X_t + t_2·(1 − 3·c² + 2·c³) + t_3·(1 − c)",
            "t_f = t_1 + t_2 + t_3",
            "y_d = t_2·(1 − 3·c² + 2·c³)/t_x",
        ),
        assumptions=(
            ("The particle is a sphere that keeps its size, and the core shrinks evenly behind a porous layer."),
            (
                "The concentration profile in the layer adjusts at once, and the reaction is of first order in "
                "the reagent."
            ),
        ),
        limitations=(
            (
                "The parameters must be fitted to leaching tests. One test at one size cannot tell the three "
                "steps apart: compare several sizes."
            ),
            ("For a mixture of sizes add up the conversion of each size class."),
            ("A particle that crumbles or dissolves completely follows another law."),
        ),
        sources=(SHRINKING_CORE,),
        related=(
            "mechanical/D-6001",
            "mechanical/D-6002",
        ),
        formula=_formula,
    )
)
