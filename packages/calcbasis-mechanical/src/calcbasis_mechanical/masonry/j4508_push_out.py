"""mechanical/J-4508 — mortar strength from the push-out test (GB/T 50315)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, scope_error

CALC_ID = "mechanical/J-4508"


def _formula(v, ctx):
    count = len(v["bricks"])
    fullness = sum(row["fullness"] for row in v["bricks"]) / count
    if fullness < 0.65 * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            f"the mean share of mortar of {fullness:.3g} is below 0.65.",
            "Use another method, for example mechanical/J-4510 (9.4.4).",
        )
    force = (1.0 if v["brick"] == "fired" else 1.14) * sum(row["force"] for row in v["bricks"]) / count
    factor = 0.45 * fullness**2 + 0.90 * fullness
    strength = 0.30 * (force / factor) ** 1.19
    if not 1.0 <= strength <= 15.0:
        ctx.warn("outside_range", "The method is meant for mortar of 1 to 15 MPa (9.1.1).")
    if count < 3:
        ctx.warn("few_bricks", "The standard asks for at least 3 bricks in a zone.")
    return {
        "zone_strength": strength,
        "mean_force": force,
        "mean_fullness": fullness,
        "fullness_factor": factor,
        "points": count,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mortar strength from the push-out test (GB/T 50315)",
        version="1.0.0",
        summary="Strength of the mortar in a brick wall from the forces that push single header bricks out of the wall and the share of mortar found below them.",
        keywords=(
            "push-out test",
            "single brick",
            "mortar strength on site",
            "mortar fullness",
            "推出法",
            "丁砖推出力",
            "砂浆饱满度",
            "砂浆强度推定",
            "现场检测",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "bricks",
                "Bricks of one test zone, one row each. The standard asks for at least 3.",
                kind="table",
                fields=(
                    Param(
                        "force",
                        "Peak force that pushes the brick out.",
                        unit="kN",
                        symbol="N",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "fullness",
                        "Share of the bed that was covered with mortar.",
                        symbol="B",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "brick",
                "fired: fired solid or perforated bricks. autoclaved: lime-sand or fly ash bricks.",
                kind="choice",
                choices=("fired", "autoclaved"),
                required=False,
                default="fired",
                default_reason="common bricks",
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean strength of the mortar in the zone.", "MPa", "f_2"),
            Output("mean_force", "Mean force with the factor for the brick.", "kN", "N_m"),
            Output("mean_fullness", "Mean share of mortar.", "1", "B_m"),
            Output("fullness_factor", "Factor for the share of mortar.", "1", "ξ_3"),
            Output("points", "Number of bricks.", "1", "n_1"),
        ),
        formulas=(
            "f_2 = 0.30·(N_m/ξ_3)^1.19",
            "ξ_3 = 0.45·B_m² + 0.90·B_m",
            "N_m = ξ_2·mean(N), ξ_2 = 1.00 for fired and 1.14 for autoclaved bricks",
        ),
        assumptions=(
            "Wall of 240 mm, header bricks freed at the top and the sides as in 9.3.1, loaded at about 5 kN/min.",
            "The mean values of the zone go into the equation, not each brick on its own.",
        ),
        limitations=(
            "Follows GB/T 50315-2011. Look for a later edition before you report a result.",
            "The equation has a scatter of about 21 %. Do not use it for walls after fire, heat or chemical attack.",
            "For the strength of a whole part of the building put the zones together with mechanical/J-4512.",
        ),
        sources=(gb50315("9.1.1, 9.4.1 to 9.4.4", "Equations 9.4.1 to 9.4.3-2 and the range of the method."),),
        related=(
            "mechanical/J-4510",
            "mechanical/J-4512",
            "mechanical/J-4507",
            "mechanical/J-4509",
        ),
        formula=_formula,
    )
)
