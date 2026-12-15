"""mechanical/W-22 — welding time and cost from the deposited weld metal."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._group import Source

WELDING_ECONOMICS = Source(
    title="Standard welding cost estimation from deposition rate, operating factor and deposition efficiency "
    "(for example The Procedure Handbook of Arc Welding, Lincoln Electric, section on welding costs)",
    license_status="method_cited",
    note="Textbook method, restated in our own words. No rate or efficiency tables are reproduced.",
)


def _formula(v, ctx):
    mass = v["deposited_mass"]
    arc_time = mass / v["deposition_rate"]  # h
    total_time = arc_time / v["operating_factor"]
    filler = mass / v["deposition_efficiency"]
    labor_cost = total_time * v["labor_rate"]
    filler_cost = filler * v["filler_price"]
    total = labor_cost + filler_cost
    out = {
        "arc_time": arc_time,
        "total_time": total_time,
        "filler_mass": filler,
        "labor_cost": labor_cost,
        "filler_cost": filler_cost,
    }
    flow, gas_price = v["gas_flow"], v["gas_price"]
    if (flow is None) != (gas_price is None):
        raise CalcError(
            "missing_input",
            "mechanical/W-22 needs gas_flow and gas_price together for the shielding gas cost.",
            hint="Give both, or neither for a process without shielding gas.",
        )
    if flow is not None:
        out["gas_volume"] = flow * 60.0 * arc_time / 1000.0  # m³
        out["gas_cost"] = out["gas_volume"] * gas_price
        total += out["gas_cost"]
    out["total_cost"] = total
    out["cost_per_deposited_mass"] = total / mass
    out["labor_share"] = labor_cost / total if total > 0.0 else 0.0
    return out


_FRACTION = dict(unit="1", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0)

register(
    Calculation(
        id="mechanical/W-22",
        name="Welding time and cost",
        version="1.0.0",
        summary=(
            "Arc time, total working time, filler consumption and cost of a weld from the mass of weld metal to "
            "deposit (mechanical/W-15), the deposition rate of the process, the operating factor (share of the "
            "time the arc burns), and the prices of labour, filler and shielding gas. Shows why labour usually "
            "dominates and why over-welding is expensive: doubling a fillet leg quadruples the weld metal."
        ),
        keywords=(
            "welding cost",
            "welding time",
            "arc time",
            "deposition rate",
            "operating factor",
            "duty cycle",
            "filler consumption",
            "shielding gas",
            "焊接成本",
            "焊接工时",
            "熔敷率",
        ),  # fmt: skip
        inputs=(
            Param(
                "deposited_mass",
                "Mass of weld metal in the joint, from mechanical/W-15.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deposition_rate",
                "Weld metal deposited per hour of arc time. No default: it depends on process, wire or electrode "
                "size and current (about 1 to 2 kg/h for manual stick welding, several kg/h for wire processes).",
                unit="kg/h",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "operating_factor",
                "Share of the working time during which the arc burns. No default: roughly 0.2 to 0.3 for manual "
                "welding, 0.3 to 0.5 for semi-automatic and more for mechanised welding.",
                symbol="OF",
                **_FRACTION,
            ),
            Param(
                "deposition_efficiency",
                "Share of the filler that ends up in the weld. No default: roughly 0.6 for stick electrodes, "
                "0.85 for flux-cored wire and 0.95 for solid wire.",
                symbol="η",
                **_FRACTION,
            ),
            Param(
                "labor_rate",
                "Cost of one hour of welder time including overhead, in any currency.",
                unit="1/h",
                hard_min=0.0,
            ),
            Param(
                "filler_price",
                "Price of the filler per kilogram, in the same currency.",
                unit="1/kg",
                hard_min=0.0,
            ),
            Param(
                "gas_flow",
                "Shielding gas flow while the arc burns. Optional, with gas_price.",
                unit="l/min",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gas_price",
                "Price of the shielding gas per cubic metre. Optional, with gas_flow.",
                unit="1/m**3",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("total_cost", "Labour, filler and gas together, in the currency of the prices.", "1"),
            Output("total_time", "Working time including everything between arcs.", "h"),
            Output("arc_time", "Time the arc burns.", "h"),
            Output("filler_mass", "Filler to buy.", "kg"),
            Output("labor_cost", "Labour and overhead.", "1"),
            Output("filler_cost", "Filler metal.", "1"),
            Output("gas_cost", "Shielding gas (when given).", "1"),
            Output("gas_volume", "Shielding gas used (when given).", "m**3", intermediate=True),
            Output("cost_per_deposited_mass", "total_cost / deposited_mass.", "1/kg"),
            Output("labor_share", "labor_cost / total_cost.", "1"),
        ),
        formulas=(
            "arc time = m / D,   total time = arc time / OF",
            "filler = m / η",
            "cost = total time · labour rate + filler · filler price + gas flow · arc time · gas price",
        ),
        assumptions=(
            "One process with one deposition rate for the whole weld.",
            "The operating factor covers fit-up, slag removal, repositioning and breaks.",
        ),
        limitations=(
            "Electric power, flux, backing, preheating, inspection and repair are not included.",
            "The rates are inputs; typical values vary widely between shops.",
        ),
        sources=(WELDING_ECONOMICS,),
        related=("mechanical/W-15", "mechanical/W-14", "mechanical/W-21"),
        formula=_formula,
    )
)
