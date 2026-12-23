"""mechanical/G-7656 — fatigue crack growth by the Paris law, after the FHWA fatigue and fracture manual, 3.4 and 3.5."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7656"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_EDGE = 1.12


def _formula(v, ctx):
    center = v["crack_position"] == "center"
    shape = v["local_factor"] * (1.0 if center else _EDGE)
    part = 2.0 if center else 1.0
    start = v["initial_crack"] / part
    out = {}
    swing = v["stress_range"]
    if v["spectrum"]:
        total = sum(row["share"] for row in v["spectrum"])
        swing = (sum(row["share"] * row["range"] ** 3 for row in v["spectrum"]) / total) ** (1.0 / 3.0)
    if swing is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stress range is missing. No result is returned.",
            hint="Enter stress_range, or a spectrum with the share of cycles at each range.",
        )
    out["effective_range"] = swing
    end = v["final_crack"] / part if v["final_crack"] is not None else None
    toughness, peak = v["toughness"], v["peak_stress"]
    if toughness is not None and peak is not None:
        critical = (toughness / (shape * peak)) ** 2 / pi * 1000.0
        out["critical_crack"] = critical * part
        end = critical if end is None else min(end, critical)
    if end is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the final crack is unknown. No result is returned.",
            hint="Enter final_crack, or toughness together with peak_stress.",
        )
    if end <= start:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the first crack is already as long as the final crack. No result is returned.",
            hint="Check the crack lengths, the toughness and the peak stress.",
        )
    # growth per cycle in mm: C ΔK³ = speed · a^1.5, with a in mm
    speed = v["growth_constant"] * 1e-9 * (shape * swing) ** 3 * (pi / 1000.0) ** 1.5
    cycles = 2.0 / speed * (1.0 / sqrt(start) - 1.0 / sqrt(end))
    out["cycles"] = cycles
    out["final_length"] = end * part
    out["intensity_range"] = shape * swing * sqrt(pi * start / 1000.0)
    out["category_constant"] = cycles * swing**3
    daily = v["cycles_per_day"]
    if daily is not None:
        out["life"] = cycles / daily / 365.0
        interval = v["interval"]
        if interval is not None:
            done = interval * daily * 365.0
            if done < cycles:
                out["crack_after_interval"] = part / (1.0 / sqrt(start) - speed * done / 2.0) ** 2
            else:
                ctx.warn("interval_too_long", "The crack reaches its final length before the interval ends.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue crack growth life of a steel plate (Paris law)",
        version="1.0.0",
        summary="Number of cycles and years until a crack grows from a first to a final or critical length, with a constant stress range or a stress spectrum.",
        keywords=(
            "Paris law crack growth life steel",
            "fatigue crack propagation cycles initial to critical crack",
            "effective stress range Miner cube root spectrum",
            "crack length after inspection interval",
            "疲劳裂纹扩展 寿命 Paris 公式",
            "裂纹扩展 循环次数 钢板",
            "检查间隔 裂纹长度",
        ),
        inputs=(
            Param("initial_crack", "Visible length of the first crack.", unit="mm", symbol="c_i", **_POS),
            Param(
                "crack_position",
                "'center' for a crack through a wide plate away from its edges, 'edge' for a crack that starts at an edge.",
                kind="choice",
                choices=("center", "edge"),
                default="center",
                default_reason="Case of the manual's examples.",
            ),
            Param(
                "local_factor",
                "Factor W for local stress from the joint shape and for residual stress.",
                unit="1",
                symbol="W",
                default=1.0,
                default_reason="Plain plate without a stress raiser.",
                **_POS,
            ),
            Param("final_crack", "Final length of the crack.", unit="mm", symbol="c_f", required=False, **_POS),
            Param(
                "stress_range",
                "Constant stress range across the crack.",
                unit="MPa",
                symbol="σ_r",
                required=False,
                **_POS,
            ),
            Param(
                "spectrum",
                "Stress spectrum, used in place of the constant range.",
                kind="table",
                symbol="σ_r,i",
                fields=(
                    Param("range", "Stress range.", unit="MPa", symbol="σ_r,i", **_POS),
                    Param("share", "Share of the cycles, or their number.", unit="1", symbol="γ_i", **_POS),
                ),
                min_rows=0,
                max_rows=40,
                required=False,
            ),
            Param(
                "toughness",
                "Fracture toughness of the steel, for the critical crack.",
                unit="MPa*m^0.5",
                symbol="K_c",
                required=False,
                **_POS,
            ),
            Param(
                "peak_stress",
                "Largest tensile stress, for the critical crack.",
                unit="MPa",
                symbol="σ_max",
                required=False,
                **_POS,
            ),
            Param(
                "growth_constant",
                "Crack growth constant C, in 10⁻⁹ mm per cycle for ΔK in MPa·√m with the exponent 3.",
                unit="1",
                symbol="C",
                default=6.892,
                default_reason="Structural steel: 3.6·10⁻¹⁰ in inch and ksi units.",
                **_POS,
            ),
            Param("cycles_per_day", "Stress cycles per day.", unit="1", symbol="n_d", required=False, **_POS),
            Param(
                "interval", "Time until the next inspection, in years.", unit="1", symbol="t_i", required=False, **_POS
            ),
        ),
        outputs=(
            Output("cycles", "Cycles until the final length.", "1", "N"),
            Output("life", "Years until the final length.", "1", "Y"),
            Output("final_length", "Final length used, at most the critical length.", "mm", "c_f"),
            Output("critical_crack", "Critical length from the toughness.", "mm", "c_cr"),
            Output("crack_after_interval", "Length of the crack at the next inspection.", "mm", "c_t"),
            Output("effective_range", "Effective stress range.", "MPa", "σ_re", intermediate=True),
            Output(
                "intensity_range",
                "Range of the stress intensity at the first length.",
                "MPa*m^0.5",
                "K_r",
                intermediate=True,
            ),
            Output(
                "category_constant",
                "Cycles times the cube of the stress range, to compare with the constant of a detail category.",
                "MPa^3",
                "A",
                intermediate=True,
            ),
        ),
        formulas=(
            "K_r = W·Y·σ_re·√(π·a); da/dN = C·K_r³",
            "a = c/2 and Y = 1 (center); a = c and Y = 1.12 (edge)",
            "N = 2/(C·σ_re³·(W·Y)³·π^1.5)·(1/√a_i − 1/√a_f)",
            "σ_re = (Σ γ_i·σ_r,i³/Σ γ_i)^(1/3)",
            "a_cr = (K_c/(W·Y·σ_max))²/π",
            "Y = N/(365·n_d)",
        ),
        assumptions=(
            "Linear elastic fracture mechanics. The plate is much wider than the crack, and the factors stay constant while the crack grows.",
        ),
        limitations=(
            "The growth threshold is left out, so small stress ranges give a life that is too short.",
            "Faster growth near the fracture toughness is not included.",
            "The shape factor of an edge crack holds for a short crack in a wide plate.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "fatigue_fracture",
                "3.4 and 3.5",
                "Equations 3.4-1 to 3.4-8 and 3.5-1 to 3.5-5. The integral is solved for constant factors.",
            ),
        ),
        related=(
            "mechanical/G-7655",
            "mechanical/G-7657",
            "mechanical/G-7195",
        ),
        formula=_formula,
    )
)
