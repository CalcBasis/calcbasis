"""mechanical/Y-8202 — electroplating thickness, time and current."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FARADAY, FARADAY_CONSTANT, need, one_of

CALC_ID = "mechanical/Y-8202"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("current_density", "current")) == "current":
        need(CALC_ID, v, ("area",), "a total current")
        density = v["current"] / v["area"]
    else:
        density = v["current_density"]
    share = v["efficiency"] / 100.0
    # A/dm² = 0.01 A/cm²; cm/s to µm/min
    rate = v["molar_mass"] * 0.01 * density * share / (v["electrons"] * FARADAY_CONSTANT * v["metal_density"]) * 6e5
    if one_of(CALC_ID, v, ("thickness", "time")) == "thickness":
        thickness = v["thickness"]
        time = thickness / rate
    else:
        time = v["time"]
        thickness = rate * time
    out = {"plating_time": time, "mean_thickness": thickness, "rate": rate, "used_density": density}
    if v["area"] is not None:
        current = density * v["area"]
        out["total_current"] = current
        out["charge"] = current * time / 60.0
        out["metal_mass"] = v["area"] * 100.0 * thickness * 1e-4 * v["metal_density"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electroplating thickness, time and current",
        version="1.0.0",
        summary="Plating time for a thickness, or the thickness after a time, from the current density and the current efficiency, with the current, the charge and the metal used.",
        keywords=(
            "electroplating",
            "Faraday",
            "plating time",
            "current density",
            "plating thickness",
            "电镀",
            "镀层厚度",
            "电镀时间",
            "电流密度",
            "法拉第定律",
        ),
        inputs=(
            Param(
                "molar_mass",
                "Molar mass of the metal, for example 65.38 g/mol for zinc.",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "electrons",
                "Electrons per atom in the bath, for example 2 for zinc.",
                symbol="z",
                hard_min=1.0,
                whole=True,
                hard_max=8,
            ),
            Param(
                "metal_density",
                "Density of the coating.",
                unit="g/cm**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current_density",
                "Current density at the part.",
                unit="A/dm**2",
                symbol="j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current",
                "Total current, in place of the density.",
                unit="A",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area", "Plated area.", unit="dm**2", symbol="A", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "efficiency",
                "Current efficiency.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "thickness",
                "Mean thickness wanted.",
                unit="um",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time",
                "Plating time, to get the thickness.",
                unit="min",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("plating_time", "Plating time.", "min", "t_p"),
            Output("mean_thickness", "Mean thickness.", "um", "s_m"),
            Output("rate", "Growth of the coating.", "um/min", "r"),
            Output("used_density", "Current density.", "A/dm**2", "j_u"),
            Output("total_current", "Current for the area.", "A", "I_t"),
            Output("charge", "Charge for the area.", "A*hour", "Q_e"),
            Output("metal_mass", "Metal deposited on the area.", "g", "m"),
        ),
        formulas=(
            "s = M·j·η·t/(z·F·ρ)",
            "I = j·A, Q_e = I·t",
            "m = M·I·η·t/(z·F)",
        ),
        assumptions=(
            "The current is spread evenly, so the thickness is a mean.",
            "The coating is dense and of one metal.",
        ),
        limitations=(
            "Edges get more and holes less; the thinnest place governs corrosion protection.",
            "The efficiency depends on the bath: near 100 % for acid baths of copper, nickel or zinc, much lower for chromium. Take it from the supplier or a weighed panel.",
            "Not for electroless plating.",
        ),
        sources=(FARADAY,),
        related=(
            "mechanical/Y-8204",
            "mechanical/Y-8206",
            "mechanical/Y-8203",
        ),
        formula=_formula,
    )
)
