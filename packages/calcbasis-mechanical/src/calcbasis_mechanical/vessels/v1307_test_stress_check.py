"""mechanical/V-1307 — membrane stress of each shell component in the pressure test, with liquid head (GB/T 150.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1307"

LIMITS = {"liquid": 0.9, "gas": 0.8, "gas_liquid": 0.8}

GB150 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, 5.6.2.1 and 5.6.3 (stress check in the "
    "pressure test)",
    license_status="method_cited",
    note="5.6.3 asks for this check before the test when the test pressure is above the minimum of 5.6.2.2 or 5.6.2.3. "
    "It limits the maximum general membrane stress σ_T of a shell to 0.9·R_eL·φ in a hydraulic test and 0.8·R_eL·φ in a "
    "pneumatic or combined test, R_eL being the yield or 0.2 % proof strength at test temperature; 5.6.2.1 has the "
    "liquid column counted when a vertical vessel is tested lying down. Read from the page images on 2026-12-23. The "
    "clause gives no formula for σ_T; the mean-diameter membrane stresses used here are thin-shell theory.",
)
THEORY = Source(
    title="Membrane theory of thin shells of revolution",
    license_status="public_domain_theory",
    note="σ = p·(D_i + δ_e)/(2·δ_e) in a cylinder and p·(D_i + δ_e)/(4·δ_e) in a sphere, on the mean diameter.",
)


def _formula(v, ctx):
    factor = LIMITS[v["test_medium"]]
    worst = (-1.0, 0, 0.0, 0.0)
    p_allow = None
    for i, row in enumerate(v["components"], start=1):
        if row["spherical"] not in (0.0, 1.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: row {i} has spherical = {row['spherical']:g}.",
                hint="Use 1 for a sphere or hemispherical head and 0 for a cylinder.",
            )
        m = 4.0 if row["spherical"] else 2.0
        shape = (row["inside_diameter"] + row["effective_thickness"]) / (m * row["effective_thickness"])
        head = row["static_head"] / 1e3
        stress = (v["test_pressure"] + head) * shape
        limit = factor * row["yield_strength"] * row["joint_coefficient"]
        if stress / limit > worst[0]:
            worst = (stress / limit, i, stress, limit)
        top = limit / shape - head
        p_allow = top if p_allow is None else min(p_allow, top)
    utilisation, index, stress, limit = worst
    ctx.warn(
        "governing_component",
        f"Row {index} governs: test stress {stress:.4g} MPa against a limit of {limit:.4g} MPa.",
    )
    if utilisation > 1.0 + 1.0e-9:
        ctx.warn(
            "test_stress_exceeds_limit",
            f"The test stress in row {index} is {utilisation:.3f} times its limit; lower the test pressure or the "
            "liquid head, or test in another position.",
        )
    return {
        "governing_stress": stress,
        "stress_limit": limit,
        "stress_utilisation": utilisation,
        "governing_component": float(index),
        "maximum_test_pressure": p_allow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Test-condition stress check of shell components with liquid head (GB/T 150.1)",
        version="1.1.0",
        summary=(
            "General membrane stress of each cylinder and sphere of a vessel at the test pressure plus its liquid "
            "head, checked against 0.9·R_eL·φ (hydraulic) or 0.8·R_eL·φ (pneumatic), with the governing "
            "component and the highest test pressure at the top that all components allow."
        ),
        keywords=(
            "test stress check",
            "hydrotest stress",
            "0.9 yield",
            "liquid head in test",
            "vertical vessel tested horizontally",
            "耐压试验应力校核",
            "水压试验应力",
            "液柱静压力",
            "试验工况",
        ),
        inputs=(
            Param(
                "test_pressure",
                "Test pressure at the top of the vessel in the test position.",
                unit="MPa",
                symbol="p_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_medium",
                "Hydraulic test (liquid), pneumatic test (gas) or combined gas and liquid test.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "components",
                "Shell components: cylindrical courses, spheres and hemispherical heads.",
                kind="table",
                fields=(
                    Param(
                        "spherical",
                        "1 for a sphere or hemispherical head, 0 for a cylinder.",
                        unit="1",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "inside_diameter",
                        "Inside diameter of the component.",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "effective_thickness",
                        "Effective thickness in the test (nominal less under-tolerance, and less corrosion "
                        "allowance for a vessel in service).",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "yield_strength",
                        "Yield strength R_eL (or R_p0.2) of the material at test temperature.",
                        unit="MPa",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "joint_coefficient",
                        "Welded joint coefficient φ of the component.",
                        unit="1",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param(
                        "static_head",
                        "Liquid head at the lowest point of the component in the test position "
                        "(mechanical/V-1002); 0 in a pneumatic test.",
                        unit="kPa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
        ),
        outputs=(
            Output("governing_stress", "Membrane stress of the governing component in the test.", "MPa", "σ_T"),
            Output("stress_limit", "Limit of the test stress for the governing component.", "MPa", "σ_lim"),
            Output("stress_utilisation", "Highest test stress over its limit.", "1", "σ_T/σ_lim"),
            Output("governing_component", "Row number of the governing component.", "1", "i", intermediate=True),
            Output(
                "maximum_test_pressure",
                "Highest test pressure at the top that every component allows.",
                "MPa",
                "p_T,max",
            ),
        ),
        formulas=(
            "σ_T = (p_T + p_h)·(D_i + δ_e)/(2·δ_e) for a cylinder, (p_T + p_h)·(D_i + δ_e)/(4·δ_e) for a sphere",
            "σ_T ≤ 0.9·R_eL·φ (hydraulic) or 0.8·R_eL·φ (pneumatic, combined)",
            "p_T,max = min(σ_lim·m·δ_e/(D_i + δ_e) − p_h), m = 2 or 4",
        ),
        assumptions=(
            "Each component is a thin cylinder or sphere under the test pressure plus the liquid head at its "
            "lowest point.",
        ),
        limitations=(
            "Formed heads other than hemispherical, cones, flat covers, nozzles and flanges are not covered.",
            "The limits are those of GB/T 150.1; ASME VIII-1 UG-99 states no numerical stress limit for the test.",
            "Weight, wind and support loads in the test position are not included.",
        ),
        sources=(GB150, THEORY),
        related=("mechanical/V-1305", "mechanical/V-1002", "mechanical/V-1301", "mechanical/V-2007"),
        formula=_formula,
    )
)
