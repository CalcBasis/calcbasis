"""mechanical/S-4006 — liquid that the vapour carries to the tray above."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import HUNT_ENTRAINMENT, positive

CALC_ID = "mechanical/S-4006"


def _formula(v, ctx):
    spacing, froth = v["tray_spacing"] / 1000.0, 2.5 * v["clear_liquid"] / 1000.0
    room = spacing - froth
    if room <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the froth reaches the tray above. No result is returned.",
            hint="Take a larger tray spacing or less liquid on the tray.",
        )
    u = v["vapor_flow"] / 3600.0 / v["net_area"]
    factor = 5.7e-6 / (v["surface_tension"] / 1000.0)
    carried = factor * (u / room) ** 3.2
    limit = room * (v["allowed_entrainment"] / factor) ** (1.0 / 3.2)
    out = {
        "vapor_velocity": u,
        "froth_height": froth * 1000.0,
        "entrainment": carried,
        "liquid_carried": carried * v["vapor_flow"] * v["vapor_density"],
        "greatest_velocity": limit,
        "velocity_use": u / limit,
        "least_spacing": (froth + u * (factor / v["allowed_entrainment"]) ** (1.0 / 3.2)) * 1000.0,
    }
    if out["velocity_use"] > 1.0 + 1e-9:
        ctx.warn("entrainment", "More liquid is carried up than allowed; the tray efficiency falls.")
    if not 1.0 <= u <= 4.3 or not 200.0 <= v["tray_spacing"] <= 711.0:
        ctx.warn("outside_tests", "The tests behind the formula had 1.0 to 4.3 m/s and spacings of 200 to 711 mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Entrainment on a sieve tray: liquid carried up by the vapour",
        version="1.0.0",
        summary=(
            "Liquid that the vapour carries from a sieve tray to the one above, after Hunt, Hanson and Wilke, "
            "with the greatest vapour velocity and the least tray spacing for an allowed amount."
        ),
        keywords=(
            "tray entrainment",
            "sieve tray liquid carryover",
            "Hunt correlation",
            "entrainment kg per kg vapour",
            "tray spacing entrainment",
            "雾沫夹带",
            "液沫夹带",
            "雾沫夹带量",
            "塔板夹带",
            "板间距校核",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the conditions on the tray.", "m**3/h", "Q_v"),
            positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_v"),
            positive(
                "net_area", "Cross-section above the tray that the vapour has: column less downcomer.", "m**2", "A_n"
            ),
            positive("tray_spacing", "Distance between two trays.", "mm", "H_t"),
            positive("clear_liquid", "Depth of clear liquid on the tray, about weir height plus crest.", "mm", "h_c"),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ"),
            positive(
                "allowed_entrainment",
                "Allowed liquid per kilogram of vapour.",
                "kg/kg",
                "e_a",
                required=False,
                default=0.1,
                default_reason="usual limit in course designs",
            ),
        ),
        outputs=(
            Output("vapor_velocity", "Vapour velocity above the tray.", "m/s", "u"),
            Output("froth_height", "Height of the froth.", "mm", "h_f"),
            Output("entrainment", "Liquid carried up per kilogram of vapour.", "kg/kg", "e"),
            Output("liquid_carried", "Liquid carried up.", "kg/h", "W_e"),
            Output("greatest_velocity", "Vapour velocity for the allowed amount.", "m/s", "u_m"),
            Output("velocity_use", "Velocity over this one.", "1", "x_u"),
            Output("least_spacing", "Tray spacing for the allowed amount.", "mm", "H_m"),
        ),
        formulas=(
            "u = Q_v/A_n, h_f = 2.5·h_c",
            "e = (5.7·10⁻⁶/σ)·[u/(H_t − h_f)]^3.2 (N/m, m/s, m)",
            "W_e = e·Q_v·ρ_v",
            "u_m = (H_t − h_f)·[e_a·σ/(5.7·10⁻⁶)]^(1/3.2), x_u = u/u_m",
            "H_m = h_f + u·[5.7·10⁻⁶/(e_a·σ)]^(1/3.2)",
        ),
        assumptions=(("The froth is 2.5 times as high as the clear liquid."),),
        limitations=(
            (
                "The tests used a small column of 152 mm without liquid cross flow. Later measurements in a "
                "larger one differed clearly from the formula, so keep a distance to the limit."
            ),
            ("Near flooding the entrainment grows faster; check mechanical/S-4001 as well."),
        ),
        sources=(HUNT_ENTRAINMENT,),
        related=(
            "mechanical/S-4001",
            "mechanical/S-4004",
            "mechanical/S-4005",
        ),
        formula=_formula,
    )
)
