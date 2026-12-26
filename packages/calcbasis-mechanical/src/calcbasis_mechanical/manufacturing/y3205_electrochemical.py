"""mechanical/Y-3205 — electrochemical machining: removal rate, feed and gap."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_ECM, need, one_of, scope_error

CALC_ID = "mechanical/Y-3205"


FARADAY = 96485.33212  # C/mol
ELECTRIC = ("voltage", "overvoltage", "resistivity")


def _formula(v, ctx):
    rows = v["elements"]
    total = sum(row["mass_share"] for row in rows)
    if abs(total - 1.0) > 0.01:
        raise scope_error(CALC_ID, f"the mass shares add up to {total:.4g}, not to 1.", "Check the shares.")
    equivalent = total / sum(row["mass_share"] * row["valency"] / row["atomic_mass"] for row in rows)
    # mm³/min per ampere: g/mol / (C/mol) = g/s/A; density in kg/m³ = 1e-6 g/mm³
    per_ampere = 60.0 * v["current_efficiency"] * equivalent / FARADAY / (v["density"] * 1.0e-6)
    if one_of(CALC_ID, v, ("current", "removal_rate")) == "current":
        current = v["current"]
    else:
        current = v["removal_rate"] / per_ampere
    rate = current * per_ampere
    out = {
        "current": current,
        "removal_rate": rate,
        "mass_rate": rate * v["density"] * 1.0e-6,
        "equivalent_mass": equivalent,
    }
    if v["area"] is not None:
        out["feed_rate"] = rate / v["area"]
        out["current_density"] = current / v["area"]
    if any(v[x] is not None for x in ELECTRIC):
        need(CALC_ID, v, ("area", *ELECTRIC), "the gap")
        if v["voltage"] <= v["overvoltage"]:
            raise scope_error(CALC_ID, "the voltage does not cover the overvoltage.", "Raise the voltage.")
        out["gap"] = (v["voltage"] - v["overvoltage"]) / (v["resistivity"] * out["current_density"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrochemical machining: removal rate, feed and gap",
        version="1.0.0",
        summary="Metal dissolved by a current from Faraday's law for pure metals and alloys, or the current for a rate, with feed rate, current density and the steady gap at the voltage.",
        keywords=(
            "electrochemical machining",
            "ECM",
            "Faraday's law",
            "anodic dissolution",
            "电解加工",
            "法拉第定律",
            "阳极溶解",
            "平衡间隙",
        ),
        inputs=(
            Param(
                "elements",
                "Elements of the metal.",
                kind="table",
                fields=(
                    Param(
                        "mass_share",
                        "Share of the mass.",
                        symbol="w",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param(
                        "atomic_mass", "Atomic mass.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "valency",
                        "Electrons that each atom gives off.",
                        symbol="n_e",
                        hard_min=1.0,
                        whole=True,
                        hard_max=8.0,
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "current",
                "Current. Give this or removal_rate.",
                unit="A",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_rate",
                "Volume to dissolve per minute. Give this or current.",
                unit="mm**3/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "current_efficiency",
                "Share of the current that dissolves metal.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no side reactions",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "area",
                "Area of the tool face, for feed rate and gap.",
                unit="mm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage",
                "Voltage between tool and work.",
                unit="V",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overvoltage", "Voltage lost at both electrodes.", unit="V", symbol="ΔU", required=False, hard_min=0.0
            ),
            Param(
                "resistivity",
                "Resistivity of the electrolyte.",
                unit="ohm*mm",
                symbol="ρ_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("current", "Current.", "A", "I"),
            Output("removal_rate", "Volume dissolved per minute.", "mm**3/min", "Q"),
            Output("mass_rate", "Mass dissolved per minute.", "g/min", "m"),
            Output("equivalent_mass", "Mass per mole of electrons.", "g/mol", "E"),
            Output("feed_rate", "Feed rate that keeps the gap.", "mm/min", "v_f"),
            Output("current_density", "Current per area.", "A/mm**2", "J"),
            Output("gap", "Gap that settles at this voltage and feed.", "mm", "s"),
        ),
        formulas=(
            "1/E = Σ w·n_e/M",
            "Q = η·I·E/(F·ρ), F = 96485 C/mol",
            "v_f = Q/A, J = I/A",
            "s = (U − ΔU)/(ρ_e·J)",
        ),
        assumptions=(
            "Every element dissolves at the valency given and in the share of its mass.",
            "The gap is even and filled with electrolyte of one resistivity.",
        ),
        limitations=(
            "The valency can change with voltage and electrolyte; iron dissolves with 2 or 3 electrons.",
            "Heating and gas bubbles change the resistivity along the gap.",
            "The flow of electrolyte is not calculated.",
        ),
        sources=(NPTEL_ECM,),
        related=(
            "mechanical/Y-3201",
            "mechanical/Y-1003",
        ),
        formula=_formula,
    )
)
