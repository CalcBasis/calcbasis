"""mechanical/N-2303 — energy from equivalent full load hours."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-2303"


def _formula(v, ctx):
    rows = v["profile"] or ()
    given = v["full_load_hours"]
    if rows and given is not None:
        raise scope_error(CALC_ID, "the hours are given twice.", "Give full_load_hours or a profile, not both.")
    if not rows and given is None:
        raise missing(CALC_ID, "the hours are not given.", "Give full_load_hours or a profile.")
    if rows:
        hours = sum(r["load_share"] * r["hours"] for r in rows)
        running = sum(r["hours"] for r in rows)
    else:
        hours = running = given
    if hours > 8760.0:
        raise scope_error(CALC_ID, "the hours are above the 8760 hours of a year.", "Check the profile.")
    if running > 8760.0:
        raise scope_error(CALC_ID, "the profile holds more than a year.", "Its hours must add up to 8760 at most.")
    delivered = v["design_load"] * hours
    energy = delivered / v["efficiency"]
    aux = v["auxiliary_power"] * running
    standby = v["standby_power"] * 8760.0
    total = energy + aux + standby
    if hours < 100.0:
        ctx.warn("few_hours", "Under 100 equivalent hours a year. Check the figure; such a plant hardly ever runs.")
    out = {
        "hours": hours,
        "delivered": delivered,
        "energy": energy,
        "auxiliary_energy": aux,
        "standby_energy": standby,
        "total_energy": total,
        "load_factor": hours / 8760.0,
        "profile_hours": running,
    }
    if v["price"] is not None:
        out["cost"] = v["price"] * total
    if v["floor_area"] is not None:
        out["intensity"] = total / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Yearly energy from equivalent full load hours",
        version="1.0.0",
        summary=(
            "Yearly heat or cold a plant delivers and the energy it uses, from the design load and the equivalent "
            "full load hours, which may also be worked out from a profile of part loads and their hours."
        ),
        keywords=(
            "equivalent full load hours",
            "EFLH",
            "annual energy estimate",
            "full load hours method",
            "part load profile",
            "seasonal energy use",
            "当量满负荷小时数",
            "全负荷运行小时数",
            "年能耗估算",
            "部分负荷",
            "运行小时数",
        ),
        inputs=(
            Param(
                "design_load",
                "Load of the plant at the design point.",
                unit="kW",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_load_hours",
                "Equivalent full load hours in the year. Give this or the profile.",
                unit="h",
                symbol="h_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "profile",
                "Part loads over the year and the hours at each of them. The hours follow from them.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param(
                        "load_share", "Load at this step over the design load.", symbol="f", hard_min=0.0, hard_max=1.0
                    ),
                    Param("hours", "Hours a year at this load.", unit="h", symbol="h_i", hard_min=0.0),
                ),
            ),
            Param(
                "efficiency",
                "Efficiency of the plant, or its coefficient of performance or energy efficiency ratio, as delivered over used. 0.9 for a boiler, 3.5 for a chiller.",
                symbol="η",
                hard_min=0.05,
                hard_max=20.0,
                default=1.0,
                default_reason="the energy delivered is wanted, not the energy used",
            ),
            Param(
                "auxiliary_power",
                "Power of the pumps, fans and controls that run with the plant.",
                unit="kW",
                symbol="P_a",
                hard_min=0.0,
                default=0.0,
                default_reason="the auxiliaries are left out",
            ),
            Param(
                "standby_power",
                "Power the plant takes the whole year round, in or out of the season.",
                unit="kW",
                symbol="P_s",
                hard_min=0.0,
                default=0.0,
                default_reason="nothing stands by",
            ),
            Param(
                "price",
                "Price of the energy the plant uses, for the cost.",
                unit="1/(kW*h)",
                symbol="c",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "floor_area",
                "Floor area served, for the energy per m².",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("hours", "Equivalent full load hours used.", "h", "h"),
            Output("delivered", "Heat or cold delivered in the year.", "kW*h", "E_d"),
            Output("energy", "Energy the plant uses in the year.", "kW*h", "E"),
            Output("auxiliary_energy", "Energy of the auxiliaries.", "kW*h", "E_a"),
            Output("standby_energy", "Energy of the standby.", "kW*h", "E_s"),
            Output("total_energy", "Energy in all.", "kW*h", "E_t"),
            Output("load_factor", "Equivalent full load hours over the 8760 hours of a year.", "1", "LF"),
            Output("cost", "Cost of the energy in all.", "1", "K"),
            Output("intensity", "Energy in all per m² of floor.", "kW*h/m**2", "e"),
            Output("profile_hours", "Hours that the profile holds in all.", "h", "Σh"),
        ),
        formulas=(
            "h = Σ f_i·h_i, when a profile is given",
            "E_d = Q_d·h",
            "E = E_d/η",
            "E_a = P_a·Σh_i, or P_a·h when no profile is given",
            "E_t = E + E_a + P_s·8760 h",
            "LF = h/8760 h",
        ),
        assumptions=(
            (
                "The equivalent full load hours already hold the weather, the way the building is used and how long "
                "the season lasts."
            ),
            "The efficiency is one seasonal figure. It does not change with the part load.",
            (
                "The auxiliaries run as long as the plant runs: over all the hours of the profile, or over the "
                "equivalent hours when there is no profile."
            ),
        ),
        limitations=(
            (
                "The method says nothing about when the energy is used. It cannot show a peak, a demand charge or a "
                "tariff that changes over the day."
            ),
            (
                "A single seasonal efficiency hides that most plant is less efficient at part load, and that a "
                "chiller is often more efficient. Where the part load matters, use mechanical/N-8206 with its bins."
            ),
            (
                "The equivalent full load hours are a local figure. Taking them from another climate or another kind "
                "of building is the largest error of the method."
            ),
            (
                "With a profile, the hours of the auxiliaries are all the hours in it, so a profile that holds hours "
                "at a load of zero makes the auxiliaries run then too."
            ),
        ),
        sources=(
            own(
                "Equivalent full load hours",
                "The definition itself: the energy over the year divided by the load at the design point. With a profile the hours follow from the sum of the part loads times their hours. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-1007",
            "mechanical/N-8206",
            "mechanical/N-8211",
            "mechanical/N-2109",
        ),
        formula=_formula,
    )
)
