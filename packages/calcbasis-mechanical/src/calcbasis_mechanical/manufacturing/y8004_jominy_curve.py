"""mechanical/Y-8004 — jominy hardness curve from the ideal diameter."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HARDENABILITY

CALC_ID = "mechanical/Y-8004"


# distance in mm, last ideal diameter in mm at which the factor still falls, factors of D_I^0 to D_I^5
DIVIDERS = (
    (3.0, 50.0, (0.170547, 0.173925, -0.0109281, 3.13863e-4, -4.32086e-6, 2.31674e-8)),
    (5.0, 95.0, (3.03987, -0.0855161, 0.00138048, -9.98717e-6, 2.64963e-8, 5.46044e-12)),
    (7.0, 125.0, (4.32366, -0.134451, 0.00228151, -1.96250e-5, 8.35338e-8, -1.38456e-10)),
    (9.0, 140.0, (4.46324, -0.0992003, 0.00119387, -7.40686e-6, 2.26087e-8, -2.46815e-11)),
    (11.0, 150.0, (4.40915, -0.0792024, 6.74319e-4, -1.97223e-6, -3.21758e-9, 2.08025e-11)),
    (13.0, 150.0, (4.60261, -0.0820023, 7.18416e-4, -2.52800e-6, 2.30089e-10, 1.25368e-11)),
    (15.0, 160.0, (5.01595, -0.0957696, 9.56240e-4, -4.62213e-6, 8.92787e-9, -8.74859e-13)),
    (20.0, 180.0, (5.51133, -0.104310, 1.15299e-3, -7.51801e-6, 2.75126e-8, -4.3110e-11)),
    (25.0, 180.0, (6.15369, -0.127486, 1.57885e-3, -1.12233e-5, 4.21359e-8, -6.42460e-11)),
    (30.0, 180.0, (7.16001, -0.171328, 2.42820e-3, -1.91259e-5, 7.67320e-8, -1.21571e-10)),
    (35.0, 180.0, (8.46964, -0.229424, 3.54915e-3, -2.97166e-5, 1.24831e-7, -2.0543e-10)),
    (40.0, 180.0, (9.13657, -0.252296, 3.94419e-3, -3.33383e-5, 1.41462e-7, -2.35541e-10)),
    (45.0, 180.0, (8.84696, -0.223317, 3.25787e-3, -2.62930e-5, 1.08190e-7, -1.76244e-10)),
    (50.0, 180.0, (8.10202, -0.171039, 2.12643e-3, -1.52754e-5, 5.78179e-8, -8.79890e-11)),
)


def _formula(v, ctx):
    c, diameter = v["carbon"], v["ideal_diameter"]
    end = 33.087 + 50.723 * c + 33.662 * c**2 - 2.7048 * c**3 - 107.02 * c**4 + 43.523 * c**5
    curve = [(1.5, end)]
    for distance, last, factors in DIVIDERS:
        divider = 1.0 if diameter > last else sum(f * diameter**k for k, f in enumerate(factors))
        curve.append((distance, min(end / max(1.0, divider), curve[-1][1])))
    out = {"end_hardness": end}
    out |= {f"hardness_{d:.0f}": h for d, h in curve if d in (5.0, 9.0, 15.0, 25.0, 40.0, 50.0)}
    if v["distance"] is not None:
        x = v["distance"]
        i = next(k for k in range(1, len(curve)) if x <= curve[k][0])
        (x0, h0), (x1, h1) = curve[i - 1], curve[i]
        out["hardness_at_distance"] = h0 + (h1 - h0) * (x - x0) / (x1 - x0)
    if min(h for _, h in curve) < 20.0:
        ctx.warn("below_scale", "Values below 20 HRC are outside the Rockwell C scale and only show the trend.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jominy hardness curve from the ideal diameter",
        version="1.0.0",
        summary="Hardness along the end-quench bar from the carbon and the ideal critical diameter of a steel without boron, and at one distance of choice.",
        keywords=(
            "Jominy",
            "end quench test",
            "hardenability curve",
            "hardness at distance",
            "端淬试验",
            "淬透性曲线",
            "Jominy 曲线",
            "距淬火端距离",
        ),
        inputs=(
            Param("carbon", "Carbon.", unit="percent", symbol="C", hard_max=0.7, hard_min=0.1),
            Param("ideal_diameter", "Ideal critical diameter.", unit="mm", symbol="D_I", hard_max=177.8, hard_min=25.4),
            Param(
                "distance",
                "Distance from the quenched end for one more value.",
                unit="mm",
                symbol="x",
                required=False,
                hard_max=50.0,
                hard_min=1.5,
            ),
        ),
        outputs=(
            Output("end_hardness", "Rockwell C hardness at 1.5 mm, the hardness of martensite.", "1", "J_0"),
            Output("hardness_5", "Rockwell C hardness at 5 mm.", "1", "J_5"),
            Output("hardness_9", "Rockwell C hardness at 9 mm.", "1", "J_9"),
            Output("hardness_15", "Rockwell C hardness at 15 mm.", "1", "J_15"),
            Output("hardness_25", "Rockwell C hardness at 25 mm.", "1", "J_25"),
            Output("hardness_40", "Rockwell C hardness at 40 mm.", "1", "J_40"),
            Output("hardness_50", "Rockwell C hardness at 50 mm.", "1", "J_50"),
            Output("hardness_at_distance", "Rockwell C hardness at the distance given.", "1", "J_x"),
        ),
        formulas=(
            "J_0 = 33.087 + 50.723·C + 33.662·C² − 2.7048·C³ − 107.02·C⁴ + 43.523·C⁵",
            "J_x = J_0/f_x, f_x = Σ c_k·D_I^k ≥ 1 for each distance",
        ),
        assumptions=(
            "The hardness at 1.5 mm is that of a structure of martensite only.",
            "Between the tabulated distances the hardness follows a straight line.",
            "Past the smallest value of a dividing factor the bar is taken as fully hard at that distance.",
        ),
        limitations=(
            "Not for boron steel.",
            "For 0.10 to 0.70 % carbon and ideal diameters of 25.4 to 177.8 mm.",
            "Measured curves of one heat differ by several HRC; for acceptance use the test.",
        ),
        sources=(HARDENABILITY,),
        related=(
            "mechanical/Y-8003",
            "mechanical/Y-8005",
            "mechanical/M-1102",
        ),
        formula=_formula,
    )
)
