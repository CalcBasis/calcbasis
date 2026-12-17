"""mechanical/V-9305 — critical heat flux of pool boiling: plate, single tube, reduced-pressure, tube bundle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9305"
G = 9.80665
METHODS = ("zuber", "horizontal_tube", "mostinski")

ZUBER = Source(
    title="Zuber, N., On the stability of boiling heat transfer, Transactions of the ASME 80 (1958), 711-720; "
    "Lienhard, J. H., and Dhir, V. K., Extended hydrodynamic theory of the peak and minimum pool boiling "
    "heat fluxes, NASA CR-2270 (1973)",
    license_status="method_cited",
    note="q_max = K·h_fg·√ρ_v·[σ·g·(ρ_l − ρ_v)]^(1/4). Zuber derived K = π/24 = 0.131; Lienhard and Dhir "
    "found 0.149 for a large flat plate; 0.18 (Rohsenow, Kutateladze 0.16) is also used. For a horizontal "
    "cylinder of radius R, with R' = R·√(g·(ρ_l − ρ_v)/σ): K = 0.118 for R' above 1.17 and "
    "K = 0.123·R'^(−1/4) for R' from 0.12 to 1.17 (Sun and Lienhard, as given by Serth, Process Heat "
    "Transfer). The papers were not read. The plate formula and the large-cylinder constant are as coded in "
    "the open-source ht library (C. Bell), whose examples (444 307 W/m² with K = 0.149; 351 867 W/m² for a "
    "12.7 mm tube) are reproduced as verification cases; for small cylinders ht's code has 0.125 where its "
    "own documentation and this calculation have 0.123.",
)
MOSTINSKI = Source(
    title="Mostinski, I. L., Teploenergetika 4 (1963), 66, in the form of the Heat Exchanger Design Handbook "
    "(Schlünder, ed., Hemisphere, 1987)",
    license_status="method_cited",
    note="q_max = 367·P_c·P_r^0.35·(1 − P_r)^0.9 in W/m² with P_c in kPa: an estimate from the pressure alone. "
    "Neither was read; the equation is as coded in ht, whose example (310.3 kPa, P_c = 2550 kPa: "
    "398 406 W/m²) is reproduced as a verification case.",
)
PALEN = Source(
    title="Palen, J. W., and Small, W. M., A new way to design kettle and internal reboilers, Hydrocarbon "
    "Processing 43(11) (1964), 199-208; as given in the Heat Exchanger Design Handbook and by Serth",
    license_status="method_cited",
    note="The critical heat flux of a horizontal bundle, based on the tube surface, is the single-tube value "
    "times φ_b = 3.1·ψ_b, not above 1, with ψ_b = D_b/(N·D_o), the ratio of the bundle envelope surface "
    "π·D_b·L to the tube surface N·π·D_o·L: vapour from the lower tubes blankets the upper ones in large "
    "bundles. Written from memory; no source for it was read.",
)


def kutateladze_group(latent, rho_l, rho_v, sigma):
    return latent * math.sqrt(rho_v) * (sigma * G * (rho_l - rho_v)) ** 0.25


def cylinder_constant(radius_ratio: float) -> float:
    return 0.118 if radius_ratio > 1.17 else 0.123 * radius_ratio**-0.25


def _formula(v, ctx):
    method = v["method"]
    out = {}
    if method == "mostinski":
        p, pc = v["pressure"], v["critical_pressure"]
        if p is None or pc is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method mostinski needs pressure and critical_pressure.",
                hint="Give both in absolute units.",
            )
        if p >= pc:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure {p:g} kPa is not below the critical pressure {pc:g} kPa.",
                hint="Boiling exists only below the critical pressure.",
            )
        pr = p / pc
        flux = 367.0 * pc * pr**0.35 * (1.0 - pr) ** 0.9
        out["reduced_pressure"] = pr
    else:
        names = ("latent_heat", "liquid_density", "vapour_density", "surface_tension")
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method {method} needs {', '.join(missing)}.",
                hint="Give the saturation properties at the boiling pressure.",
            )
        rho_l, rho_v, sigma = v["liquid_density"], v["vapour_density"], v["surface_tension"] / 1e3
        if rho_v >= rho_l:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the vapour density is not below the liquid density.",
                hint="Check the two densities.",
            )
        if method == "zuber":
            k = v["zuber_constant"]
            if k is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: method zuber needs zuber_constant.",
                    hint="0.131 (Zuber), 0.149 (Lienhard and Dhir, large flat plate) or 0.18 (Rohsenow).",
                )
        else:
            d = v["tube_outside_diameter"]
            if d is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: method horizontal_tube needs tube_outside_diameter.",
                    hint="Give the outside diameter of the tube.",
                )
            ratio = d / 2e3 * math.sqrt(G * (rho_l - rho_v) / sigma)
            out["dimensionless_radius"] = ratio
            if ratio < 0.12:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: R' = {ratio:.3g} is below 0.12, where the hydrodynamic theory does not hold (wires).",
                    hint="Use data for small wires.",
                )
            k = cylinder_constant(ratio)
        out["flux_constant"] = k
        flux = k * kutateladze_group(v["latent_heat"] * 1e3, rho_l, rho_v, sigma)
    out["critical_heat_flux"] = flux / 1e3
    limit = flux
    d_b, count, d_o = v["bundle_diameter"], v["tube_count"], v["tube_outside_diameter"]
    if d_b is not None or count is not None:
        if d_b is None or count is None or d_o is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bundle correction needs bundle_diameter, tube_count and tube_outside_diameter.",
                hint="Give all three, or none of the first two for a single surface.",
            )
        if method == "zuber":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bundle correction multiplies a single-tube value; use method "
                "horizontal_tube or mostinski.",
                hint="Method zuber with a chosen constant is for plates and other single surfaces.",
            )
        psi = d_b / (count * d_o)
        factor = min(3.1 * psi, 1.0)
        limit = flux * factor
        out.update(bundle_geometry_factor=psi, bundle_factor=factor, bundle_critical_heat_flux=limit / 1e3)
    applied = v["heat_flux"]
    if applied is not None:
        out["flux_ratio"] = applied * 1e3 / limit
        if out["flux_ratio"] > 1.0:
            ctx.warn(
                "above_critical_heat_flux",
                f"The heat flux is {out['flux_ratio']:.3g} times the critical value: the surface is blanketed "
                "by vapour (film boiling) and the wall temperature jumps.",
            )
        elif out["flux_ratio"] > 0.7:
            ctx.warn(
                "little_margin",
                f"The heat flux is {out['flux_ratio']:.0%} of the critical value; designs commonly stay below "
                "about 70 %.",
            )
    return out


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Critical heat flux of pool boiling: plate, tube and tube bundle",
        version="1.0.0",
        summary=(
            "Critical (peak nucleate) heat flux of saturated pool boiling by the hydrodynamic formula with "
            "a chosen constant, for a horizontal tube with the constant from its diameter, or from the "
            "reduced pressure alone (Mostinski), with Palen's reduction for a tube bundle and the ratio of "
            "an operating heat flux to the limit."
        ),
        keywords=(
            "critical heat flux",
            "CHF",
            "burnout",
            "peak heat flux",
            "Zuber",
            "departure from nucleate boiling",
            "kettle reboiler maximum heat flux",
            "film boiling",
            "临界热流密度",
            "临界热负荷",
            "烧毁",
            "膜态沸腾",
            "再沸器最大热流密度",
        ),
        inputs=(
            Param(
                "method",
                "zuber (hydrodynamic formula with a constant you choose), horizontal_tube (constant from the "
                "tube diameter) or mostinski (from the reduced pressure alone).",
                kind="choice",
                choices=METHODS,
            ),
            _positive("latent_heat", "Latent heat of vaporisation (zuber, horizontal_tube).", "kJ/kg", "h_fg"),
            _positive("liquid_density", "Density of the saturated liquid (zuber, horizontal_tube).", "kg/m**3", "ρ_l"),
            _positive("vapour_density", "Density of the saturated vapour (zuber, horizontal_tube).", "kg/m**3", "ρ_v"),
            _positive("surface_tension", "Surface tension (zuber, horizontal_tube).", "mN/m", "σ"),
            _positive(
                "zuber_constant",
                "Constant K of the hydrodynamic formula (zuber): 0.131 Zuber, 0.149 Lienhard and Dhir for a "
                "large flat plate, 0.18 Rohsenow. No default.",
                "",
                "K",
                soft_min=0.1,
                soft_max=0.2,
                range_reason="Published constants lie between about 0.11 and 0.18.",
            ),
            _positive(
                "tube_outside_diameter",
                "Outside diameter of the tube (horizontal_tube, and for the bundle correction).",
                "mm",
                "D_o",
            ),
            _positive("pressure", "Absolute pressure (mostinski).", "kPa", "P"),
            _positive("critical_pressure", "Critical pressure of the fluid (mostinski).", "kPa", "P_c"),
            _positive(
                "bundle_diameter",
                "Diameter of the tube bundle (optional; with the tube count gives the bundle correction).",
                "mm",
                "D_b",
            ),
            Param(
                "tube_count",
                "Number of tubes in the bundle; count each leg of a U-tube (optional).",
                unit="1",
                symbol="N",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            _positive("heat_flux", "Operating heat flux on the tube surface (optional).", "kW/m**2", "q"),
        ),
        outputs=(
            Output("critical_heat_flux", "Critical heat flux of the single surface.", "kW/m**2", "q_max"),
            Output("bundle_critical_heat_flux", "Critical heat flux of the bundle, on tube surface.", "kW/m**2", "q_b"),
            Output("bundle_factor", "Bundle correction factor.", "", "φ_b"),
            Output("flux_ratio", "Operating heat flux over the limit (bundle value when given).", "", "q/q_max"),
            Output("flux_constant", "Constant K used.", "", "K", intermediate=True),
            Output("dimensionless_radius", "R' = R·√(g·(ρ_l − ρ_v)/σ).", "", "R'", intermediate=True),
            Output("reduced_pressure", "P/P_c.", "", "P_r", intermediate=True),
            Output("bundle_geometry_factor", "ψ_b = D_b/(N·D_o).", "", "ψ_b", intermediate=True),
        ),
        formulas=(
            "q_max = K·h_fg·√ρ_v·[σ·g·(ρ_l − ρ_v)]^(1/4)",
            "horizontal tube: R' = (D_o/2)·√(g·(ρ_l − ρ_v)/σ);  K = 0.118 for R' > 1.17, else 0.123·R'^(−1/4)",
            "Mostinski: q_max = 367·P_c·P_r^0.35·(1 − P_r)^0.9, in W/m² with P_c in kPa",
            "bundle: ψ_b = D_b/(N·D_o);  φ_b = min(3.1·ψ_b, 1);  q_b = φ_b·q_max",
        ),
        assumptions=(
            "Saturated pool boiling of a pure liquid on a clean, well wetted surface facing up or on a "
            "horizontal tube.",
            "Properties at the saturation temperature.",
        ),
        limitations=(
            "Not for flow boiling in tubes, subcooled liquid, liquid metals or poorly wetted surfaces.",
            "Mixtures, and bundles with unusual layouts, need the specialised methods; the bundle factor is "
            "written from memory.",
            "The constants scatter by about ±20 %; keep a margin.",
        ),
        sources=(ZUBER, MOSTINSKI, PALEN),
        related=("mechanical/V-9304", "mechanical/V-9301", "mechanical/V-8112"),
        formula=_formula,
    )
)
