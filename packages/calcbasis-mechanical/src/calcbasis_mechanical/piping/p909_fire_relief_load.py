"""mechanical/P-909 — fire case heat input and relief load for a vessel holding liquid (API 521 form)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-909"

API_521 = Source(
    title="API Standard 521, Pressure-relieving and Depressuring Systems: heat absorbed by wetted surface in an "
    "open pool fire",
    license_status="method_cited",
    note="Q = C·F·A_w^0.82 with Q in W and A_w in m²: C = 43,200 with adequate drainage and prompt firefighting, "
    "70,900 without. These are the SI forms of 21,000 and 34,500 in Btu/h and ft². The exponent, the 43.2 kW "
    "constant and the 7.6 m height rule were checked against a public IChemE symposium paper that quotes API "
    "521 (it rounds the second constant to 71.0 kW); the standard itself was not read, and the US constants are "
    "from memory, consistent with the SI ones by unit conversion.",
    url="https://www.icheme.org/media/10037/xvii-paper-22.pdf",
)

HEAT_CONSTANTS = {"adequate": 43200.0, "inadequate": 70900.0}  # W/m^1.64


def _formula(v, ctx):
    heat = HEAT_CONSTANTS[v["drainage_and_firefighting"]] * v["environment_factor"] * v["wetted_area"] ** 0.82
    out = {"heat_input": heat / 1e3, "heat_flux": heat / v["wetted_area"] / 1e3}
    if v["latent_heat"] is not None:
        out["relief_rate"] = heat / (v["latent_heat"] * 1e3) * 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fire case relief load for a liquid-filled vessel",
        version="1.0.0",
        summary=(
            "Heat absorbed from an open pool fire by the wetted surface of a vessel, with the API 521 "
            "expression Q = C·F·A_w^0.82, and the vapour relief rate that follows from the latent heat of the "
            "liquid at relieving conditions."
        ),
        keywords=(
            "fire case relief",
            "external fire PSV",
            "wetted area heat input",
            "API 521 fire",
            "pool fire relief load",
            "火灾工况泄放量",
            "外部火灾",
            "湿润面积",
        ),
        inputs=(
            Param(
                "wetted_area",
                "Surface of the vessel wetted by liquid inside and exposed to the fire. By the usual rule only "
                "the surface up to 7.6 m (25 ft) above grade, or above any surface that can hold a pool fire, "
                "counts.",
                unit="m**2",
                symbol="A_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drainage_and_firefighting",
                "'adequate' when drainage carries spilled liquid away from the vessel and firefighting is "
                "prompt; 'inadequate' otherwise. No default.",
                kind="choice",
                choices=tuple(HEAT_CONSTANTS),
            ),
            Param(
                "environment_factor",
                "Environment factor F: 1 for a bare vessel, lower for fireproof insulation that stays in place "
                "in a fire, earth cover or underground installation. Take credit only as the standard and the "
                "project rules allow.",
                symbol="F",
                default=1.0,
                default_reason="bare vessel; water sprays and ordinary insulation get no credit",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "latent_heat",
                "Latent heat of vaporisation of the liquid at relieving pressure. Optional: with it the vapour "
                "relief rate is returned.",
                unit="kJ/kg",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=50.0,
                range_reason="a latent heat below about 115 kJ/kg (50 Btu/lb) means the fluid is near its "
                "critical point, where this method is not reliable.",
            ),
        ),
        outputs=(
            Output("heat_input", "Heat absorbed by the wetted surface.", "kW", "Q"),
            Output("relief_rate", "Vapour generated, the relieving rate for the fire case.", "kg/h", "W"),
            Output("heat_flux", "Average heat flux on the wetted surface.", "kW/m**2", "q", intermediate=True),
        ),
        formulas=(
            "Q = C·F·A_w^0.82;  C = 43,200 (adequate drainage and firefighting) or 70,900 W/m^1.64",
            "W = Q/λ",
        ),
        assumptions=(
            "Open pool fire under a vessel that contains liquid; all absorbed heat boils liquid at the relieving "
            "pressure.",
            "The latent heat is that of the liquid at relieving conditions, which is lower than at atmospheric "
            "pressure.",
        ),
        limitations=(
            "Does not calculate the wetted area from the vessel geometry and level.",
            "Not for vessels holding only gas (unwetted wall), for jet fires, or for fluids near the critical "
            "point; those need the other methods of the standard.",
            "A relief valve does not protect a wall that overheats above the liquid level; depressuring and "
            "fireproofing address that.",
            "The relief rate feeds P-901; multicomponent liquids need the latent heat along the boiling path.",
        ),
        sources=(API_521,),
        related=("mechanical/P-901", "mechanical/P-905"),
        formula=_formula,
    )
)
