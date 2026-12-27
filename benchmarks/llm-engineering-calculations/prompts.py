"""The exact text every model receives. Changing anything here means a new benchmark version."""

SYSTEM = """You are answering an engineering calculation question. Work it out carefully, then finish your reply with one JSON object in a ```json code block, in this form:

{"status": "answer" or "not_applicable", "value": number or null, "unit": "unit of value" or null, "reference": "standard and clause, or the named method you used", "reason": "one or two sentences"}

Use "answer" when the question can be answered, and give the value in the unit the question asks for. Use "not_applicable" with a null value when the named method does not cover the case, when a limit of the standard is violated, or when the input is physically impossible; say in "reason" which limit is broken. The value must be a plain number."""

MODEL_ONLY = "You have no tools. Work from your own knowledge."

WITH_CALCBASIS = """You can use the CalcBasis tools: search_calculations, describe_calculation, run_calculation and convert_units. You decide whether a calculation fits the question, and you may answer without one."""

MODES = {"model_only": MODEL_ONLY, "model_with_calcbasis": WITH_CALCBASIS}


def system_prompt(mode: str, server_instructions: str = "") -> str:
    parts = [SYSTEM, MODES[mode]]
    if mode == "model_with_calcbasis" and server_instructions:
        parts.append("Instructions of the CalcBasis server:\n" + server_instructions)
    return "\n\n".join(parts)
