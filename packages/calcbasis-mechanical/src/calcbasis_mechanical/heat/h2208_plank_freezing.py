"""mechanical/H-2208 — freezing time of food by Plank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, own, positive, scope_error, temperature
from ._transient import COOLED

CALC_ID = "mechanical/H-2208"


PLANK = own(
    "Quasi-steady freezing of a slab, cylinder and sphere to the middle",
    "Derived from the balance of latent heat at the front with steady conduction through the frozen layer, the "
    "packaging and the film; with the thickness or diameter D the factors are P = 1/2, 1/4, 1/6 and "
    "R = 1/8, 1/16, 1/24, the relation known by the name of R. Plank.",
)


def _formula(v, ctx):
    gap = v["freezing_temperature"] - v["medium_temperature"]
    if gap <= 0.0:
        raise scope_error(CALC_ID, "the medium is not colder than the freezing temperature.", "Take a colder one.")
    if v["cooled_sides"] == "one" and v["shape"] != "slab":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: only a slab can be cooled on one side.",
            hint="Leave cooled_sides out for a cylinder or sphere.",
        )
    n = {"slab": 1.0, "cylinder": 2.0, "sphere": 3.0}[v["shape"]]
    length = v["size"] / (1000.0 if v["cooled_sides"] == "one" else 2000.0)
    parts = {
        "surface_share": length / (n * v["coefficient"]),
        "packaging_share": length * v["packaging_resistance"] / n,
        "inner_share": length**2 / (2.0 * n * v["conductivity"]),
    }
    total = sum(parts.values())
    seconds = v["density"] * v["latent_heat"] * 1000.0 / gap * total
    out = {name: part / total for name, part in parts.items()}
    out |= {"freezing_time": seconds / 3600.0, "heat_per_mass": v["latent_heat"]}
    if v["mass"] is not None:
        out["mean_power"] = v["mass"] * v["latent_heat"] / seconds
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing time of food and wet goods (Plank)",
        version="1.0.0",
        summary=(
            "Time to freeze a slab, long cylinder or ball of food or other wet goods in cold air, brine or a "
            "plate freezer, with packaging, and the share of the time that the surface, the packaging and the "
            "goods themselves take."
        ),
        keywords=(
            "Plank equation freezing time",
            "food freezing time",
            "blast freezer time",
            "plate freezer time meat",
            "freezing time packaged food",
            "普朗克公式",
            "食品冻结时间",
            "速冻时间",
            "平板冻结",
            "冻结时间 包装",
        ),
        inputs=(
            Param("shape", "Slab, long cylinder or sphere.", kind="choice", choices=("slab", "cylinder", "sphere")),
            positive("size", "Whole thickness of the slab, or diameter.", "mm", "D"),
            COOLED,
            positive("density", "Density of the goods before freezing.", "kg/m**3", "ρ"),
            positive(
                "latent_heat",
                "Heat of freezing per mass of the goods: that of water times the water content.",
                "kJ/kg",
                "L_h",
            ),
            positive("conductivity", "Conductivity of the frozen goods.", "W/(m*K)", "k"),
            temperature("freezing_temperature", "Temperature at which the goods begin to freeze.", "t_p"),
            temperature("medium_temperature", "Temperature of the cold air, brine or plates.", "t_f"),
            coefficient("coefficient", "Surface coefficient.", "h"),
            Param(
                "packaging_resistance",
                "Resistance of the packaging per area: its thickness over its conductivity.",
                unit="m**2*K/W",
                symbol="R_v",
                required=False,
                default=0.0,
                default_reason="goods without packaging",
                hard_min=0.0,
            ),
            positive("mass", "Mass of the load.", "kg", "m", required=False),
        ),
        outputs=(
            Output("freezing_time", "Freezing time.", "hour", "τ_f"),
            Output("surface_share", "Share of the surface coefficient in it.", "1", "x_h"),
            Output("packaging_share", "Share of the packaging.", "1", "x_v"),
            Output("inner_share", "Share of the conduction inside the goods.", "1", "x_k"),
            Output("heat_per_mass", "Heat of freezing per mass.", "kJ/kg", "q_m"),
            Output("mean_power", "Mean cooling power for the load.", "kW", "P"),
        ),
        formulas=(
            "n = 1 (slab), 2 (cylinder), 3 (sphere); L_c = D/2, or D for a slab cooled on one side",
            "τ_f = ρ·L_h/(t_p − t_f)·(L_c/(n·h) + L_c·R_v/n + L_c²/(2·n·k))",
            "x_h, x_v, x_k: the three terms over their sum",
            "q_m = L_h, P = m·L_h/τ_f",
        ),
        assumptions=(
            "The goods are at their freezing temperature at the start and freeze at that one temperature.",
            "The heat stored in the frozen goods is small against the heat of freezing.",
        ),
        limitations=(
            (
                "Cooling before and after freezing is not included; the real time is longer, often by a fifth or "
                "more. mechanical/H-2008 gives the time to cool down first."
            ),
            "Food freezes over a range of temperature, so treat the result as an estimate.",
        ),
        sources=(PLANK,),
        related=(
            "mechanical/H-2207",
            "mechanical/H-2008",
            "mechanical/H-2009",
        ),
        formula=_formula,
    )
)
