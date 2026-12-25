"""mechanical/A-9602 — wheel loads on deck plates (mechanics)."""

from __future__ import annotations

from math import ceil, pi, sin

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, bad, choice, load, need, outside, passes, positive

CALC_ID = "mechanical/A-9602"
WHEELS = Param(
    "wheels",
    "Wheels on the plate; all patches have the same size.",
    kind="table",
    symbol="i",
    max_rows=8,
    fields=(
        load("x", "Middle of the patch from one corner, along x.", "mm", "x_i"),
        load("y", "Middle of the patch from the same corner, along y.", "mm", "y_i"),
        load("load", "Wheel load.", "kN", "P_i"),
    ),
)


def _formula(v, ctx):
    long, short = v["length"], v["width"]
    if v["section"] == "sheet":
        nu, thick = v["poisson_ratio"], need(v, "thickness", "A plain sheet")
        along = across = twist = v["youngs_modulus"] * thick**3 / (12.0 * (1.0 - nu**2))
        first = second = thick**2 / 6.0
    else:
        nu = 0.0
        along, across, twist = (
            need(v, name, "A hollow or ribbed panel") * 1.0e6
            for name in ("stiffness_along", "stiffness_across", "stiffness_twist")
        )
        first, second = (need(v, name, "A hollow or ribbed panel") for name in ("modulus_along", "modulus_across"))
    patch, breadth = v["patch_length"], v["patch_width"]
    wheels = [(row["x"], row["y"], row["load"] * 1.0e3 * v["impact_factor"]) for row in v["wheels"]]
    if not wheels:
        raise bad("There is no wheel.", "Enter at least one wheel.")
    for x, y, _ in wheels:
        if (
            min(x - patch / 2.0, long - x - patch / 2.0) < -EPS * long
            or min(y - breadth / 2.0, short - y - breadth / 2.0) < -EPS * short
        ):
            raise bad("A wheel patch leaves the plate.", "Measure x and y from one corner to the middle of the patch.")
    if max(long / patch, short / breadth) > 40.0:
        raise outside(
            CALC_ID, "the patch is shorter than 1/40 of the side.", "Use a larger patch or a part of the plate."
        )
    rows, columns = (min(240, max(40, ceil(8.0 * side / size))) for side, size in ((long, patch), (short, breadth)))
    sines = [
        ([sin(m * pi * x / long) for m in range(1, rows + 1)], [sin(n * pi * y / short) for n in range(1, columns + 1)])
        for x, y, _ in wheels
    ]
    sags, first_moments, second_moments = ([0.0] * len(wheels) for _ in range(3))
    for m in range(1, rows + 1):
        a = m * pi / long
        size = sin(a * patch / 2.0) / m
        for n in range(1, columns + 1):
            b = n * pi / short
            total = sum(force * s[m - 1] * t[n - 1] for (_, _, force), (s, t) in zip(wheels, sines, strict=True))
            term = 16.0 / (pi**2 * patch * breadth) * size * sin(b * breadth / 2.0) / n * total
            term /= along * a**4 + 2.0 * twist * a**2 * b**2 + across * b**4
            for k, (s, t) in enumerate(sines):
                part = term * s[m - 1] * t[n - 1]
                sags[k] += part
                first_moments[k] += part * along * (a**2 + nu * b**2)
                second_moments[k] += part * across * (b**2 + nu * a**2)
    share = v["continuity_factor"]
    moment_x, moment_y = share * max(first_moments), share * max(second_moments)
    out = {
        "deflection": max(sags),
        "moment_along": moment_x / 1.0e3,
        "moment_across": moment_y / 1.0e3,
        "stress_along": moment_x / first,
        "stress_across": moment_y / second,
    }
    uses = []
    if v["design_strength"] is not None:
        uses.append(max(out["stress_along"], out["stress_across"]) / v["design_strength"])
    if v["deflection_limit"] is not None:
        uses.append(out["deflection"] / v["deflection_limit"])
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The plate")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wheel loads on aluminium deck plates and panels",
        version="1.0.0",
        summary=(
            "Bending moments, stresses and deflection of an aluminium deck sheet or hollow deck panel under "
            "one or more wheels, as a plate on four hinged edges."
        ),
        keywords=(
            "wheel load aluminium deck plate bending",
            "patch load orthotropic plate aluminum bridge deck",
            "local bending deck sheet between webs wheel",
            "铝合金 桥面板 车轮 局部弯曲",
            "铝桥面 轮载 正交异性板 弯矩",
        ),
        inputs=(
            choice(
                "section",
                (
                    "sheet: plain plate, such as the upper sheet between two webs; panel: hollow or ribbed panel "
                    "with its own stiffnesses (A-5105)."
                ),
                "sheet",
                "panel",
            ),
            positive("length", "Side of the plate along x; for a panel, the direction of the ribs.", "mm", "a"),
            positive("width", "Side of the plate along y.", "mm", "b"),
            positive(
                "patch_length", "Side of the wheel patch along x, after spreading through the surfacing.", "mm", "c_x"
            ),
            positive("patch_width", "Side of the wheel patch along y.", "mm", "c_y"),
            WHEELS,
            positive(
                "impact_factor",
                "Factor for impact and partial safety on the wheel load.",
                "1",
                "φ",
                hard_max=5.0,
                default=1.0,
                default_reason="The wheel loads already hold these factors.",
            ),
            positive("thickness", "sheet: thickness.", "mm", "t", required=False),
            positive(
                "stiffness_along", "panel: bending stiffness along the ribs, per width.", "kN*m", "D_x", required=False
            ),
            positive(
                "stiffness_across",
                "panel: bending stiffness across the ribs, per width, with shear deformation.",
                "kN*m",
                "D_y",
                required=False,
            ),
            positive("stiffness_twist", "panel: twisting stiffness, per width.", "kN*m", "H", required=False),
            positive(
                "modulus_along", "panel: section modulus along the ribs, per width.", "mm**3/mm", "W_x", required=False
            ),
            positive(
                "modulus_across",
                "panel: section modulus across the ribs, per width.",
                "mm**3/mm",
                "W_y",
                required=False,
            ),
            positive(
                "continuity_factor",
                "Factor on the moments for sheets that run on over their supports.",
                "1",
                "c",
                hard_max=1.0,
                default=1.0,
                default_reason="Hinged edges, which is on the safe side at midspan.",
            ),
            positive("design_strength", "Strength for the check of the stress.", "MPa", "f_d", required=False),
            positive("deflection_limit", "Deflection limit.", "mm", "w_lim", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "poisson_ratio",
                "sheet: Poisson ratio.",
                "1",
                "ν",
                hard_max=0.49,
                default=0.3,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
        ),
        outputs=(
            Output("deflection", "Largest deflection under a wheel.", "mm", "w"),
            Output("moment_along", "Largest moment along x, per width.", "kN*m/m", "m_x"),
            Output("moment_across", "Largest moment along y, per width.", "kN*m/m", "m_y"),
            Output("stress_along", "Bending stress along x.", "MPa", "σ_x"),
            Output("stress_across", "Bending stress along y.", "MPa", "σ_y"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "sheet: D_x = D_y = H = E·t³/(12·(1 − ν²)), W_x = W_y = t²/6; panel: ν = 0",
            "α = m·π/a, β = n·π/b",
            "q_mn = 16/(π²·c_x·c_y·m·n)·sin(α·c_x/2)·sin(β·c_y/2)·Σ φ·P_i·sin(α·x_i)·sin(β·y_i)",
            "w_mn = q_mn/(D_x·α⁴ + 2·H·α²·β² + D_y·β⁴)",
            "w = Σ Σ w_mn·sin(α·x)·sin(β·y)",
            "m_x = c·D_x·Σ Σ (α² + ν·β²)·w_mn·sin(α·x)·sin(β·y), m_y likewise",
            "σ_x = m_x/W_x, σ_y = m_y/W_y",
            "U = max(σ_x/f_d; σ_y/f_d; w/w_lim)",
        ),
        assumptions=(
            "All four edges are hinged and do not sink. The wheel load is even over its patch.",
            "Small deflections: no membrane action.",
            ("The results are taken at the middle of each wheel, where the moments are largest or nearly so."),
        ),
        limitations=(
            (
                "Over continuous supports there are also hogging moments. They can govern fatigue at the welds "
                "to the webs."
            ),
            "Bending of the whole bridge adds stresses in the same sheet.",
            "The panel must have strong joints to its neighbours if the width covers several panels.",
        ),
        sources=(
            Source(
                title="Navier series for an orthotropic plate under patch loads (own derivation)",
                license_status="own_derivation",
                note=(
                    "Double sine series of Navier with the patch load expanded into the same series; at least 8 "
                    "terms per patch length are used (compare Timoshenko and Woinowsky-Krieger, Theory of Plates "
                    "and Shells)."
                ),
            ),
        ),
        related=(
            "mechanical/A-5105",
            "mechanical/A-5005",
            "mechanical/G-9202",
        ),
        formula=_formula,
    )
)
