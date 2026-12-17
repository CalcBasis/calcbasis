"""Numbers behind the note "What a small model has to get right to check one pipe".

Prints (1) the count of arithmetic operations in the hand calculation and (2) the size in characters of
what the CalcBasis tools return for the same task. The hand calculation is checked against the engine.

Run from the repository root:  uv run python site/scripts/note_small_models.py
The size of the tool list is not printed here: it is the `tools` array of the gateway's tools/list answer.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (registers the pack)
from calcbasis import api

RUNS = json.loads(
    (
        Path(__file__).resolve().parents[1] / "src/content/notes/what-a-small-model-has-to-get-right.runs.json"
    ).read_text()
)
# One search an agent might make for each of the seven calculations, in the order of the runs.
QUERIES = [
    "pipe dimensions schedule",
    "allowable stress A106",
    "B31.3 quality factor",
    "B31.3 wall thickness",
    "water density viscosity",
    "pipe roughness",
    "pressure drop of a line",
]


def size(obj: object) -> int:
    """Characters of the JSON text a tool call returns."""
    return len(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def hand_calculation() -> tuple[dict[str, int], dict[str, float]]:
    """The task by hand. Every +, -, *, /, power, root and logarithm goes through op() and is counted once."""
    count = 0
    stages: dict[str, int] = {}

    def op(x: float) -> float:
        nonlocal count
        count += 1
        return x

    # Nine values that have to be known from tables: D, t, S, E, W, Y, rho, mu, eps.
    D, t, S, E, W, Y, rho, mu, eps = 168.275, 7.112, 137.9, 1.0, 1.0, 0.4, 943.1, 0.2318, 0.04572
    # Given by the task, and standard gravity.
    P, c, u, Q, L, K, dz, g = 4.0, 1.5, 0.125, 100.0, 200.0, 12.0, 10.0, 9.80665

    start = count
    d = op(D - op(2 * t))
    stages["inside diameter"] = count - start

    start = count
    t_p = op(op(P * D) / op(2 * op(op(op(S * E) * W) + op(P * Y))))
    t_m = op(t_p + c)
    t_min = op(t_m / op(1 - u))
    stages["wall thickness"] = count - start

    start = count
    q_s = op(Q / 3600)
    d_m = op(d / 1000)
    area = op(op(math.pi * op(d_m**2)) / 4)
    v = op(q_s / area)
    stages["velocity"] = count - start

    start = count
    mu_s = op(mu / 1000)
    re = op(op(op(rho * v) * d_m) / mu_s)
    rr = op(eps / d)
    stages["Reynolds number and relative roughness"] = count - start

    start = count
    a = op(rr / 3.7)
    f, iterations = 0.02, 0
    while True:
        iterations += 1
        root = op(math.sqrt(f))
        x = op(-2 * op(math.log10(op(a + op(2.51 / op(re * root))))))
        f_next = op(1 / op(x**2))
        done = abs(f_next - f) / f_next < 5e-4
        f = f_next
        if done:
            break
    stages[f"friction factor, Colebrook, {iterations} iterations from 0.02"] = count - start

    start = count
    q_dyn = op(op(rho * op(v**2)) / 2)
    dp_f = op(op(f * op(L / d_m)) * q_dyn)
    dp_k = op(K * q_dyn)
    dp_z = op(op(rho * g) * dz)
    total = op(op(op(dp_f + dp_k) + dp_z) / 1000)
    stages["pressure drops and total"] = count - start

    return stages, {"minimum_nominal_thickness": t_min, "total_pressure_drop": total, "friction_factor": f}


def main() -> None:
    stages, hand = hand_calculation()
    print("Hand calculation, arithmetic operations:")
    for name, n in stages.items():
        print(f"  {n:3d}  {name}")
    print(f"  {sum(stages.values()):3d}  total, plus 9 values from tables")

    engine: dict[str, float] = {}
    describe = run = 0
    for r in RUNS.values():
        result = api.run_calculation(r["calculation"], r["inputs"])
        assert result["status"] == "ok", result
        engine.update({k: v["value"] for k, v in result["results"].items() if isinstance(v["value"], float)})
        describe += size(api.describe_calculation(r["calculation"]))
        run += size(result)
    for key, value in hand.items():
        assert math.isclose(value, engine[key], rel_tol=1e-4), (key, value, engine[key])
    print("The hand calculation agrees with the engine to 4 digits.")

    wide = sum(size(api.search_calculations(q)) for q in QUERIES)
    narrow = sum(size(api.search_calculations(q, limit=3)) for q in QUERIES)
    print("Tool answers, characters:")
    print(f"  {wide:7d}  7 searches, default limit of 10")
    print(f"  {narrow:7d}  7 searches, limit 3")
    print(f"  {describe:7d}  7 describe_calculation")
    print(f"  {run:7d}  7 run_calculation")


if __name__ == "__main__":
    main()
