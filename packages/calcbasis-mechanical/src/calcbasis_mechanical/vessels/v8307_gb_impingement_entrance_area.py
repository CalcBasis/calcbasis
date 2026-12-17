"""mechanical/V-8307 — impingement protection and shell entrance areas, GB/T 151-2026 clause 7.8.1 and annex M."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8307"

GB151 = Source(
    title="GB/T 151-2026 Heat exchangers, clause 7.8.1 (flow guides and impingement protection) and annex M "
    "(entrance and exit areas of shell and bundle, informative)",
    license_status="method_cited",
    note="Read on 2026-12-17 and restated here in our own words. 7.8.1.1: impingement protection or a flow "
    "distributor is needed at the shell inlet when ρv² in the inlet nozzle exceeds 2230 kg/(m·s²) for a "
    "non-erosive single-phase fluid or 740 kg/(m·s²) for an erosive liquid, a liquid at its boiling point "
    "included, and always for erosive gases, vapours and gas-liquid mixtures. 7.8.1.2: the shell entrance or "
    "exit area A_s and the bundle entrance or exit area A_t keep ρv² at or below 5950 kg/(m·s²). 7.8.1.3: an "
    "impingement plate is at least as wide as the larger of the nozzle bore plus 50 mm and 1.2 times the "
    "bore, and at least 4.5 mm thick in carbon and low-alloy steel or 3 mm in stainless steel. Annex M: "
    "A_s = π·d_i·h + F1·(π·d_i²/4)·(S − d)/(F2·S) (M-1), with F1 = 0 with a plate and 1 without, F2 = 1.0, "
    "0.866 or 0.707 by tube layout and flow direction, and h the mean free height above the bundle or plate, "
    "0.5(h1 + h2) with h2 = h1 − 0.5[D_i − √(D_i² − d_i²)], or 0.5(D_i − D_L) for a full bundle without a "
    "plate; A_t = B_s(D_i − D_L) + (B_s·K − A_p)(S − d)/(F2·S) + A_L (M-2). The layout symbols of the annex "
    "were matched to layout angles (1.0 for 30° and 90°, 0.866 for 60°, 0.707 for 45°) from the usual TEMA "
    "convention, restated from memory. TEMA RCB-4.6, where the same limits appear in US units, was not read.",
)

FLUIDS = ("non_erosive_single_phase", "erosive_or_boiling_liquid", "erosive_gas_vapour_or_two_phase")
LAYOUTS = {"triangular_30": 1.0, "square_90": 1.0, "rotated_triangular_60": 0.866, "rotated_square_45": 0.707}
PLATES = ("none", "round", "square")
NOZZLE_LIMITS = {"non_erosive_single_phase": 2230.0, "erosive_or_boiling_liquid": 740.0}
AREA_LIMIT = 5950.0


def shell_entrance_area(bore: float, height: float, pitch: float, tube: float, f2: float, plate: bool) -> float:
    """A_s of formula (M-1), mm²."""
    through = 0.0 if plate else (math.pi * bore**2 / 4.0) * (pitch - tube) / (f2 * pitch)
    return math.pi * bore * height + through


def bundle_entrance_area(
    spacing: float, shell: float, limit: float, chord: float, plate_area: float, pitch: float, tube: float, f2: float
) -> float:
    """A_t of formula (M-2) without the unrestricted longitudinal area A_L, mm²."""
    return spacing * (shell - limit) + (spacing * chord - plate_area) * (pitch - tube) / (f2 * pitch)


def _need(v, name: str, why: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {why} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _flux(flow: float, area_mm2: float, rho: float) -> float:
    velocity = flow / (rho * area_mm2 * 1.0e-6)
    return rho * velocity**2


def _formula(v, ctx):
    flow, rho, bore = v["mass_flow"], v["density"], v["nozzle_inside_diameter"]
    fluid, plate = v["fluid_kind"], v["impingement_plate"]
    out = {}
    nozzle_flux = _flux(flow, math.pi * bore**2 / 4.0, rho)
    out["nozzle_momentum_flux"] = nozzle_flux
    limit = NOZZLE_LIMITS.get(fluid)
    required = limit is None or nozzle_flux > limit
    out["protection_required"] = 1.0 if required else 0.0
    out["plate_minimum_size"] = max(bore + 50.0, 1.2 * bore)
    if required and plate == "none":
        ctx.warn(
            "impingement_protection_required",
            "Impingement protection or a flow distributor is required at this inlet"
            + (" for an erosive gas, vapour or two-phase fluid." if limit is None else f": ρv² is above {limit:.0f}."),
        )
    plate_area = 0.0
    if plate != "none":
        size = _need(v, "plate_size", "an impingement plate")
        plate_area = math.pi * size**2 / 4.0 if plate == "round" else size**2
        if size < out["plate_minimum_size"] * (1.0 - 1.0e-9):
            ctx.warn("plate_too_small", f"The plate is smaller than {out['plate_minimum_size']:.0f} mm.")

    geometry = [v[n] for n in ("shell_inside_diameter", "tube_outside_diameter", "tube_pitch", "tube_layout")]
    if all(g is None for g in geometry):
        return out
    shell = _need(v, "shell_inside_diameter", "the entrance area")
    tube = _need(v, "tube_outside_diameter", "the entrance area")
    pitch = _need(v, "tube_pitch", "the entrance area")
    f2 = LAYOUTS[_need(v, "tube_layout", "the entrance area")]
    if pitch <= tube:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the tube pitch must exceed the tube diameter.", hint="Check tube_pitch."
        )
    if bore >= shell:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the nozzle bore must be smaller than the shell.", hint="Check the diameters."
        )
    limit_circle = v["bundle_limit_diameter"]
    if v["maximum_free_height"] is not None:
        h1 = v["maximum_free_height"]
        h2 = h1 - 0.5 * (shell - math.sqrt(shell**2 - bore**2))
        if h2 <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the free height at the nozzle edge comes out as {h2:.1f} mm.",
                hint="maximum_free_height is measured on the nozzle centreline from the shell bore.",
            )
        height = 0.5 * (h1 + h2)
    elif plate == "none" and limit_circle is not None:
        height = 0.5 * (shell - limit_circle)
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the entrance area needs maximum_free_height (or bundle_limit_diameter for a full bundle "
            "without a plate).",
            hint="Give maximum_free_height.",
        )
    if height <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bundle limit must be smaller than the shell.",
            hint="Check bundle_limit_diameter.",
        )
    out["free_height"] = height
    a_s = shell_entrance_area(bore, height, pitch, tube, f2, plate != "none")
    out["shell_entrance_area"] = a_s
    out["shell_entrance_momentum_flux"] = _flux(flow, a_s, rho)
    worst = out["shell_entrance_momentum_flux"]
    if v["baffle_spacing"] is not None:
        limit_d = _need(v, "bundle_limit_diameter", "the bundle entrance area")
        chord = v["chord_length"] if v["chord_length"] is not None else bore
        a_t = bundle_entrance_area(v["baffle_spacing"], shell, limit_d, chord, plate_area, pitch, tube, f2) + (
            v["longitudinal_area"] or 0.0
        )
        if a_t <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bundle entrance area comes out as {a_t:.0f} mm².",
                hint="Check baffle_spacing, chord_length and plate_size.",
            )
        out["bundle_entrance_area"] = a_t
        out["bundle_entrance_momentum_flux"] = _flux(flow, a_t, rho)
        worst = max(worst, out["bundle_entrance_momentum_flux"])
    if worst > AREA_LIMIT:
        ctx.warn(
            "entrance_area_too_small",
            f"ρv² in the entrance area reaches {worst:.0f} kg/(m·s²), above 5950: enlarge the area, the nozzle or "
            "use a flow distributor.",
        )
    return out


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Impingement protection and shell entrance area (GB/T 151)",
        version="1.0.0",
        summary=(
            "Decides from ρv² in the shell inlet nozzle whether impingement protection is required, sizes the "
            "impingement plate, and checks ρv² in the shell and bundle entrance areas of annex M against the "
            "limit, by GB/T 151-2026."
        ),
        keywords=(
            "impingement plate",
            "rho v squared",
            "momentum flux",
            "shell entrance area",
            "bundle entrance area",
            "GB/T 151 7.8.1",
            "防冲板",
            "防冲结构",
            "导流筒",
            "进口流通面积",
            "壳程进口",
        ),
        inputs=(
            Param("fluid_kind", "Kind of shell-side fluid at the inlet.", kind="choice", choices=FLUIDS),
            Param(
                "mass_flow",
                "Shell-side mass flow through the nozzle.",
                unit="kg/s",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Fluid density at the nozzle.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nozzle_inside_diameter",
                "Inside diameter d_i of the nozzle.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("impingement_plate", "Impingement plate fitted.", kind="choice", choices=PLATES),
            _mm("plate_size", "Diameter or side L_p of the impingement plate.", "L_p"),
            _mm("shell_inside_diameter", "Shell inside diameter D_i (entrance areas).", "D_i"),
            _mm("tube_outside_diameter", "Tube outside diameter d (entrance areas).", "d"),
            _mm("tube_pitch", "Tube pitch S (entrance areas).", "S"),
            Param(
                "tube_layout",
                "Tube layout angle seen by the entering flow (entrance areas).",
                kind="choice",
                choices=tuple(LAYOUTS),
                required=False,
            ),
            _mm(
                "maximum_free_height",
                "Free height h1 above the bundle or plate on the nozzle centreline.",
                "h_1",
            ),
            _mm(
                "bundle_limit_diameter",
                "Outer tube limit D_L; gives h for a full bundle without a plate and is needed for A_t.",
                "D_L",
            ),
            _mm("baffle_spacing", "Baffle spacing B_s at the inlet or outlet; give it to get A_t.", "B_s"),
            _mm("chord_length", "Effective chord K across the bundle; the nozzle bore when left out.", "K"),
            Param(
                "longitudinal_area",
                "Unrestricted longitudinal flow area A_L between bundle and shell; zero when the baffle cut is "
                "perpendicular to the nozzle centreline, and when left out.",
                unit="mm**2",
                symbol="A_L",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("nozzle_momentum_flux", "ρv² in the nozzle.", "kg/(m*s**2)", "ρv²"),
            Output("protection_required", "1 if impingement protection is required, 0 if not.", "1", "IP"),
            Output("plate_minimum_size", "Smallest plate diameter or side.", "mm", "L_p,min"),
            Output("shell_entrance_area", "Shell entrance or exit area A_s.", "mm**2", "A_s"),
            Output("shell_entrance_momentum_flux", "ρv² through A_s.", "kg/(m*s**2)", "ρv²_s"),
            Output("bundle_entrance_area", "Bundle entrance or exit area A_t.", "mm**2", "A_t"),
            Output("bundle_entrance_momentum_flux", "ρv² through A_t.", "kg/(m*s**2)", "ρv²_t"),
            Output("free_height", "Mean free height h used in A_s.", "mm", "h", intermediate=True),
        ),
        formulas=(
            "ρv² in the nozzle above 2230 (non-erosive single phase) or 740 (erosive or boiling liquid): protection "
            "required; always for erosive gas, vapour or two-phase flow",
            "L_p ≥ max(d_i + 50 mm, 1.2·d_i)",
            "A_s = π·d_i·h + F1·(π·d_i²/4)·(S − d)/(F2·S)",
            "A_t = B_s·(D_i − D_L) + (B_s·K − A_p)·(S − d)/(F2·S) + A_L",
            "ρv² through A_s and A_t not above 5950 kg/(m·s²)",
        ),
        assumptions=(
            "The whole shell-side flow passes through the one nozzle.",
            "Ordinary construction as in annex M; the annex formulas are approximate.",
        ),
        limitations=(
            "Flow distributors, vapour belts and impingement rods are not sized.",
            "The plate thickness minimum (4.5 mm carbon and low-alloy steel, 3 mm stainless) is not an output.",
        ),
        sources=(GB151,),
        related=("mechanical/V-9211", "mechanical/V-9205", "mechanical/V-8405"),
        formula=_formula,
    )
)
