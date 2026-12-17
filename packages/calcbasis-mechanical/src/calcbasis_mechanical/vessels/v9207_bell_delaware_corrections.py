"""mechanical/V-9207 — Bell-Delaware correction factors for the shell-side film coefficient."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9207"

BELL = Source(
    title="Bell-Delaware method for the shell side of baffled shell-and-tube exchangers (K. J. Bell, University "
    "of Delaware Engineering Experiment Station Bulletin 5, 1963; J. Taborek, Heat Exchanger Design Handbook, "
    "section 3.3)",
    license_status="method_cited",
    note="The shell-side coefficient is the ideal tube bank coefficient times five factors: J_c for the baffle "
    "cut (tubes in the windows), J_l for leakage through the baffle clearances, J_b for flow bypassing the "
    "bundle, J_s for wider inlet and outlet baffle spacing and J_r for the adverse temperature gradient in "
    "laminar flow. The curve fits used here are the closed forms attributed to Taborek. They were written from "
    "memory and then compared with the same forms in the open-source ht library (method 'HEDH' of "
    "baffle_correction_Bell, baffle_leakage_Bell and bundle_bypassing_Bell, and unequal_baffle_spacing_Bell, "
    "laminar_correction_Bell), with which the unit test agrees. The bulletin and the handbook were not read. "
    "The areas and fractions are inputs; V-9205 of this list (shell-side geometry) is not yet available.",
)

LAMINAR_BELOW = 100.0


def leakage_factor(shell_baffle: float, tube_baffle: float, crossflow: float) -> tuple[float, float, float]:
    """(J_l, r_lm, r_s) from the two leakage areas and the crossflow area."""
    total = shell_baffle + tube_baffle
    if total == 0.0:
        return 1.0, 0.0, 0.0
    r_lm, r_s = total / crossflow, shell_baffle / total
    base = 0.44 * (1.0 - r_s)
    return base + (1.0 - base) * math.exp(-2.2 * r_lm), r_lm, r_s


def bypass_factor(fraction: float, strip_pairs: float, rows: float, laminar: bool) -> float:
    r_ss = strip_pairs / rows
    if r_ss >= 0.5:
        return 1.0
    c = 1.35 if laminar else 1.25
    return math.exp(-c * fraction * (1.0 - (2.0 * r_ss) ** (1.0 / 3.0)))


def spacing_factor(baffles: float, central: float, inlet: float, outlet: float, laminar: bool) -> float:
    n = 1.0 / 3.0 if laminar else 0.6
    li, lo = inlet / central, outlet / central
    return ((baffles - 1.0) + li ** (1.0 - n) + lo ** (1.0 - n)) / ((baffles - 1.0) + li + lo)


def laminar_factor(reynolds: float, rows_total: float) -> float:
    if reynolds > LAMINAR_BELOW:
        return 1.0
    deep = (10.0 / rows_total) ** 0.18
    value = deep if reynolds < 20.0 else deep + (20.0 - reynolds) / 80.0 * (deep - 1.0)
    return max(value, 0.4)


def _formula(v, ctx):
    reynolds = v["reynolds_number"]
    laminar = reynolds < LAMINAR_BELOW
    j_c = 0.55 + 0.72 * v["crossflow_tube_fraction"]
    j_l, r_lm, r_s = leakage_factor(v["shell_baffle_leakage_area"], v["tube_baffle_leakage_area"], v["crossflow_area"])
    j_b = bypass_factor(v["bypass_area_fraction"], v["sealing_strip_pairs"], v["crossflow_rows"], laminar)
    central = v["baffle_spacing"]
    inlet = central if v["inlet_spacing"] is None else v["inlet_spacing"]
    outlet = central if v["outlet_spacing"] is None else v["outlet_spacing"]
    j_s = spacing_factor(v["baffle_count"], central, inlet, outlet, laminar)
    if reynolds <= LAMINAR_BELOW:
        rows_total = v["total_rows_crossed"]
        if rows_total is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: total_rows_crossed is needed when the Reynolds number is 100 or less.",
                hint="Rows crossed in the whole exchanger: (rows between baffle tips + rows in one window) × "
                "(number of baffles + 1).",
            )
        j_r = laminar_factor(reynolds, rows_total)
    else:
        j_r = 1.0
    total = j_c * j_l * j_b * j_s * j_r
    out = {
        "total_correction": total,
        "baffle_cut_factor": j_c,
        "leakage_factor": j_l,
        "bypass_factor": j_b,
        "spacing_factor": j_s,
        "laminar_factor": j_r,
        "leakage_area_ratio": r_lm,
        "shell_leakage_share": r_s,
    }
    if v["ideal_coefficient"] is not None:
        out["shell_side_coefficient"] = total * v["ideal_coefficient"]
    if total < 0.5:
        worst = min(
            (("leakage", j_l), ("bypass", j_b), ("baffle cut", j_c), ("end spacing", j_s), ("laminar", j_r)),
            key=lambda item: item[1],
        )
        ctx.warn(
            "low_total_correction",
            f"The product of the factors is {total:.2f}; well-proportioned exchangers are usually near 0.6. The "
            f"smallest factor is the {worst[0]} one ({worst[1]:.2f}).",
        )
    return out


def _area(name: str, text: str, symbol: str, positive: bool = False) -> Param:
    return Param(name, text, unit="mm**2", symbol=symbol, hard_min=0.0, hard_min_exclusive=positive)


def _spacing(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Bell-Delaware correction factors for the shell-side coefficient",
        version="1.0.0",
        summary=(
            "The five Bell-Delaware factors that reduce the ideal tube bank coefficient to the real shell-side "
            "coefficient of a segmentally baffled exchanger: baffle cut, baffle leakage, bundle bypass, unequal "
            "end spacing and laminar flow, with their product."
        ),
        keywords=(
            "Bell-Delaware",
            "shell side correction factors",
            "baffle leakage",
            "bundle bypass",
            "sealing strips",
            "baffle cut",
            "贝尔-特拉华法",
            "壳程修正系数",
            "折流板泄漏",
            "旁路",
            "密封条",
        ),
        inputs=(
            Param(
                "crossflow_tube_fraction",
                "Fraction of the tubes between the baffle tips (in pure crossflow).",
                unit="1",
                symbol="F_c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            _area("shell_baffle_leakage_area", "Leakage area between the shell and one baffle.", "S_sb"),
            _area("tube_baffle_leakage_area", "Leakage area between the tubes and one baffle.", "S_tb"),
            _area(
                "crossflow_area", "Crossflow area at the shell centre line in one baffle space.", "S_m", positive=True
            ),
            Param(
                "bypass_area_fraction",
                "Bundle-to-shell (and pass lane) bypass area over the crossflow area.",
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
            Param(
                "crossflow_rows",
                "Tube rows crossed between the baffle tips.",
                unit="1",
                symbol="N_c",
                hard_min=1.0,
                hard_max=500.0,
            ),
            Param(
                "baffle_count", "Number of baffles.", unit="1", symbol="N_b", whole=True, hard_min=1.0, hard_max=500.0
            ),
            _spacing("baffle_spacing", "Central baffle spacing.", "L_bc"),
            _spacing("inlet_spacing", "Inlet baffle spacing (optional, default the central spacing).", "L_bi", False),
            _spacing("outlet_spacing", "Outlet baffle spacing (optional, default the central spacing).", "L_bo", False),
            Param(
                "reynolds_number",
                "Shell-side Reynolds number on the tube outside diameter and the crossflow area.",
                unit="1",
                symbol="Re",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e7,
            ),
            Param(
                "total_rows_crossed",
                "Tube rows crossed in the whole exchanger; needed only at a Reynolds number of 100 or less.",
                unit="1",
                symbol="N_ct",
                required=False,
                hard_min=1.0,
                hard_max=1.0e5,
            ),
            Param(
                "ideal_coefficient",
                "Ideal tube bank coefficient (optional), for example from V-9203.",
                unit="W/(m**2*K)",
                symbol="h_id",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_correction", "Product of the five factors.", "1", "J"),
            Output("shell_side_coefficient", "Ideal coefficient times the product.", "W/(m**2*K)", "h_s"),
            Output("baffle_cut_factor", "Baffle cut (window) factor.", "1", "J_c"),
            Output("leakage_factor", "Baffle leakage factor.", "1", "J_l"),
            Output("bypass_factor", "Bundle bypass factor.", "1", "J_b"),
            Output("spacing_factor", "Unequal end spacing factor.", "1", "J_s"),
            Output("laminar_factor", "Laminar flow factor.", "1", "J_r"),
            Output("leakage_area_ratio", "Both leakage areas over the crossflow area.", "1", "r_lm", intermediate=True),
            Output("shell_leakage_share", "Shell-to-baffle share of the leakage area.", "1", "r_s", intermediate=True),
        ),
        formulas=(
            "J_c = 0.55 + 0.72·F_c",
            "J_l = 0.44·(1 − r_s) + [1 − 0.44·(1 − r_s)]·exp(−2.2·r_lm), r_lm = (S_sb + S_tb)/S_m, r_s = S_sb/(S_sb + S_tb)",
            "J_b = exp(−C·F_sbp·[1 − (2·N_ss/N_c)^(1/3)]), C = 1.25 (1.35 below Re = 100); J_b = 1 for N_ss/N_c ≥ 0.5",
            "J_s = [(N_b − 1) + (L_bi/L_bc)^(1−n) + (L_bo/L_bc)^(1−n)]/[(N_b − 1) + L_bi/L_bc + L_bo/L_bc], n = 0.6 (1/3 below Re = 100)",
            "J_r = (10/N_ct)^0.18 below Re = 20, 1 above Re = 100, linear between; not less than 0.4",
            "h_s = h_id·J_c·J_l·J_b·J_s·J_r",
        ),
        assumptions=(
            "Single segmental baffles; the areas and fractions come from the bundle layout.",
            "Flow is treated as laminar below a Reynolds number of 100 for the bypass and spacing exponents.",
        ),
        limitations=(
            "The geometry (areas, tube fraction, rows) is not calculated here.",
            "Not for double segmental, no-tubes-in-window, rod or helical baffles.",
        ),
        sources=(BELL,),
        related=("mechanical/V-9203", "mechanical/V-9201", "mechanical/V-9008"),
        formula=_formula,
    )
)
