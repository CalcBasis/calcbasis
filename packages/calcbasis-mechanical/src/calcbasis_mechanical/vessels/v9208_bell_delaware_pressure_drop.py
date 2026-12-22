"""mechanical/V-9208 — Bell-Delaware shell-side pressure drop: crossflow, window and end zones."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9207_bell_delaware_corrections import LAMINAR_BELOW, leakage_factor

CALC_ID = "mechanical/V-9208"

BELL = Source(
    title="Bell-Delaware method, shell-side pressure drop (K. J. Bell, University of Delaware Engineering "
    "Experiment Station Bulletin 5, 1963; J. Taborek, Heat Exchanger Design Handbook, section 3.3)",
    license_status="method_cited",
    note="The shell-side pressure drop is built from the pressure drop of one ideal crossflow section: the central "
    "sections corrected for bypass (R_b) and leakage (R_l), the windows with 2 + 0.6·N_cw velocity heads each "
    "on the geometric mean of crossflow and window velocity, corrected for leakage, and the two end sections, "
    "which have no leakage but more rows and their own spacing (R_s). The correction formulas are the closed "
    "forms attributed to Taborek, for turbulent flow (Reynolds number of 100 and above). On 2026-12-22 the "
    "leakage, bypass and spacing factors, the window term and the assembly of the total were compared with the "
    "same equations as printed by Gonçalves and others (2019, linear design method with the Bell-Delaware "
    "equations, University of Oklahoma copy) and in the shell-and-tube chapter of an IIT Delhi course, and "
    "agree. The bulletin and the handbook were not read. The unit test checks the limits (no leakage, no "
    "bypass, equal spacing).",
)


def pressure_leakage_factor(shell_baffle: float, tube_baffle: float, crossflow: float) -> float:
    _, r_lm, r_s = leakage_factor(shell_baffle, tube_baffle, crossflow)
    if r_lm == 0.0:
        return 1.0
    return math.exp(-1.33 * (1.0 + r_s) * r_lm ** (-0.15 * (1.0 + r_s) + 0.8))


def pressure_bypass_factor(fraction: float, strip_pairs: float, rows: float) -> float:
    r_ss = strip_pairs / rows
    if r_ss >= 0.5:
        return 1.0
    return math.exp(-3.7 * fraction * (1.0 - (2.0 * r_ss) ** (1.0 / 3.0)))


def _formula(v, ctx):
    if v["reynolds_number"] < LAMINAR_BELOW:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the Reynolds number ({v['reynolds_number']:g}) is below "
            "100, where the window pressure drop follows a laminar formula that is not included.",
            hint="The turbulent forms are used from a Reynolds number of 100.",
        )
    ideal = v["ideal_crossflow_pressure_drop"]
    r_l = pressure_leakage_factor(v["shell_baffle_leakage_area"], v["tube_baffle_leakage_area"], v["crossflow_area"])
    r_b = pressure_bypass_factor(v["bypass_area_fraction"], v["sealing_strip_pairs"], v["crossflow_rows"])
    central = v["baffle_spacing"]
    inlet = central if v["inlet_spacing"] is None else v["inlet_spacing"]
    outlet = central if v["outlet_spacing"] is None else v["outlet_spacing"]
    r_s = (central / inlet) ** 1.8 + (central / outlet) ** 1.8
    baffles = v["baffle_count"]
    mass_velocity = v["mass_flow"] / math.sqrt(v["crossflow_area"] * v["window_flow_area"]) * 1.0e6  # kg/(m²·s)
    one_window = (2.0 + 0.6 * v["window_rows"]) * mass_velocity**2 / (2.0 * v["density"])
    crossflow = (baffles - 1.0) * ideal * r_b * r_l
    windows = baffles * one_window * r_l
    ends = ideal * (1.0 + v["window_rows"] / v["crossflow_rows"]) * r_b * r_s
    total = crossflow + windows + ends
    return {
        "shell_side_pressure_drop": total / 1000.0,
        "crossflow_pressure_drop": crossflow / 1000.0,
        "window_pressure_drop": windows / 1000.0,
        "end_zone_pressure_drop": ends / 1000.0,
        "leakage_factor": r_l,
        "bypass_factor": r_b,
        "end_spacing_factor": r_s,
        "window_mass_velocity": mass_velocity,
        "window_share": windows / total,
    }


def _area(name: str, text: str, symbol: str, positive: bool = False) -> Param:
    return Param(name, text, unit="mm**2", symbol=symbol, hard_min=0.0, hard_min_exclusive=positive)


def _spacing(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Bell-Delaware shell-side pressure drop",
        version="1.0.0",
        summary=(
            "Shell-side pressure drop of a segmentally baffled exchanger from the pressure drop of one ideal "
            "crossflow section: central crossflow sections, baffle windows and end zones, corrected for "
            "leakage, bypass and end spacing. Nozzle losses are not included."
        ),
        keywords=(
            "Bell-Delaware",
            "shell side pressure drop",
            "window pressure drop",
            "end zone",
            "baffle leakage",
            "贝尔-特拉华法",
            "壳程压降",
            "窗口压降",
            "端区",
            "横流区",
        ),
        inputs=(
            Param(
                "ideal_crossflow_pressure_drop",
                "Pressure drop of ideal crossflow over the rows between the baffle tips in one baffle space "
                "(tube bank result, for example V-9204, at the crossflow area).",
                unit="Pa",
                symbol="Δp_bi",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("mass_flow", "Shell-side mass flow.", unit="kg/s", symbol="ṁ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density",
                "Shell-side fluid density.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reynolds_number",
                "Shell-side Reynolds number on the tube diameter and the crossflow area.",
                unit="1",
                symbol="Re",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e7,
            ),
            _area("crossflow_area", "Crossflow area at the shell centre line (V-9205).", "S_m", positive=True),
            _area("window_flow_area", "Net flow area of one window (V-9205).", "S_w", positive=True),
            Param(
                "crossflow_rows",
                "Tube rows between the baffle tips.",
                unit="1",
                symbol="N_c",
                hard_min=1.0,
                hard_max=500.0,
            ),
            Param(
                "window_rows",
                "Effective tube rows in one window.",
                unit="1",
                symbol="N_cw",
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "baffle_count", "Number of baffles.", unit="1", symbol="N_b", whole=True, hard_min=1.0, hard_max=500.0
            ),
            _area("shell_baffle_leakage_area", "Shell-to-baffle leakage area.", "S_sb"),
            _area("tube_baffle_leakage_area", "Tube-to-baffle leakage area.", "S_tb"),
            Param(
                "bypass_area_fraction",
                "Bypass area over the crossflow area.",
                unit="1",
                symbol="F_sbp",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "sealing_strip_pairs",
                "Pairs of sealing strips in one baffle space (0 if none).",
                unit="1",
                symbol="N_ss",
                whole=True,
                hard_min=0.0,
                hard_max=50.0,
            ),
            _spacing("baffle_spacing", "Central baffle spacing.", "L_bc"),
            _spacing("inlet_spacing", "Inlet baffle spacing (optional, default the central spacing).", "L_bi", False),
            _spacing("outlet_spacing", "Outlet baffle spacing (optional, default the central spacing).", "L_bo", False),
        ),
        outputs=(
            Output("shell_side_pressure_drop", "Total without the nozzles.", "kPa", "Δp_s"),
            Output("crossflow_pressure_drop", "All central crossflow sections.", "kPa", "Δp_c"),
            Output("window_pressure_drop", "All baffle windows.", "kPa", "Δp_w"),
            Output("end_zone_pressure_drop", "Inlet and outlet sections together.", "kPa", "Δp_e"),
            Output("leakage_factor", "Leakage correction on pressure drop.", "1", "R_l", intermediate=True),
            Output("bypass_factor", "Bypass correction on pressure drop.", "1", "R_b", intermediate=True),
            Output(
                "end_spacing_factor", "End spacing correction (2 for equal spacing).", "1", "R_s", intermediate=True
            ),
            Output("window_mass_velocity", "Mass velocity on √(S_m·S_w).", "kg/(m**2*s)", "G_w", intermediate=True),
            Output("window_share", "Share of the windows in the total.", "1", "Δp_w/Δp_s", intermediate=True),
        ),
        formulas=(
            "R_l = exp[−1.33·(1 + r_s)·r_lm^p], p = 0.8 − 0.15·(1 + r_s)",
            "R_b = exp(−3.7·F_sbp·[1 − (2·N_ss/N_c)^(1/3)]); R_b = 1 for N_ss/N_c ≥ 0.5",
            "R_s = (L_bc/L_bi)^1.8 + (L_bc/L_bo)^1.8",
            "Δp_c = (N_b − 1)·Δp_bi·R_b·R_l",
            "Δp_w = N_b·(2 + 0.6·N_cw)·G_w²/(2·ρ)·R_l, G_w = ṁ/√(S_m·S_w)",
            "Δp_e = Δp_bi·(1 + N_cw/N_c)·R_b·R_s",
            "Δp_s = Δp_c + Δp_w + Δp_e",
        ),
        assumptions=(
            "Turbulent flow (Reynolds number 100 or more); single segmental baffles with tubes in the windows.",
            "The ideal crossflow pressure drop already includes any viscosity correction at the wall.",
        ),
        limitations=(
            "Nozzle and impingement losses are separate (V-9211).",
            "Fouling closes the clearances in service and raises the pressure drop above the clean value.",
        ),
        sources=(BELL,),
        related=("mechanical/V-9207", "mechanical/V-9204", "mechanical/V-9211", "mechanical/V-9202"),
        formula=_formula,
    )
)
