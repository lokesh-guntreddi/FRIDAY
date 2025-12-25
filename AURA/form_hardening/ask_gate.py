import logging

MAX_ASK = 2


def collect_missing_fields(missing_semantic_fields):
    """
    Batch missing semantic fields into a single prompt.
    Ask at most MAX_ASK fields; skip the rest.
    Returns (fields_to_ask:list, skipped:list, prompt:str)
    """
    unique = []
    seen = set()
    for f in missing_semantic_fields:
        if f and f not in seen:
            unique.append(f)
            seen.add(f)

    fields_to_ask = unique[:MAX_ASK]
    skipped = unique[MAX_ASK:]

    if not fields_to_ask:
        return [], skipped, ""

    # Build friendly prompt
    pretty = [f.replace("_", " ") for f in fields_to_ask]
    if len(pretty) == 1:
        prompt = f"This form needs your {pretty[0]}. Please tell me."
    else:
        prompt = "This form needs your " + " and ".join(pretty) + ". Please tell me."

    logging.info(f"[FORM HARDENING] Asking for: {fields_to_ask}, Skipping: {skipped}")
    return fields_to_ask, skipped, prompt

