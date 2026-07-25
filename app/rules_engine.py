import re
from typing import Optional, Any

LETTER_VALUES = {
    "A": 10, "B": 12, "C": 13, "D": 14, "E": 15, "F": 16, "G": 17, "H": 18,
    "I": 19, "J": 20, "K": 21, "L": 23, "M": 24, "N": 25, "O": 26, "P": 27,
    "Q": 28, "R": 29, "S": 30, "T": 31, "U": 32, "V": 34, "W": 35, "X": 36,
    "Y": 37, "Z": 38,
}

CONTAINER_RE = re.compile(r"^[A-Z]{4}\d{7}$")


def validate_container_number(num: Optional[str]) -> dict:
    if not num:
        return {"valid": None, "reason": "missing"}
    clean = re.sub(r"\s+", "", num).upper()
    if not CONTAINER_RE.match(clean):
        return {"valid": None, "reason": "non-standard format"}

    total = 0
    for i, ch in enumerate(clean[:10]):
        val = LETTER_VALUES[ch] if ch.isalpha() else int(ch)
        total += val * (2 ** i)
    check = total % 11
    if check == 10:
        check = 0
    actual = int(clean[10])
    return {"valid": check == actual, "expected": check, "actual": actual}


def norm(s: Any) -> str:
    if s is None:
        return ""
    s = str(s).strip().upper()
    s = re.sub(r"\s+", " ", s)
    s = s.replace(",", "").replace(".", "")
    return s


def fields_match(a: Any, b: Any) -> Optional[bool]:
    a_empty = a is None or a == ""
    b_empty = b is None or b == ""
    if a_empty and b_empty:
        return None  # nothing to compare
    if a_empty or b_empty:
        return False
    na, nb = norm(a), norm(b)
    return na == nb or na in nb or nb in na


def close_enough(a: Any, b: Any, tol_frac: float) -> Optional[bool]:
    if a is None or b is None:
        return None
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return None
    if a == 0 and b == 0:
        return True
    diff = abs(a - b) / max(abs(a), abs(b), 1)
    return diff <= tol_frac


def row(field, value_a, value_b, status, flag):
    return {
        "field": field,
        "value_a": None if value_a is None else str(value_a),
        "value_b": None if value_b is None else str(value_b),
        "status": status,
        "flag": flag,
    }


def compare_fields(field_defs, draft: dict, other: dict):
    """field_defs: list of (label, key, severity) where severity in {"error","warning"}"""
    rows, errors, warnings = [], 0, 0
    for label, key, severity in field_defs:
        a, b = draft.get(key), other.get(key)
        m = fields_match(a, b)
        if m is None:
            continue
        if m:
            rows.append(row(label, a, b, "match", "MATCH"))
        else:
            if severity == "error":
                errors += 1
                rows.append(row(label, a, b, "mismatch", "MISMATCH"))
            else:
                warnings += 1
                rows.append(row(label, a, b, "warning", "DIFFERS"))
    return rows, errors, warnings


def run_comparison(draft: dict, invoice: Optional[dict], containers_doc: Optional[dict], previous: Optional[dict]):
    categories = []
    total_errors = 0
    total_warnings = 0

    # 1. Draft internal integrity
    rows = []
    draft_containers = draft.get("containers") or []
    for c in draft_containers:
        v = validate_container_number(c.get("container_no"))
        if v["valid"] is True:
            rows.append(row("Container check digit", c.get("container_no"), "valid ISO 6346", "match", "MATCH"))
        elif v["valid"] is False:
            total_errors += 1
            rows.append(row("Container check digit", c.get("container_no"),
                             f"expected check digit {v['expected']}", "mismatch", "MISMATCH"))
        else:
            total_warnings += 1
            rows.append(row("Container check digit", c.get("container_no"), v["reason"], "warning", "UNVERIFIED"))

    if draft.get("total_gross_weight_kg") and draft_containers:
        total_sum = sum(float(c.get("gross_weight_kg") or 0) for c in draft_containers)
        ok = close_enough(total_sum, draft["total_gross_weight_kg"], 0.02)
        if ok is True:
            rows.append(row("Container weights sum to declared total", f"{total_sum:.1f} kg",
                             f"{draft['total_gross_weight_kg']} kg", "match", "MATCH"))
        elif ok is False:
            total_errors += 1
            rows.append(row("Container weights sum to declared total", f"{total_sum:.1f} kg",
                             f"{draft['total_gross_weight_kg']} kg", "mismatch", "MISMATCH"))

    categories.append({
        "title": "Draft B/L — Internal Consistency",
        "rows": rows,
        "empty_message": None if rows else "No container data found on the draft to verify.",
    })

    # 2. Draft vs Invoice
    if invoice:
        field_defs = [
            ("Shipper", "shipper", "error"),
            ("Consignee", "consignee", "error"),
            ("Description of goods", "description_of_goods", "error"),
            ("Total packages", "total_packages", "error"),
            ("Package type", "package_type", "warning"),
            ("Total gross weight (kg)", "total_gross_weight_kg", "error"),
            ("Total net weight (kg)", "total_net_weight_kg", "warning"),
            ("Invoice number", "invoice_number", "warning"),
        ]
        rows, e, w = compare_fields(field_defs, draft, invoice)
        total_errors += e
        total_warnings += w
        categories.append({
            "title": "Draft B/L vs. Commercial Invoice",
            "rows": rows,
            "empty_message": None if rows else "No overlapping fields found to compare.",
        })
    else:
        categories.append({"title": "Draft B/L vs. Commercial Invoice", "rows": [],
                            "empty_message": "No invoice supplied — skipped."})

    # 3. Draft vs Container/Seal list
    if containers_doc:
        rows = []
        list_containers = containers_doc.get("containers") or []
        draft_map = {norm(c["container_no"]): c for c in draft_containers if c.get("container_no")}
        list_map = {norm(c["container_no"]): c for c in list_containers if c.get("container_no")}
        all_nos = set(draft_map) | set(list_map)
        for no in sorted(all_nos):
            d, l = draft_map.get(no), list_map.get(no)
            if d and not l:
                total_errors += 1
                rows.append(row(f"Container {no}", f"{no} / seal {d.get('seal_no') or '—'}",
                                 "not on container/seal list", "mismatch", "MISSING"))
                continue
            if l and not d:
                total_errors += 1
                rows.append(row(f"Container {no}", "not on draft B/L",
                                 f"{no} / seal {l.get('seal_no') or '—'}", "mismatch", "MISSING"))
                continue
            seal_match = fields_match(d.get("seal_no"), l.get("seal_no"))
            if seal_match is False:
                total_errors += 1
                rows.append(row(f"Seal — {no}", d.get("seal_no") or "—", l.get("seal_no") or "—",
                                 "mismatch", "MISMATCH"))
            else:
                rows.append(row(f"Seal — {no}", d.get("seal_no") or "—", l.get("seal_no") or "—",
                                 "match", "MATCH"))
        categories.append({
            "title": "Draft B/L vs. Container & Seal List",
            "rows": rows,
            "empty_message": None if rows else "No container numbers found to reconcile.",
        })
    else:
        categories.append({"title": "Draft B/L vs. Container & Seal List", "rows": [],
                            "empty_message": "No container/seal list supplied — skipped."})

    # 4. Draft vs Previous B/L (informational)
    if previous:
        field_defs = [
            ("Shipper", "shipper", "warning"),
            ("Consignee", "consignee", "warning"),
            ("Notify party", "notify_party", "warning"),
            ("Port of loading", "port_of_loading", "warning"),
            ("Port of discharge", "port_of_discharge", "warning"),
            ("Place of receipt", "place_of_receipt", "warning"),
            ("Place of delivery", "place_of_delivery", "warning"),
            ("Freight terms", "freight_terms", "warning"),
            ("Incoterm", "incoterm", "warning"),
        ]
        rows, e, w = compare_fields(field_defs, draft, previous)
        total_warnings += e + w  # all informational in this category

        bl_a, bl_b = draft.get("bl_number"), previous.get("bl_number")
        if bl_a and bl_b:
            if norm(bl_a) == norm(bl_b):
                total_errors += 1
                rows.insert(0, row("B/L number", bl_a, bl_b, "mismatch", "DUPLICATE"))
            else:
                rows.insert(0, row("B/L number", bl_a, bl_b, "match", "DISTINCT"))

        categories.append({
            "title": "Draft B/L vs. Previous B/L",
            "note": "Informational — flags differences for review, does not block by itself.",
            "rows": rows,
            "empty_message": None if rows else "No overlapping fields found to compare.",
        })
    else:
        categories.append({"title": "Draft B/L vs. Previous B/L", "rows": [],
                            "empty_message": "No previous B/L supplied — skipped."})

    verdict = "ok" if total_errors == 0 else "hold"
    return verdict, total_errors, total_warnings, categories
