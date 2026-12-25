"""mechanical/H-7205 — solar radiation through slats."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, gb50176, own, positive, scope_error

CALC_ID = "mechanical/H-7205"


GB_LOUVRE = gb50176(
    "Clauses 9.1.4 and C.10.1 to C.10.5",
    "Read for the balance of the light between the slats, the direct share and the shading coefficient of louvres.",
)
STRINGS = own(
    "View factors between strips of two parallel slats and share of the sunlit part",
    "Derived with crossed strings for long strips and from the path of the sun rays; the code leaves both to the user.",
)


def _strings(a, b, c, d) -> float:
    """Exchange length between the line a-b and the line c-d, with a facing c and b facing d."""
    return max(0.0, (math.dist(a, d) + math.dist(b, c) - math.dist(a, c) - math.dist(b, d)) / 2.0)


def _solve(matrix: list[list[float]], columns: list[list[float]]) -> list[list[float]]:
    """Gauss elimination; the diagonal dominates, so no exchange of rows is needed."""
    n, m = len(matrix), len(columns)
    rows = [matrix[i] + [c[i] for c in columns] for i in range(n)]
    for i in range(n):
        pivot = rows[i]
        for j in range(i + 1, n):
            f = rows[j][i] / pivot[i]
            if f:
                rows[j] = [x - f * y for x, y in zip(rows[j], pivot, strict=True)]
    out = [[0.0] * n for _ in range(m)]
    for i in reversed(range(n)):
        for c in range(m):
            known = sum(rows[i][j] * out[c][j] for j in range(i + 1, n))
            out[c][i] = (rows[i][n + c] - known) / rows[i][i]
    return out


def _formula(v, ctx):
    n, w = int(v["strips"]), v["slat_width"] / v["slat_spacing"]  # lengths over the spacing
    phi, psi = math.radians(v["slat_angle"]), math.radians(v["profile_angle"])
    edge = [(w * i / n * math.cos(phi), w * i / n * math.sin(phi)) for i in range(n + 1)]
    lower, upper = edge, [(x, y + 1.0) for x, y in edge]  # upper face of one slat and lower face of the next
    across = [[_strings(lower[i], lower[i + 1], upper[j], upper[j + 1]) for j in range(n)] for i in range(n)]
    outside = [_strings(lower[i], lower[i + 1], lower[0], upper[0]) for i in range(n)]
    outside_b = [_strings(upper[i], upper[i + 1], upper[0], lower[0]) for i in range(n)]
    inside = [_strings(lower[i + 1], lower[i], lower[n], upper[n]) for i in range(n)]
    inside_b = [_strings(upper[i + 1], upper[i], upper[n], lower[n]) for i in range(n)]
    through = _strings(lower[0], upper[0], lower[n], upper[n])
    size, rf, rb, ts = w / n, v["upper_reflectance"], v["lower_reflectance"], v["slat_transmittance"]
    if max(rf, rb) + ts > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID,
            "the slats give off more light than they get.",
            "Reflectance and transmittance add up to 1 at most.",
        )
    # light on each strip per width of the opening; first the upper faces, then the lower ones
    slope = math.sin(phi + psi)
    direct = max(0.0, 1.0 - w * abs(slope) / math.cos(psi))
    lit = min(w, math.cos(psi) / abs(slope)) if abs(slope) > 1e-12 else w
    sunny = [(1.0 - direct) * max(0.0, min(lit, (i + 1) * size) - i * size) / lit for i in range(n)]
    dark = [0.0] * n
    sun = sunny + dark if slope > 0.0 else dark + sunny
    matrix = [[1.0 if i == j else 0.0 for j in range(2 * n)] for i in range(2 * n)]
    for i in range(n):
        for j in range(n):
            f = across[i][j] / size
            matrix[i][n + j] -= rb * f
            matrix[i][j] -= ts * f
            f = across[j][i] / size
            matrix[n + i][j] -= rf * f
            matrix[n + i][n + j] -= ts * f
    result = []
    for e in _solve(matrix, [outside + outside_b, sun]):
        up = [e[i] * rf + e[n + i] * ts for i in range(n)]
        down = [e[i] * ts + e[n + i] * rb for i in range(n)]
        result.append(
            (
                sum(up[i] * inside[i] + down[i] * inside_b[i] for i in range(n)) / size,
                sum(up[i] * outside[i] + down[i] * outside_b[i] for i in range(n)) / size,
            )
        )
    (diffuse, diffuse_back), (scattered, back) = result
    diffuse += through
    out = {
        "direct_direct": direct,
        "direct_diffuse": scattered,
        "direct_reflected": back,
        "direct_absorbed": max(0.0, 1.0 - direct - scattered - back),
        "diffuse_transmittance": diffuse,
        "diffuse_reflectance": diffuse_back,
        "diffuse_absorbed": max(0.0, 1.0 - diffuse - diffuse_back),
    }
    beam, sky = v["direct_irradiance"], v["diffuse_irradiance"]
    if (beam is None) != (sky is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the shading coefficient needs both irradiances.", hint="Give both or none."
        )
    if beam is not None:
        if beam + sky <= 0.0:
            raise scope_error(CALC_ID, "there is no sunlight.", "Give a direct or diffuse irradiance above 0.")
        out["transmitted"] = beam * (direct + scattered) + sky * diffuse
        out["shading_coefficient"] = out["transmitted"] / (beam + sky)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Louvres and blinds: solar radiation let through and reflected (GB 50176)",
        version="1.0.0",
        summary=(
            "Share of direct and diffuse sunlight that passes a set of flat parallel slats, straight and after "
            "reflection between them, the share thrown back, and the shading coefficient of the louvres to the "
            "Chinese code."
        ),
        keywords=(
            "louvre solar transmittance",
            "venetian blind transmittance",
            "slat angle shading",
            "external louver shading coefficient",
            "GB 50176 louvre shading",
            "sun shading slats reflection",
            "百叶遮阳系数",
            "百叶透射比",
            "百叶遮阳计算",
            "外遮阳百叶",
            "GB 50176 附录C.10",
            "叶片角度 遮阳",
        ),
        inputs=(
            positive("slat_width", "Width of the slats.", "mm", "w"),
            positive("slat_spacing", "Distance between the slats, measured in the plane of the louvres.", "mm", "s"),
            Param(
                "slat_angle",
                "Angle of the slats to the normal of the louvres; positive when the outer edge is the lower one.",
                unit="deg",
                symbol="φ",
                hard_min=-85.0,
                hard_max=85.0,
            ),
            Param(
                "profile_angle",
                "Height of the sun seen in a plane across the slats: tan ψ = tan(altitude)/cos(azimuth to the normal).",
                unit="deg",
                symbol="ψ",
                hard_min=-85.0,
                hard_max=85.0,
            ),
            fraction(
                "upper_reflectance", "Solar reflectance of the face of the slats that looks up or outwards.", "ρ_f"
            ),
            fraction("lower_reflectance", "Solar reflectance of the other face.", "ρ_b"),
            fraction(
                "slat_transmittance",
                "Solar transmittance of the slats themselves.",
                "τ_s",
                default=0.0,
                default_reason="opaque slats",
            ),
            Param(
                "direct_irradiance",
                "Direct sunlight on the plane of the opening.",
                unit="W/m**2",
                symbol="I_D",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "diffuse_irradiance",
                "Diffuse sunlight on the plane of the opening.",
                unit="W/m**2",
                symbol="I_d",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "strips",
                "Number of strips into which each slat is cut.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                hard_max=40.0,
                whole=True,
                default=20.0,
                default_reason="more strips change the result by less than 1 %",
            ),
        ),
        outputs=(
            Output("direct_direct", "Direct sunlight that passes without touching a slat.", "1", "τ_DD"),
            Output("direct_diffuse", "Direct sunlight that gets in after reflection.", "1", "τ_Dd"),
            Output("direct_reflected", "Direct sunlight that is thrown back.", "1", "ρ_D"),
            Output("direct_absorbed", "Direct sunlight taken up by the slats.", "1", "α_D"),
            Output("diffuse_transmittance", "Diffuse sunlight that gets in.", "1", "τ_d"),
            Output("diffuse_reflectance", "Diffuse sunlight that is thrown back.", "1", "ρ_d"),
            Output("diffuse_absorbed", "Diffuse sunlight taken up by the slats.", "1", "α_d"),
            Output("transmitted", "Solar radiation behind the louvres.", "W/m**2", "E_τ"),
            Output("shading_coefficient", "Shading coefficient of the louvres.", "1", "SC"),
        ),
        formulas=(
            "τ_DD = max(0, 1 − w·|sin(ψ + φ)|/(s·cos ψ)) (C.10.2)",
            "E_fi = Σ_n (E_fn·τ_s + E_bn·ρ_b)·F_bn,fi + E_fi0 (C.10.1-5)",
            "E_bi = Σ_n (E_fn·ρ_f + E_bn·τ_s)·F_fn,bi + E_bi0 (C.10.1-6)",
            "F_pq from crossed and uncrossed strings between the strips",
            "τ = Σ_n (E_fn·τ_s + E_bn·ρ_b)·F_bn,in + Σ_n (E_fn·ρ_f + E_bn·τ_s)·F_fn,in + F_out,in (C.10.1-2)",
            "ρ = Σ_n (E_fn·τ_s + E_bn·ρ_b)·F_bn,out + Σ_n (E_fn·ρ_f + E_bn·τ_s)·F_fn,out (C.10.1-4)",
            "α = 1 − τ − ρ, for direct light τ = τ_DD + τ_Dd",
            "E_τ = I_D·(τ_DD + τ_Dd) + I_d·τ_d (C.10.4), SC = E_τ/(I_D + I_d) (9.1.4)",
        ),
        assumptions=(
            (
                "Long flat thin slats of one width, one spacing and one angle; every space between two slats is like "
                "the next."
            ),
            (
                "The slats reflect and let through light evenly in all directions; diffuse light comes evenly from "
                "all directions in front of the louvres."
            ),
            (
                "E_f0 and E_b0 are the light that reaches a strip straight from outside: a share of the diffuse "
                "light, or the direct light on the part of the slat that the sun reaches."
            ),
        ),
        limitations=(
            "Shiny slats throw the light on in one direction; curved slats let through a little less.",
            "The heat that the warm slats give off to the inside is not part of these values.",
            "With the louvres in front of glass the light reflected between glass and slats is left out.",
        ),
        sources=(
            GB_LOUVRE,
            STRINGS,
        ),
        related=(
            "mechanical/H-7006",
            "mechanical/H-7203",
            "mechanical/H-7204",
        ),
        formula=_formula,
    )
)
