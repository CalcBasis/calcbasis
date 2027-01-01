"""Run a calculation: validate inputs, check applicability, compute, build the audit trail."""

from __future__ import annotations

import difflib
import hashlib
import json
import math
from collections.abc import Mapping
from typing import Any

from . import editions, errors, threads, units
from ._version import DISCLAIMER, ENGINE_VERSION
from .errors import CalcError
from .model import MAX_LISTED_CHOICES, Calculation, Context, Param
from .registry import Registry, default_registry


def result_hash(calc: Calculation, canonical_inputs: Mapping[str, Any]) -> str:
    """Hash of calculation id, version and canonical inputs (PRD section 13).

    Same inputs and same version always give the same hash, so an auditor can
    re-run the calculation and confirm they are looking at the same result.
    """
    payload = json.dumps(
        {"calculation": calc.id, "version": calc.version, "inputs": dict(canonical_inputs)},
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _range_text(param: Param, lo: float | None, hi: float | None, exclusive_lo: bool = False) -> str:
    unit = "" if param.unit == units.DIMENSIONLESS else f" {param.unit}"
    if lo is not None and hi is not None:
        return f"{'>' if exclusive_lo else '≥'} {lo:g}{unit} and ≤ {hi:g}{unit}"
    if lo is not None:
        return f"{'>' if exclusive_lo else '≥'} {lo:g}{unit}"
    return f"≤ {hi:g}{unit}"


def _related_taking(calc: Calculation, names: list[str], registry: Registry) -> list[Calculation]:
    """Related calculations that do have all the inputs this one does not know."""
    known = set(registry.ids())
    related = [registry.get(calc_id) for calc_id in calc.related if calc_id in known]
    return [other for other in related if set(names) <= {p.name for p in other.inputs}]


def _read_thread_sizes(
    calc: Calculation, raw_inputs: Mapping[str, Any], problems: list[CalcError]
) -> tuple[dict[str, Any], dict[str, str]]:
    """Turn thread sizes ("M12", "M12x1.5") into a diameter and a pitch.

    Returns the inputs with the quantities in their place and, per input that came from one, the size as it was
    written. An input whose thread size cannot be used is left out of the former and kept in the latter.
    """
    inputs = dict(raw_inputs)
    written: dict[str, str] = {}
    for param in calc.inputs:
        if not param.metric_thread:
            continue
        try:
            size = threads.find_size(inputs.get(param.name), param=param.name)
            if size is None:
                continue
            diameter, pitch = threads.parse_size(size, param=param.name)
            if pitch is not None:
                _take_thread_pitch(calc, param, size, diameter, pitch, inputs, written)
        except CalcError as problem:
            problems.append(problem)
            inputs.pop(param.name)
            written[param.name] = ""
            continue
        inputs[param.name] = {"value": diameter, "unit": threads.UNIT}
        written[param.name] = size
    return inputs, written


def _take_thread_pitch(
    calc: Calculation,
    param: Param,
    size: str,
    diameter: float,
    pitch: float,
    inputs: dict[str, Any],
    written: dict[str, str],
) -> None:
    """Use the pitch of a thread size, or refuse it when the calculation would ignore it or has another one."""
    target = param.thread_pitch_input
    if target is None:
        if pitch != threads.coarse_pitch(diameter):
            raise CalcError(
                errors.INVALID_VALUE,
                f'Input "{param.name}": {calc.id} does not take a thread pitch, so "{size}" cannot be used as written.',
                hint=f'Write "M{diameter:g}" if the diameter is all this needs. A method for coarse threads does '
                "not hold for a fine one.",
                details={"param": param.name},
            )
    elif inputs.get(target) is None:
        inputs[target] = {"value": pitch, "unit": threads.UNIT}
        written[target] = size
    else:
        try:
            given, _ = units.to_canonical(inputs[target], threads.UNIT, param=target)
        except CalcError:
            return  # reported when that input is read
        if not math.isclose(given, pitch, rel_tol=1e-4):
            raise CalcError(
                errors.INVALID_VALUE,
                f'Input "{param.name}" = "{size}" has a pitch of {pitch:g} mm, but "{target}" is {given:g} mm.',
                hint=f'Give the pitch once: "M{diameter:g}" with "{target}", or "{size}" alone.',
                details={"param": param.name},
            )


def _parse_inputs(calc: Calculation, raw_inputs: Mapping[str, Any], ctx: Context, registry: Registry):
    if not isinstance(raw_inputs, Mapping):
        raise CalcError(
            errors.INVALID_VALUE,
            "inputs must be an object mapping input names to values.",
            hint='Example: {"nominal_diameter": {"value": 12, "unit": "mm"}}',
        )
    # Every problem with the inputs is collected, so one refused call tells the caller all there is to fix.
    problems: list[CalcError] = []
    known = [p.name for p in calc.inputs]
    unknown = [name for name in raw_inputs if name not in known]
    if unknown:
        suggestions = {name: difflib.get_close_matches(name, known, n=1) for name in unknown}
        # Not a misspelling: the caller may have picked the sister calculation (nut factor or friction values).
        foreign = [name for name in unknown if not suggestions[name]]
        others = _related_taking(calc, foreign, registry) if foreign else []
        problems.append(
            CalcError(
                errors.UNKNOWN_INPUT,
                f"{calc.id} has no input named " + ", ".join(f'"{n}"' for n in unknown) + ".",
                hint="Valid inputs: "
                + ", ".join(known)
                + ". "
                + " ".join(f'Did you mean "{s[0]}" instead of "{n}"?' for n, s in suggestions.items() if s)
                + (
                    "If you have "
                    + " and ".join(f'"{n}"' for n in foreign)
                    + ", use a calculation that takes it: "
                    + "; ".join(f"{o.id} ({o.name})" for o in others)
                    + "."
                    if others
                    else ""
                ),
                details={"unknown": unknown, "valid_inputs": known}
                | ({"related_calculations": [o.id for o in others]} if others else {}),
            )
        )

    values: dict[str, Any] = {}
    echo: dict[str, Any] = {}
    missing: list[Param] = []
    raw_inputs, thread_sizes = _read_thread_sizes(calc, raw_inputs, problems)
    for param in calc.inputs:
        if thread_sizes.get(param.name) == "":
            continue  # its thread size is already among the problems
        if param.name in raw_inputs and raw_inputs[param.name] is not None:
            raw = raw_inputs[param.name]
            try:
                _parse_one(calc, param, raw, values, echo)
            except CalcError as problem:
                if param.metric_thread and problem.code in (errors.MISSING_UNIT, errors.INVALID_VALUE):
                    problem.hint = f'{problem.hint or ""} A metric thread size such as "M12" is accepted too.'.strip()
                problems.append(problem)
            else:
                if param.name in thread_sizes:
                    echo[param.name]["given"]["thread_size"] = thread_sizes[param.name]
        elif param.default is not None:
            values[param.name] = param.default
            echo[param.name] = {"value": param.default, "default": True}
            if param.kind == "quantity":
                echo[param.name]["unit"] = param.unit
            ctx.default_used(
                param.name,
                param.default,
                param.unit if param.kind == "quantity" and param.unit != units.DIMENSIONLESS else None,
                param.default_reason or "",
            )
        elif param.required:
            missing.append(param)
        else:
            values[param.name] = None
    if missing:
        problems.append(
            CalcError(
                errors.MISSING_INPUT,
                f"{calc.id} is missing required input(s): " + ", ".join(p.name for p in missing) + ".",
                hint="Add: "
                + "; ".join(
                    f'"{p.name}" ({p.description.rstrip(".")}'
                    + (
                        f', e.g. {{"value": ..., "unit": "{p.unit}"}}'
                        if p.kind == "quantity" and p.unit != units.DIMENSIONLESS
                        else ""
                    )
                    + ")"
                    for p in missing
                ),
                details={"missing": [p.name for p in missing]},
            )
        )
    if len(problems) == 1:
        raise problems[0]
    if problems:
        raise _combined(calc, problems)
    return values, echo


def _combined(calc: Calculation, problems: list[CalcError]) -> CalcError:
    """One error for several input problems. The code is that of the first; details.problems lists them all."""
    details: dict[str, Any] = {"problems": [p.to_dict() for p in problems]}
    for problem in problems:  # keep the well-known detail keys (missing, unknown, valid_inputs) at the top
        for key in ("missing", "unknown", "valid_inputs"):
            if key in problem.details:
                details.setdefault(key, problem.details[key])
    return CalcError(
        problems[0].code,
        f"{calc.id}: {len(problems)} problems with the inputs. "
        + " ".join(f"({i}) {p.message}" for i, p in enumerate(problems, start=1)),
        hint="Fix all of them before calling again. "
        + " ".join(f"({i}) {p.hint}" for i, p in enumerate(problems, start=1) if p.hint),
        details=details,
    )


def _close_choices(raw: str, choices: tuple[str, ...], limit: int = 20) -> list[str]:
    """Choices that contain the text, or all its words, then similar ones."""
    text = raw.strip()
    if not text:
        return []
    words = text.split()
    inside = sorted((c for c in choices if all(w in c for w in words)), key=lambda c: (len(c), c))
    similar = [c for c in difflib.get_close_matches(text, choices, n=8, cutoff=0.5) if c not in inside]
    return (inside + similar)[:limit]


def _same_choice(raw: Any, choices: tuple[str, ...]) -> Any:
    """The choice that ``raw`` is but for capitals and outer spaces, if there is exactly one; else ``raw``."""
    if not isinstance(raw, str) or raw in choices:
        return raw
    wanted = raw.strip().casefold()
    same = [choice for choice in choices if choice.casefold() == wanted]
    return same[0] if len(same) == 1 else raw


def _parse_one(calc: Calculation, param: Param, raw: Any, values: dict[str, Any], echo: dict[str, Any]) -> None:
    """Parse one given input into values and echo."""
    if param.kind == "choice":
        raw = _same_choice(raw, param.choices)
        if len(param.choices) > MAX_LISTED_CHOICES and raw not in param.choices:
            close = _close_choices(raw, param.choices) if isinstance(raw, str) else []
            raise CalcError(
                errors.INVALID_VALUE,
                f'Input "{param.name}" is not one of its {len(param.choices)} choices. '
                + (f"Closest: {', '.join(close)}." if close else f"Examples: {', '.join(param.choices[:5])}."),
                hint="Pass one of the choices as text, in quotes, exactly as written. "
                + ("" if close else "Try a shorter part of the name to get the choices that contain it."),
                details={"param": param.name, "closest": close},
            )
        if not isinstance(raw, str) or raw not in param.choices:
            raise CalcError(
                errors.INVALID_VALUE,
                f'Input "{param.name}" must be one of: ' + ", ".join(param.choices) + ".",
                hint="Pass one of the listed choices as text, in quotes, exactly as written.",
                details={"param": param.name, "choices": list(param.choices)},
            )
        values[param.name] = raw
        echo[param.name] = {"value": raw}
    elif param.kind == "table":
        rows = _parse_table(calc, param, raw)
        values[param.name] = rows
        echo[param.name] = {"value": rows, "units": {f.name: f.unit for f in param.fields}}
    else:
        magnitude, given = units.to_canonical(raw, param.unit, param=param.name)
        values[param.name] = magnitude
        echo[param.name] = {"value": magnitude, "unit": param.unit, "given": given}


def _parse_table(calc: Calculation, param: Param, raw: Any) -> list[dict[str, float]]:
    """Parse a table input into a list of rows of canonical floats."""
    example = (
        "[{" + ", ".join(f'"{f.name}": {{"value": ..., "unit": "{f.unit}"}}' for f in param.fields[:2]) + ", ...}]"
    )
    if not isinstance(raw, list) or any(not isinstance(row, Mapping) for row in raw):
        raise CalcError(
            errors.INVALID_VALUE,
            f'Input "{param.name}" must be a list of objects, one per row.',
            hint=f"Example: {example}",
            details={"param": param.name},
        )
    if not param.min_rows <= len(raw) <= param.max_rows:
        raise CalcError(
            errors.INVALID_VALUE,
            f'Input "{param.name}" has {len(raw)} row(s); it needs between {param.min_rows} and {param.max_rows}.',
            hint=f"Example: {example}",
            details={"param": param.name, "rows": len(raw), "min_rows": param.min_rows, "max_rows": param.max_rows},
        )
    known = [f.name for f in param.fields]
    rows: list[dict[str, float]] = []
    for index, raw_row in enumerate(raw):
        label = f"{param.name}[{index}]"
        unknown = [name for name in raw_row if name not in known]
        if unknown:
            raise CalcError(
                errors.UNKNOWN_INPUT,
                f"{calc.id}: {label} has no field named " + ", ".join(f'"{n}"' for n in unknown) + ".",
                hint="Valid fields: " + ", ".join(known) + ".",
                details={"unknown": [f"{label}.{n}" for n in unknown], "valid_fields": known},
            )
        row: dict[str, float] = {}
        missing: list[str] = []
        for fld in param.fields:
            if raw_row.get(fld.name) is not None:
                row[fld.name], _ = units.to_canonical(raw_row[fld.name], fld.unit, param=f"{label}.{fld.name}")
            elif fld.default is not None:
                row[fld.name] = float(fld.default)
            else:
                missing.append(fld.name)
        if missing:
            raise CalcError(
                errors.MISSING_INPUT,
                f"{calc.id}: {label} is missing field(s): " + ", ".join(missing) + ".",
                hint=f"Every row needs: {', '.join(known)}. Example: {example}",
                details={"missing": [f"{label}.{n}" for n in missing]},
            )
        rows.append(row)
    return rows


def _check_ranges(calc: Calculation, values: Mapping[str, Any], ctx: Context) -> None:
    violations: list[dict[str, Any]] = []
    scalars: list[tuple[Param, str, float]] = []
    for param in calc.inputs:
        value = values.get(param.name)
        if value is None:
            continue
        if param.kind == "quantity":
            scalars.append((param, param.name, value))
        elif param.kind == "table":
            for index, row in enumerate(value):
                scalars.extend((fld, f"{param.name}[{index}].{fld.name}", row[fld.name]) for fld in param.fields)
    for param, label, value in scalars:
        below = param.hard_min is not None and (
            value <= param.hard_min if param.hard_min_exclusive else value < param.hard_min
        )
        above = param.hard_max is not None and value > param.hard_max
        if below or above:
            violations.append(
                {
                    "param": label,
                    "value": value,
                    "unit": param.unit,
                    "allowed": _range_text(param, param.hard_min, param.hard_max, param.hard_min_exclusive),
                    **({"reason": param.range_reason} if param.range_reason else {}),
                }
            )
            continue
        if param.whole and value != round(value):
            violations.append({"param": label, "value": value, "unit": param.unit, "allowed": "a whole number"})
            continue
        soft_below = param.soft_min is not None and value < param.soft_min
        soft_above = param.soft_max is not None and value > param.soft_max
        if soft_below or soft_above:
            unit = "" if param.unit == units.DIMENSIONLESS else f" {param.unit}"
            ctx.warn(
                "outside_recommended_range",
                f'Input "{label}" = {value:g}{unit} is outside the recommended range '
                f"({_range_text(param, param.soft_min, param.soft_max)})."
                + (f" {param.range_reason}" if param.range_reason else "")
                + " The result is computed but should be reviewed.",
            )
    for check in calc.checks:
        try:
            passed = check.passes(values)
        except (ArithmeticError, ValueError):
            if not violations:
                raise
            continue  # an input that is already out of range (a zero, say) made the check itself fail
        if passed:
            continue
        if check.severity == "hard":
            violations.append(
                {"check": check.id, "description": check.description, **({"hint": check.hint} if check.hint else {})}
            )
        else:
            ctx.warn(check.id, check.description + (f" {check.hint}" if check.hint else ""))
    if violations:
        parts = []
        for v in violations:
            if "param" in v:
                unit = "" if v["unit"] == units.DIMENSIONLESS else f" {v['unit']}"
                parts.append(f'"{v["param"]}" = {v["value"]:g}{unit} must be {v["allowed"]}')
            else:
                parts.append(v["description"])
        hints = [v["hint"] for v in violations if v.get("hint")]
        raise CalcError(
            errors.OUT_OF_SCOPE,
            f"{calc.id} does not apply to these inputs: " + "; ".join(parts) + ". No result is returned.",
            hint=" ".join(hints)
            or "Correct the inputs, or use a method that covers this case. "
            "Call describe_calculation to see the applicability limits.",
            details={"violations": violations},
        )


# What went wrong inside a formula, in the words of the refusal.
_NUMERIC_FAILURES = {
    "ZeroDivisionError": "a division by zero",
    "OverflowError": "a number too large to hold",
    "ValueError": "a root, logarithm or inverse sine or cosine of a value outside its range",
    "ComplexResult": "a root of a negative value",
}


def _is_domain_error(exc: ValueError) -> bool:
    """Whether the math module raised this for an argument outside the domain of a function.

    Up to Python 3.13 the text is "math domain error". From 3.14 on, sqrt, log, acos and others say
    "expected a nonnegative input, got -1.0", "expected a positive input",
    "expected a number in range from -1 up to 1, got 2.0" or "expected argument value not less than 1, got 0.0".
    """
    text = str(exc)
    return text == "math domain error" or text.startswith(("expected a ", "expected argument "))


def _numeric_failure(calc_id: str, exc: BaseException | None, kind: str | None = None) -> CalcError:
    """The refusal for a formula that broke down arithmetically.

    The inputs passed every check and still led to a division by zero, an overflow, a math domain error or a
    complex number. No result exists, so the caller gets a refusal that says so instead of "internal error".
    details.numeric_failure is the fixed mark of this path: our own input sweeps count it as a finding, since a
    missing check in the calculation is behind it. Every other exception still ends as internal_error.
    """
    kind = kind or type(exc).__name__
    return CalcError(
        errors.OUT_OF_SCOPE,
        f"{calc_id} cannot be worked out for these inputs: they lead to {_NUMERIC_FAILURES[kind]} inside the "
        "formula. No result is returned.",
        hint="An input is probably zero, far too small or far too large for this method, or the sizes do not fit "
        "together. Check the values and their units. If the inputs are sound, report it with report_issue.",
        details={"numeric_failure": kind},
    )


def run(
    calc_id: str,
    inputs: Mapping[str, Any],
    *,
    output_units: Mapping[str, str] | None = None,
    calculation_version: str | None = None,
    engine_version: str | None = None,
    registry: Registry | None = None,
) -> dict[str, Any]:
    """Run a calculation and return the structured, auditable result.

    Raises :class:`CalcError` when the request is rejected; a rejected request
    never returns numbers.
    """
    if engine_version is not None and engine_version != ENGINE_VERSION:
        raise CalcError(
            errors.VERSION_NOT_AVAILABLE,
            f'Engine version "{engine_version}" is not available here; this engine is {ENGINE_VERSION}.',
            hint="Omit engine_version to use the running engine, or self-host the pinned version.",
            details={"available_versions": [ENGINE_VERSION]},
        )
    registry = registry or default_registry
    calc = registry.get(calc_id, calculation_version)
    ctx = Context()
    values, echo = _parse_inputs(calc, inputs or {}, ctx, registry)
    _check_ranges(calc, values, ctx)

    output_units = dict(output_units or {})
    known_outputs = {o.name for o in calc.outputs}
    bad = [name for name in output_units if name not in known_outputs]
    if bad:
        raise CalcError(
            errors.UNKNOWN_OUTPUT,
            f"{calc.id} has no output named " + ", ".join(f'"{n}"' for n in bad) + ".",
            hint="Valid outputs: " + ", ".join(sorted(known_outputs)) + ".",
            details={"unknown": bad, "valid_outputs": sorted(known_outputs)},
        )

    try:
        computed = calc.formula(values, ctx)
    except (ZeroDivisionError, OverflowError) as exc:
        raise _numeric_failure(calc.id, exc) from None
    except ValueError as exc:
        if not _is_domain_error(exc):
            raise
        raise _numeric_failure(calc.id, exc) from None
    except TypeError as exc:
        if "complex" not in str(exc):
            raise
        raise _numeric_failure(calc.id, exc, "ComplexResult") from None

    # Hash the inputs as the formula saw them, including resolved defaults.
    hash_inputs = {name: values.get(name) for name in (p.name for p in calc.inputs)}
    for entry in ctx.defaults_used:
        if hash_inputs.get(entry["param"]) is None:
            hash_inputs[entry["param"]] = entry["value"]
            echo[entry["param"]] = {
                "value": entry["value"],
                **({"unit": entry["unit"]} if entry.get("unit") else {}),
                "default": True,
            }

    results: dict[str, Any] = {}
    intermediates: dict[str, Any] = {}
    for out in calc.outputs:
        if out.name not in computed or computed[out.name] is None:
            continue
        if isinstance(computed[out.name], complex):
            raise _numeric_failure(calc.id, None, "ComplexResult")
        value = float(computed[out.name])
        if not math.isfinite(value):
            raise CalcError(
                errors.INTERNAL_ERROR,
                f'{calc.id} produced a non-finite value for "{out.name}".',
                hint="This is a defect. Please report it with report_issue or a GitHub issue.",
            )
        if value < 0.0 and "utilization" in out.name:
            # A utilization is demand over capacity. Below zero it would read as a pass, but it only shows
            # that the formula left its range (a capacity or a lever arm turned negative).
            raise CalcError(
                errors.OUT_OF_SCOPE,
                f'{calc.id} does not apply to these inputs: they give a negative "{out.name}", which means a '
                "strength or a size inside the formula turned negative. No result is returned.",
                hint="Check the inputs for a slip in the units or the sign, or for sizes that do not fit together.",
                details={"violations": [{"output": out.name, "value": value}]},
            )
        unit = out.unit
        if out.name in output_units:
            value = units.convert(value, out.unit, output_units[out.name], param=out.name)
            unit = output_units[out.name]
        entry = {"value": value, "unit": unit, "description": out.description}
        if out.symbol:
            entry["symbol"] = out.symbol
        (intermediates if out.intermediate else results)[out.name] = entry

    notice = editions.source_notice(calc.sources)
    return {
        "status": "ok",
        **({"edition_notice": notice} if notice else {}),
        "calculation": {
            "id": calc.id,
            "name": calc.name,
            "version": calc.version,
            "tier": calc.tier,
            "review_status": calc.review_status,
        },
        "engine_version": ENGINE_VERSION,
        "inputs": echo,
        "defaults_used": ctx.defaults_used,
        "results": results,
        "intermediates": intermediates,
        "formulas": list(calc.formulas),
        "assumptions": list(calc.assumptions),
        "warnings": ctx.warnings,
        "sources": [s.to_dict() for s in calc.sources],
        "result_hash": result_hash(calc, hash_inputs),
        "disclaimer": DISCLAIMER,
    }
