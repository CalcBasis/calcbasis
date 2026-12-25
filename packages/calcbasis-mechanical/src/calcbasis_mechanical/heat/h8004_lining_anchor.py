"""mechanical/H-8004 — metal anchor in a furnace lining."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-8004"


ANCHOR = own(
    "Anchor in a lining with an even gradient",
    "Derived from Fourier's law for a cell of lining around the anchor, by separation of variables with modified "
    "Bessel functions, coupled to a rod whose temperature is even over its section; compared with a finite volume "
    "solution.",
)
WAVES, FINE = 24, 200


def _spread(x: float, ratio: float) -> float:
    """−F'(x)/F(x) of F = K_0(x) + ratio·I_0(x), where ratio = K_1/I_1 at the insulated edge of the cell."""
    if x > 8.0:
        return 1.0 + 0.5 / x - 0.125 / x**2 + 0.125 / x**3
    k0, k1 = _k(x)
    i0 = i1 = 0.0
    term = 1.0
    for j in range(40):
        i0 += term
        i1 += term * x / 2.0 / (j + 1)
        term *= (x / 2.0 / (j + 1)) ** 2
    return (k1 - ratio * i1) / (k0 + ratio * i0)


def _k(x: float) -> tuple[float, float]:
    """K_0 and K_1 from their integral; the trapezoidal rule converges very fast here."""
    k0 = k1 = 0.0
    for j in range(200):
        t = 0.1 * j
        c = math.cosh(t)
        if x * c > 700.0:
            break
        f = math.exp(-x * c) * (0.05 if j == 0 else 0.1)
        k0, k1 = k0 + f, k1 + f * c
    return k0, k1


def _edge(x: float) -> float:
    """K_1/I_1 at the insulated edge of the cell."""
    if x > 18.0:
        return 0.0
    i1 = term = x / 2.0
    for j in range(1, 60):
        term *= (x / 2.0) ** 2 / (j * (j + 1))
        i1 += term
    return _k(x)[1] / i1


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Symmetric positive definite equations by elimination."""
    n = len(b)
    for i in range(n):
        for j in range(i + 1, n):
            f = a[j][i] / a[i][i]
            for m in range(i, n):
                a[j][m] -= f * a[i][m]
            b[j] -= f * b[i]
    for i in reversed(range(n)):
        b[i] = (b[i] - sum(a[i][m] * b[m] for m in range(i + 1, n))) / a[i][i]
    return b


def _formula(v, ctx):
    hot, shell = v["hot_face"], v["shell_temperature"]
    d, length, r = v["lining_thickness"] / 1000.0, v["anchor_length"] / 1000.0, v["anchor_diameter"] / 2000.0
    ka, k = v["anchor_conductivity"], v["lining_conductivity"]
    if hot <= shell:
        raise scope_error(CALC_ID, "the hot face is not hotter than the shell.", "Check the temperatures.")
    if length > 0.98 * d:
        raise scope_error(CALC_ID, "the anchor reaches to the hot face.", "The tip has to be covered.")
    if ka <= k:
        raise scope_error(CALC_ID, "the anchor conducts no better than the lining.", "Check the conductivities.")
    if length < 4.0 * r:
        raise scope_error(CALC_ID, "the anchor is shorter than two diameters.", "It is no slender rod.")
    cell = 1.0 / math.sqrt(math.pi * v["anchor_density"])
    if cell < 5.0 * r:
        raise scope_error(CALC_ID, "the anchors take more than 4 % of the area.", "They are too dense.")
    area = math.pi * r * r
    slope = (hot - shell) / d
    waves = [math.pi * n / d for n in range(1, FINE + 1)]
    # heat that a wave of the temperature along the anchor drives into its cell of lining
    drawn = [math.pi * r * k * w * _spread(w * r, _edge(w * cell)) * d for w in waves]

    def tip(x):
        """Tip temperature: sine waves and one function with a bend at the tip, by the method of Ritz."""
        bend = 1.0 / x + 1.0 / (d - x)
        sines = [math.sin(w * x) for w in waves]
        shares = [2.0 / (d * w * w) * bend * s for w, s in zip(waves, sines, strict=True)]
        rows = []
        for n in range(WAVES):
            wn = waves[n]
            row = []
            for m in range(WAVES):
                wm = waves[m]
                both = (
                    x / 2.0 + math.sin(2.0 * wn * x) / (4.0 * wn)
                    if n == m
                    else math.sin((wn - wm) * x) / (2.0 * (wn - wm)) + math.sin((wn + wm) * x) / (2.0 * (wn + wm))
                )
                row.append(area * (ka - k) * wn * wm * both + (area * k * wn * wn * d / 2.0 + drawn[n]) * (n == m))
            row.append(area * sines[n] * ((ka - k) / x + k * bend) + drawn[n] * shares[n])
            rows.append(row)
        corner = area * (ka / x + k / (d - x)) + sum(q * s * s for q, s in zip(drawn, shares, strict=True))
        rows.append([row[-1] for row in rows] + [corner])
        load = [-slope * area * (ka - k) * s for s in (*sines[:WAVES], 1.0)]
        found = _solve(rows, load)
        return shell + slope * x + found[-1] + sum(a * s for a, s in zip(found[:WAVES], sines[:WAVES], strict=True))

    t_tip = tip(length)
    each = (ka - k) * area * (t_tip - shell) / d
    plain, added = k * slope, v["anchor_density"] * each
    out = {
        "tip_temperature": t_tip,
        "lining_at_tip": shell + slope * length,
        "heat_per_anchor": each,
        "added_flux": added,
        "plain_flux": plain,
        "added_share": added / plain,
    }
    limit = v["tip_limit"]
    if limit is not None:
        if t_tip > limit:
            ctx.warn("tip_too_hot", "The tip passes the limit of the alloy: shorten the anchor or take a better alloy.")
        low, high = 4.0 * r, 0.98 * d
        if limit <= tip(low):
            raise scope_error(CALC_ID, "even a very short anchor passes tip_limit.", "Take a better alloy.")
        if tip(high) > limit:
            for _ in range(22):
                middle = (low + high) / 2.0
                low, high = (middle, high) if tip(middle) < limit else (low, middle)
        else:
            low = high
        out |= {"longest_anchor": low * 1000.0, "cover_needed": (d - low) * 1000.0}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Refractory anchors: tip temperature and added heat loss",
        version="1.0.0",
        summary=(
            "Temperature of the tip of a metal anchor or stud that is welded to the shell and ends inside a "
            "lining, the heat it adds, and the cover it needs so that the tip stays below the limit of its alloy."
        ),
        keywords=(
            "refractory anchor tip temperature",
            "anchor heat loss",
            "V anchor lining",
            "stud welded anchor temperature",
            "thermal bridge furnace lining",
            "炉衬锚固件温度",
            "锚固钉尖端温度",
            "耐火衬里锚固钉",
            "锚固件热桥",
            "抓钉散热",
        ),
        inputs=(
            temperature("hot_face", "Temperature of the hot face of the lining.", "t_h"),
            temperature("shell_temperature", "Temperature of the shell.", "t_s"),
            positive("lining_thickness", "Thickness of the lining.", "mm", "d"),
            positive("anchor_length", "Length of the anchor from the shell into the lining.", "mm", "l"),
            positive(
                "anchor_diameter", "Diameter of the anchor, or that of a circle of the same section.", "mm", "D_a"
            ),
            positive("anchor_density", "Number of anchor legs per area of shell.", "1/m**2", "n"),
            positive("anchor_conductivity", "Conductivity of the anchor.", "W/(m*K)", "k_a"),
            positive("lining_conductivity", "Mean conductivity of the lining.", "W/(m*K)", "k"),
            temperature("tip_limit", "Highest temperature the alloy may see.", "t_l", required=False),
        ),
        outputs=(
            Output("tip_temperature", "Temperature of the tip.", "degC", "t_t"),
            Output(
                "lining_at_tip",
                "Temperature of the lining at the depth of the tip, away from the anchor.",
                "degC",
                "t_x",
            ),
            Output("heat_per_anchor", "Heat an anchor leg leads to the shell beyond that of the lining.", "W", "Q_a"),
            Output("added_flux", "Heat flux the anchors add.", "W/m**2", "q_a"),
            Output("plain_flux", "Heat flux of the lining without anchors.", "W/m**2", "q_0"),
            Output("added_share", "Added heat over that of the plain lining.", "1", "x_a"),
            Output("longest_anchor", "Longest anchor that keeps the tip at its limit.", "mm", "l_m"),
            Output("cover_needed", "Lining over the tip for that length.", "mm", "c"),
        ),
        formulas=(
            "T(r, z) in the lining: ∇²T = 0, T(z = 0) = t_s, T(z = d) = t_h, no heat through r_c = 1/√(π·n)",
            (
                "t = t_s + G·z + Σ a_j·sin(λ_j·z)·F_j(r)/F_j(r_a), λ_j = j·π/d, F_j = K_0(λ_j·r) + "
                "I_0(λ_j·r)·K_1(λ_j·r_c)/I_1(λ_j·r_c), r_a = D_a/2"
            ),
            "rod: (k_x·π·r_a²·t′)′ = 2·π·r_a·k·Σ a_j·λ_j·sin(λ_j·z)·(−F_j′/F_j), k_x = k_a up to z = l, then k",
            "G = (t_h − t_s)/d, t_x = t_s + G·l, t_t = t(l)",
            "Q_a = (k_a − k)·π·r_a²·(t_t − t_s)/d",
            "q_0 = k·G, q_a = n·Q_a, x_a = q_a/q_0",
            "l_m: t_t(l_m) = t_l, c = d − l_m",
        ),
        assumptions=(
            "Each anchor has a round cell of lining of its own; shell and hot face keep their temperatures.",
            "The temperature is even over the section of the anchor, and lining and anchor are in full contact.",
        ),
        limitations=(
            (
                "One layer of lining. With backup insulation use the layer in which most of the anchor lies, or "
                "calculate each layer."
            ),
            "A V or Y anchor counts as two legs. Coatings and caps on the tip are not counted.",
            "Cracks along the anchor let hot gas in: the tip can then be much hotter.",
        ),
        sources=(ANCHOR,),
        related=(
            "mechanical/H-8001",
            "mechanical/H-1007",
            "mechanical/H-1306",
            "mechanical/H-5103",
        ),
        formula=_formula,
    )
)
