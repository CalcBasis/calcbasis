"""mechanical/V-9017 — radiation exchange between two gray surfaces and the radiation coefficient."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p801_bare_pipe_heat_loss import STEFAN_BOLTZMANN

CALC_ID = "mechanical/V-9017"
CONFIGURATIONS = ("parallel_plates", "enclosed_body", "small_body", "view_factor")

THEORY = Source(
    title="Radiation exchange in a two-surface enclosure of diffuse gray surfaces (standard heat transfer theory)",
    license_status="public_domain",
    note="Q = σ·(T_1⁴ − T_2⁴)/[(1 − ε_1)/(ε_1·A_1) + 1/(A_1·F_12) + (1 − ε_2)/(ε_2·A_2)], the surface and space "
    "resistances in series. Special cases: large parallel plates (F_12 = 1, A_1 = A_2), a convex body enclosed "
    "by a second surface, such as concentric cylinders or spheres (F_12 = 1), and a small body in large "
    "surroundings (A_1/A_2 → 0), where Q = σ·ε_1·A_1·(T_1⁴ − T_2⁴). Found in every heat transfer text, e.g. "
    "Incropera and DeWitt, Fundamentals of Heat and Mass Transfer, chapter 13. The small-body case was checked "
    "on 2026-12-17 against the documented example of the open-source ht library (q_rad: 816.782 W/m² for "
    "ε = 0.85, 400 K and 305 K). The Stefan-Boltzmann constant 5.670374419·10⁻⁸ W/(m²·K⁴) is exact in the SI "
    "of 2019.",
    url="https://ht.readthedocs.io/en/release/ht.radiation.html",
)


def _need(v, name: str, configuration: str) -> float:
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: configuration {configuration} needs {name}.",
            hint="small_body needs only emissivity_1 and area_1; parallel_plates also emissivity_2; "
            "enclosed_body also area_2; view_factor also view_factor.",
        )
    return v[name]


def _formula(v, ctx):
    configuration = v["configuration"]
    t1, t2 = v["surface_1_temperature"] + 273.15, v["surface_2_temperature"] + 273.15
    e1, a1 = v["emissivity_1"], v["area_1"]
    if configuration == "small_body":
        resistance = 1.0 / e1  # times 1/A_1
    else:
        e2 = _need(v, "emissivity_2", configuration)
        if configuration == "parallel_plates":
            ratio, factor = 1.0, 1.0
        else:
            a2 = _need(v, "area_2", configuration)
            ratio = a1 / a2
            factor = 1.0 if configuration == "enclosed_body" else _need(v, "view_factor", configuration)
            if configuration == "enclosed_body" and ratio > 1.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the enclosing surface 2 ({a2:g} m²) is smaller than the enclosed surface 1 "
                    f"({a1:g} m²).",
                    hint="Surface 1 is the inner, convex body; surface 2 encloses it.",
                )
            if factor * ratio > 1.0 + 1e-12:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: F_12 = {factor:g} with A_1/A_2 = {ratio:g} gives F_21 = {factor * ratio:.4g}, "
                    "above 1.",
                    hint="Reciprocity: A_1·F_12 = A_2·F_21, and no view factor exceeds 1.",
                )
        resistance = (1.0 - e1) / e1 + 1.0 / factor + (1.0 - e2) / e2 * ratio
    exchange = 1.0 / resistance
    flux = STEFAN_BOLTZMANN * exchange * (t1**4 - t2**4)
    coefficient = STEFAN_BOLTZMANN * exchange * (t1 * t1 + t2 * t2) * (t1 + t2)
    if configuration == "small_body" and v["area_2"] is not None and a1 / v["area_2"] > 0.1:
        ctx.warn(
            "surroundings_not_large",
            f"A_1/A_2 = {a1 / v['area_2']:.3g}: the surroundings are not large against the body; use "
            "enclosed_body with the emissivity of the surroundings.",
        )
    return {
        "heat_flow": flux * a1,
        "heat_flux": flux,
        "radiation_coefficient": coefficient,
        "exchange_factor": exchange,
    }


def _emissivity(name: str, text: str, symbol: str, required: bool) -> Param:
    return Param(
        name,
        text,
        unit="1",
        symbol=symbol,
        required=required,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
    )


def _area(name: str, text: str, symbol: str, required: bool) -> Param:
    return Param(name, text, unit="m**2", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Radiation exchange between two gray surfaces and the radiation coefficient",
        version="1.0.0",
        summary=(
            "Net radiant heat flow between two diffuse gray surfaces: large parallel plates, a body enclosed "
            "by a second surface (concentric cylinders or spheres), a small body in large surroundings, or "
            "any two-surface enclosure with a given view factor; with the equivalent radiation coefficient."
        ),
        keywords=(
            "radiation heat transfer",
            "gray surfaces",
            "emissivity",
            "Stefan-Boltzmann",
            "radiation coefficient",
            "view factor",
            "radiation shield",
            "concentric cylinders radiation",
            "辐射换热",
            "灰体",
            "发射率",
            "黑度",
            "辐射换热系数",
            "角系数",
        ),
        inputs=(
            Param(
                "configuration",
                "parallel_plates (large against their distance), enclosed_body (surface 1 convex, fully "
                "enclosed by surface 2), small_body (surface 1 in large surroundings) or view_factor (two "
                "surfaces forming an enclosure, with F_12 given).",
                kind="choice",
                choices=CONFIGURATIONS,
            ),
            Param("surface_1_temperature", "Temperature of surface 1.", unit="degC", symbol="T_1", hard_min=-273.15),
            Param(
                "surface_2_temperature",
                "Temperature of surface 2 or of the surroundings.",
                unit="degC",
                symbol="T_2",
                hard_min=-273.15,
            ),
            _emissivity(
                "emissivity_1",
                "Emissivity of surface 1 at its temperature. No default: it ranges from about 0.05 for polished "
                "metal to 0.9 and more for paint, oxidised steel and most non-metals.",
                "ε_1",
                True,
            ),
            _area("area_1", "Area of surface 1; the heat flux and the coefficient refer to it.", "A_1", True),
            _emissivity("emissivity_2", "Emissivity of surface 2 (not used for small_body).", "ε_2", False),
            _area("area_2", "Area of surface 2 (enclosed_body and view_factor).", "A_2", False),
            Param(
                "view_factor",
                "Fraction of the radiation leaving surface 1 that reaches surface 2 (view_factor only).",
                unit="1",
                symbol="F_12",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("heat_flow", "Net radiant heat flow from surface 1 to surface 2.", "W", "Q"),
            Output("heat_flux", "Heat flow per area of surface 1.", "W/m**2", "q"),
            Output(
                "radiation_coefficient",
                "Coefficient that gives the same flux with the temperature difference, q/(T_1 − T_2).",
                "W/(m**2*K)",
                "h_r",
            ),
            Output("exchange_factor", "q over the black-body flux difference σ·(T_1⁴ − T_2⁴).", "1", "ℱ"),
        ),
        formulas=(
            "Q = A_1·ℱ·σ·(T_1⁴ − T_2⁴), T in K",
            "1/ℱ = (1 − ε_1)/ε_1 + 1/F_12 + (A_1/A_2)·(1 − ε_2)/ε_2",
            "parallel plates: F_12 = 1, A_1 = A_2; enclosed body: F_12 = 1; small body: ℱ = ε_1",
            "h_r = ℱ·σ·(T_1² + T_2²)·(T_1 + T_2)",
        ),
        assumptions=(
            "Diffuse gray opaque surfaces, each at one temperature, forming an enclosure by themselves; the "
            "gas between them does not absorb or emit.",
            "For view_factor, any opening or third surface is not part of the balance.",
        ),
        limitations=(
            "No gas radiation (flue gas, steam, carbon dioxide at high temperature), no specular or "
            "wavelength-selective surfaces such as solar absorbers, no enclosures of three or more surfaces.",
            "Emissivities change with temperature and surface condition; the result is no better than they are.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-9016", "mechanical/P-801", "mechanical/P-802"),
        formula=_formula,
    )
)
