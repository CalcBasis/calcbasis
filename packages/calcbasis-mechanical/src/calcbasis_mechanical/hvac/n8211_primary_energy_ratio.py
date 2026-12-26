"""mechanical/N-8211 — primary energy ratio of a plant."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8211"


def _formula(v, ctx):
    rows = v["carriers"]
    site = sum(r["energy"] for r in rows)
    if site <= 0.0:
        raise scope_error(CALC_ID, "the plant uses no energy.", "Give the energy of the carriers.")
    primary = sum(r["energy"] * r["primary_factor"] for r in rows)
    useful = v["useful_energy"]
    out = {
        "primary_energy": primary,
        "primary_ratio": useful / primary,
        "site_ratio": useful / site,
        "site_energy": site,
        "largest_share": max(r["energy"] * r["primary_factor"] for r in rows) / primary,
    }
    emissions = sum(r["energy"] * r["emission_factor"] for r in rows)
    out["emissions"] = emissions
    out["specific_emissions"] = emissions / useful
    if v["reference_primary"] is not None:
        out["saving"] = v["reference_primary"] - primary
        out["saving_share"] = out["saving"] / v["reference_primary"]
    if v["energy_price"] is not None:
        out["cost"] = site * v["energy_price"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Primary energy ratio of a heating or cooling plant, and the comparison with another",
        version="1.0.0",
        summary=(
            "Primary energy that a heating or cooling plant uses over a year, counted over its carriers with "
            "their factors, the primary energy ratio that comes out, the emissions that go with it and the "
            "comparison with a plant that is used as the reference."
        ),
        keywords=(
            "primary energy ratio",
            "PER",
            "source energy",
            "site to source factor",
            "plant comparison",
            "carbon emissions of a plant",
            "energy carrier factor",
            "一次能源利用率",
            "一次能源消耗",
            "冷热源方案比较",
            "发电效率",
            "碳排放",
            "能源折算系数",
        ),
        inputs=(
            Param(
                "useful_energy",
                "Useful heating or cooling that the plant delivers over the period.",
                unit="kW*h",
                symbol="Q_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carriers",
                "Energy carriers that the plant uses over the period.",
                kind="table",
                min_rows=1,
                max_rows=12,
                fields=(
                    Param("energy", "Energy of this carrier, at the meter.", unit="kW*h", symbol="E_i", hard_min=0.0),
                    Param(
                        "primary_factor",
                        "Primary energy per unit of this carrier at the meter.",
                        symbol="f_i",
                        hard_min=0.1,
                        hard_max=10.0,
                    ),
                    Param(
                        "emission_factor",
                        "Emissions per kW·h of this carrier, in kg of carbon dioxide.",
                        unit="kg/(kW*h)",
                        symbol="e_i",
                        hard_min=0.0,
                        hard_max=2.0,
                    ),
                ),
            ),
            Param(
                "reference_primary",
                "Primary energy of the plant that serves as the reference, for the comparison.",
                unit="kW*h",
                symbol="E_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "energy_price",
                "Price per kW·h at the meter, the same for all carriers, for the cost.",
                unit="1/(kW*h)",
                symbol="c_e",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("primary_energy", "Primary energy over the period.", "kW*h", "E_p"),
            Output("primary_ratio", "Useful energy over the primary energy.", "1", "PER"),
            Output("site_ratio", "Useful energy over the energy at the meter.", "1", "η_s"),
            Output("site_energy", "Energy at the meter, over all carriers.", "kW*h", "E_s"),
            Output("emissions", "Emissions over the period.", "kg", "m_c"),
            Output("specific_emissions", "Emissions per kW·h of useful energy.", "kg/(kW*h)", "e_u"),
            Output("saving", "Primary energy saved against the reference.", "kW*h", "E_sv"),
            Output("saving_share", "Share saved against the reference.", "1", "s_sv"),
            Output("largest_share", "Share of the carrier that uses the most primary energy.", "1", "s_1"),
            Output("cost", "Cost of the energy over the period.", "1", "C_e"),
        ),
        formulas=(
            "E_s = Σ E_i, E_p = Σ f_i·E_i",
            "PER = Q_u/E_p, η_s = Q_u/E_s",
            "m_c = Σ e_i·E_i, e_u = m_c/Q_u",
            "E_sv = E_ref − E_p, s_sv = E_sv/E_ref",
        ),
        assumptions=(
            (
                "The factors hold over the whole period, so the efficiency of the power plants and the losses of the "
                "network do not change."
            ),
            "The useful energy is the same in the plants that are compared, so only the energy they use differs.",
            (
                "Electricity that the plant itself makes has to be given as a carrier with a negative sign, which the "
                "calculation does not allow; subtract it from the carrier that it replaces instead."
            ),
        ),
        limitations=(
            (
                "The factor of electricity decides nearly everything in the comparison of a heat pump with a boiler. "
                "It differs from country to country and from year to year, and it falls as more power comes from the "
                "wind and the sun. Name the year and the source of the factors you use."
            ),
            (
                "A plant that burns fuel on site has a factor near 1 for that fuel; district heat has a factor that "
                "its supplier gives."
            ),
            (
                "The primary energy ratio of a cooling plant and of a heating plant cannot be compared with each "
                "other, because the useful energy means something else."
            ),
            "Every carrier needs an emission factor. Where a carrier really causes none, give 0.",
            (
                "The cost uses one price for all carriers. Where they differ, work the cost out outside this "
                "calculation."
            ),
        ),
        sources=(
            own(
                "Definition of the primary energy ratio",
                "Useful energy over the sum of the energy of every carrier multiplied by its primary energy factor.",
            ),
        ),
        related=(
            "mechanical/N-8205",
            "mechanical/N-8206",
            "mechanical/N-8210",
        ),
        formula=_formula,
    )
)
