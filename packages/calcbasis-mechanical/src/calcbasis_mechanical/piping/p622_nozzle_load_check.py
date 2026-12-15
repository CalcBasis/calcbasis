"""mechanical/P-622 — piping loads on a turbine or compressor nozzle against the NEMA SM 23 limits."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-622"

NEMA_SM23 = Source(
    title="NEMA SM 23, Steam Turbines for Mechanical Drive Service: allowable forces and moments on nozzles; "
    "API 617 (compressors) uses 1.85 times these values",
    license_status="method_cited",
    note="Neither standard was read. The relations are stated from memory and marked as such: "
    "3·F_R + M_R ≤ 500·D_e on one nozzle and 2·F_c + M_c ≤ 250·D_c for all nozzles combined, with forces in "
    "lbf, moments in ft·lbf and diameters in inches; D_e is the nominal size up to 8 in and (16 + D)/3 above; "
    "D_c is the diameter of a circle with the total area of all openings up to 9 in and (18 + D)/3 above. "
    "The factor 1.85 for API 617 is confirmed by the public help text of a pipe stress program (PASS/START-"
    "PROF, 'Loads on Nozzles and Equipment', read 2026-12-15).",
    url="https://edu.truboprovod.ru/kbase/doc/start/WebHelp_en/NozzleLoads.htm",
)

STANDARDS = ("nema_sm23", "api_617")
FACTOR = {"nema_sm23": 1.0, "api_617": 1.85}
LBF = 4.4482216152605  # N
FT_LBF = 1.3558179483314  # N·m
INCH = 25.4  # mm


def equivalent_diameter(d_in: float, knee: float) -> float:
    """NEMA rule: the size itself up to the knee (8 in for one nozzle, 9 in combined), then (2·knee + D)/3."""
    return d_in if d_in <= knee else (2.0 * knee + d_in) / 3.0


def _formula(v, ctx):
    factor = FACTOR[v["standard"]]
    de = equivalent_diameter(v["nozzle_diameter"] / INCH, 8.0)
    force = v["resultant_force"] / LBF
    moment = v["resultant_moment"] / FT_LBF
    limit = factor * 500.0 * de
    ratio = (3.0 * force + moment) / limit
    out = {
        "equivalent_diameter": de * INCH,
        "utilisation": ratio,
        "allowable_moment": max(limit - 3.0 * force, 0.0) * FT_LBF,
        "allowable_force": max(limit - moment, 0.0) / 3.0 * LBF,
    }
    if ratio > 1.0:
        ctx.warn(
            "nozzle_load_exceeded",
            f"The nozzle load uses {ratio * 100:.0f} % of the allowable: 3·F_R + M_R is above "
            f"{'1.85 x ' if factor > 1.0 else ''}500·D_e.",
        )
    combined = (v["combined_force"], v["combined_moment"], v["combined_diameter"])
    given = [x is not None for x in combined]
    if any(given):
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: combined_force, combined_moment and combined_diameter must be given together.",
                hint="Give all three for the combined check, or none.",
            )
        dc = equivalent_diameter(combined[2] / INCH, 9.0)
        limit_c = factor * 250.0 * dc
        ratio_c = (2.0 * combined[0] / LBF + combined[1] / FT_LBF) / limit_c
        out["combined_equivalent_diameter"] = dc * INCH
        out["combined_utilisation"] = ratio_c
        if ratio_c > 1.0:
            ctx.warn(
                "combined_load_exceeded",
                f"The combined load uses {ratio_c * 100:.0f} % of the allowable: 2·F_c + M_c is above "
                f"{'1.85 x ' if factor > 1.0 else ''}250·D_c.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Turbine and compressor nozzle load check (NEMA SM 23)",
        version="1.0.0",
        summary=(
            "Checks the resultant force and moment that piping puts on a steam turbine nozzle against the "
            "NEMA SM 23 limit, or on a compressor nozzle against 1.85 times that limit as in API 617. "
            "Optionally checks the loads of all nozzles combined at the machine centre."
        ),
        keywords=(
            "nozzle loads",
            "NEMA SM23",
            "API 617 nozzle",
            "allowable piping loads",
            "turbine flange loads",
            "equipment nozzle check",
            "管口载荷",
            "设备管口许用载荷",
            "汽轮机管口",
        ),
        inputs=(
            Param(
                "standard",
                "nema_sm23 for steam turbines, api_617 for centrifugal compressors (1.85 times the NEMA limit). "
                "No default.",
                kind="choice",
                choices=STANDARDS,
            ),
            Param(
                "nozzle_diameter",
                "Nominal size of the nozzle as a length: 203.2 mm (8 in) for NPS 8.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=25.0,
                soft_max=2000.0,
                range_reason="machine nozzles lie between 1 in and about 80 in; check the unit.",
            ),
            Param(
                "resultant_force",
                "Resultant force on the nozzle from the pipe stress analysis, all load cases combined as the "
                "standard requires.",
                unit="N",
                symbol="F_R",
                hard_min=0.0,
            ),
            Param(
                "resultant_moment",
                "Resultant moment on the nozzle.",
                unit="N*m",
                symbol="M_R",
                hard_min=0.0,
            ),
            Param(
                "combined_force",
                "Resultant of the forces of all nozzles, resolved at the machine centre. Optional.",
                unit="N",
                symbol="F_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "combined_moment",
                "Resultant of the moments of all nozzles and of the forces about the machine centre. Optional.",
                unit="N*m",
                symbol="M_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "combined_diameter",
                "Diameter of a circle whose area equals the total area of all nozzle openings. Optional.",
                unit="mm",
                symbol="D_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilisation", "Nozzle load over allowable; at most 1 passes.", "1", "U"),
            Output("allowable_moment", "Largest resultant moment allowed with the given force.", "N*m", "M_allow"),
            Output("allowable_force", "Largest resultant force allowed with the given moment.", "N", "F_allow"),
            Output("equivalent_diameter", "Equivalent nozzle diameter D_e.", "mm", "D_e", intermediate=True),
            Output("combined_utilisation", "Combined load over allowable (with the combined inputs).", "1", "U_c"),
            Output(
                "combined_equivalent_diameter",
                "Equivalent diameter D_c for the combined check.",
                "mm",
                "D_c",
                intermediate=True,
            ),
        ),
        formulas=(
            "D_e = D (D ≤ 8 in), (16 + D)/3 (D > 8 in)",
            "U = (3·F_R + M_R) / (k·500·D_e)",
            "D_c = D_t (D_t ≤ 9 in), (18 + D_t)/3 (D_t > 9 in)",
            "U_c = (2·F_c + M_c) / (k·250·D_c)",
        ),
        assumptions=(
            "Inside the formulas forces are in lbf, moments in ft·lbf and diameters in inches; k is 1 for "
            "NEMA SM 23 and 1.85 for API 617.",
            "The loads are the resultants at the nozzle flange face from the pipe stress analysis.",
        ),
        limitations=(
            "The limits on the single components of the combined load (for example F_y ≤ 125·D_c) are not "
            "checked here.",
            "Pumps to API 610 use a table of loads by nozzle size and their own combination rules, not "
            "included; use the pump maker's allowable loads.",
            "The machine maker may allow more, or less; the purchase documents govern.",
        ),
        sources=(NEMA_SM23,),
        related=("mechanical/P-602", "mechanical/P-613", "mechanical/P-617"),
        formula=_formula,
    )
)
