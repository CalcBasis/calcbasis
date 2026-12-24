"""mechanical/H-4004 — radiation in an enclosure of several grey surfaces."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-4004"


MOST = 8
UNKNOWN = -273.15


def solve(matrix: list[list[float]], right: list[float]) -> list[float] | None:
    """Gaussian elimination with row exchange; None when the matrix is singular."""
    n = len(right)
    rows = [[*line, value] for line, value in zip(matrix, right, strict=True)]
    for i in range(n):
        best = max(range(i, n), key=lambda r: abs(rows[r][i]))
        if abs(rows[best][i]) < 1e-14:
            return None
        rows[i], rows[best] = rows[best], rows[i]
        for r in range(i + 1, n):
            factor = rows[r][i] / rows[i][i]
            rows[r] = [a - factor * b for a, b in zip(rows[r], rows[i], strict=True)]
    result = [0.0] * n
    for i in reversed(range(n)):
        result[i] = (rows[i][n] - sum(rows[i][j] * result[j] for j in range(i + 1, n))) / rows[i][i]
    return result


def _formula(v, ctx):
    rows = v["surfaces"]
    n = len(rows)
    factors = []
    for i, row in enumerate(rows, 1):
        if row["temperature"] > UNKNOWN and row["heat_flow"] != 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: surface {i} has both a temperature and a heat flow.",
                hint="One follows from the other: leave one out.",
            )
        line = [row[f"to_{j}"] for j in range(1, MOST + 1)]
        total = sum(line)
        if any(line[n:]) or abs(total - 1.0) > 0.01:
            raise scope_error(
                CALC_ID,
                f"the view factors of surface {i} to the {n} surfaces add up to {sum(line[:n]):.4g}, not to 1.",
                "Close the space: an opening is a black surface with the temperature behind it.",
            )
        factors.append([f / total for f in line[:n]])
    if all(row["temperature"] <= UNKNOWN for row in rows):
        raise CalcError(
            "missing_input", f"{CALC_ID}: one surface at least needs a temperature.", hint="Give one of them."
        )
    matrix, right = [], []
    for i, row in enumerate(rows):
        known = row["temperature"] > UNKNOWN
        reflected = 1.0 - row["emissivity"] if known else 1.0
        matrix.append([(1.0 if i == j else 0.0) - reflected * factors[i][j] for j in range(n)])
        right.append(
            row["emissivity"] * emissive_power(row["temperature"]) if known else row["heat_flow"] / row["area"]
        )
    radiosity = solve(matrix, right)
    if radiosity is None:
        raise scope_error(
            CALC_ID, "some surfaces see none with a known temperature.", "Give one of them a temperature."
        )
    worst, out = 0.0, {}
    for i, row in enumerate(rows):
        area, e = row["area"], row["emissivity"]
        flux = radiosity[i] - sum(f * b for f, b in zip(factors[i], radiosity, strict=True))
        known = row["temperature"] > UNKNOWN
        if not known:
            flux = row["heat_flow"] / area
        power = radiosity[i] + (1.0 - e) / e * flux
        if not known and power < 0.0:
            raise scope_error(CALC_ID, f"surface {i + 1} cannot take up that much heat.", "Reduce its heat flow.")
        out[f"heat_flow_{i + 1}"], out[f"radiosity_{i + 1}"] = area * flux, radiosity[i]
        out[f"temperature_{i + 1}"] = row["temperature"] if known else temperature_of(power)
        for j in range(i):
            other = rows[j]["area"]
            worst = max(worst, abs(area * factors[i][j] - other * factors[j][i]) / min(area, other))
    out["largest_mismatch"] = worst
    if worst > 0.01:
        ctx.warn("reciprocity", "A_i·F_ij and A_j·F_ji differ by more than 1 %: check the view factors.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiation in an enclosure of up to eight grey surfaces",
        version="1.0.0",
        summary=(
            "Heat flow and temperature of every surface of a closed space whose walls exchange radiation, each "
            "wall with a given temperature or a given heat flow, insulated walls included: furnaces, ovens, "
            "ducts, rooms, spacecraft boxes."
        ),
        keywords=(
            "net radiation method enclosure",
            "radiosity matrix",
            "multi-surface enclosure radiation",
            "furnace enclosure heat balance",
            "grey diffuse surfaces view factor matrix",
            "净辐射法",
            "有效辐射 矩阵",
            "多表面封闭腔辐射",
            "炉膛辐射换热 多表面",
            "灰体封闭腔",
        ),
        inputs=(
            Param(
                "surfaces",
                "All surfaces of the enclosure in order. An opening enters as a black surface with the temperature behind it.",
                kind="table",
                fields=(
                    positive("area", "Area of the surface.", "m**2", "A_i"),
                    emissivity("emissivity", "Emissivity of the surface.", "ε_i"),
                    temperature(
                        "temperature",
                        "Its temperature, when known.",
                        "t_i",
                        required=False,
                        default=UNKNOWN,
                        default_reason="absolute zero stands for not known: the surface then follows its heat flow",
                    ),
                    Param(
                        "heat_flow",
                        "Heat fed to the surface from behind, when its temperature is not known.",
                        unit="W",
                        symbol="Q_i",
                        required=False,
                        default=0.0,
                        default_reason="an insulated wall",
                    ),
                    *(
                        fraction(
                            f"to_{j}",
                            f"View factor from this surface to surface {j}.",
                            f"F_i{j}",
                            required=False,
                            default=0.0,
                            default_reason="the surfaces do not see each other",
                        )
                        for j in range(1, MOST + 1)
                    ),
                ),
                min_rows=2,
                max_rows=MOST,
            ),
        ),
        outputs=(
            *(
                Output(f"heat_flow_{i}", f"Net heat that surface {i} gives off.", "W", f"Q_{i}")
                for i in range(1, MOST + 1)
            ),
            *(Output(f"temperature_{i}", f"Temperature of surface {i}.", "degC", f"t_{i}") for i in range(1, MOST + 1)),
            *(
                Output(f"radiosity_{i}", f"Radiosity of surface {i}: emitted and reflected.", "W/m**2", f"B_{i}")
                for i in range(1, MOST + 1)
            ),
            Output(
                "largest_mismatch", "Greatest departure of A_i·F_ij from A_j·F_ji, over the smaller area.", "1", "x_r"
            ),
        ),
        formulas=(
            "B_i = ε_i·σ·T_i⁴ + (1 − ε_i)·Σ_j F_ij·B_j for a known temperature",
            "B_i = Q_i/A_i + Σ_j F_ij·B_j for a known heat flow",
            "Q_i = A_i·(B_i − Σ_j F_ij·B_j)",
            "σ·T_i⁴ = B_i + (1 − ε_i)·Q_i/(ε_i·A_i)",
            "Σ_j F_ij = 1, A_i·F_ij = A_j·F_ji",
        ),
        assumptions=(
            "The surfaces are grey and diffuse; each has one temperature and an even radiosity.",
            "The gas between them neither absorbs nor moves heat.",
        ),
        limitations=(
            "At least one surface needs a temperature.",
            "The view factors of each row must add up to 1 within 1 %; they are then scaled to 1.",
        ),
        sources=(AHTT_ENCLOSURE,),
        related=(
            "mechanical/V-9017",
            "mechanical/H-4005",
            "mechanical/H-4101",
            "mechanical/H-4102",
            "mechanical/H-4104",
        ),
        formula=_formula,
    )
)
