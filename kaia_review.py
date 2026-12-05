"""Read the visual and technical checks recorded in a Kaia verdict."""


def as_dict(x):
    return x if isinstance(x, dict) else {}


def _is_fail(estado):
    e = str(estado or "").strip().upper()
    return e.startswith("FAIL") or e.startswith("FALLA")

# Map visual coverage groups to the rows shown in the inspector.
# Each row: (label, [(group, subkey|None = whole group, exclude subkeys)]).
QC_ROWS = (
    ("Identity", [("identidad", None, ())]),
    ("Anatomy", [("anatomia", None, ("manos_dedos",)), ("continuidad_corporal", None, ())]),
    ("Skin", [("piel", None, ())]),
    ("Hands", [("anatomia", "manos_dedos", ())]),
    ("Clothing", [("ropa", None, ())]),
    ("Scene", [("escena", None, ())]),
)
QC_NOT_EVALUATED = {"NOT_VISIBLE", "NOT_APPLICABLE", "NO_VISIBLE", "NO_APLICA", ""}

def _qc_from_coverage(cov):
    """{label: (True|False|None, detail|None)} from visual_coverage; {} if absent."""
    out = {}
    for label, sources in QC_ROWS:
        items = []
        for group, sub, exclude in sources:
            g = cov.get(group)
            if not isinstance(g, dict):
                continue
            if sub:
                if isinstance(g.get(sub), dict):
                    items.append((sub, g[sub]))
            else:
                items += [(k, v) for k, v in g.items() if k not in exclude and isinstance(v, dict)]
        evaluated = [(k, v) for k, v in items if str(v.get("estado", "")).upper() not in QC_NOT_EVALUATED]
        if not evaluated:
            out[label] = (None, None)
            continue
        fails = [(k, v) for k, v in evaluated if _is_fail(v.get("estado"))]
        detail = "; ".join(f"{k.replace('_', ' ')}: {str(v.get('evidencia') or '').strip()}" for k, v in fails) or None
        out[label] = (not fails, detail)
    return out

def qc_status(vd):
    """{cat: (True ok | False fail | None sin veredicto, detalle|None)}.
    Current verdicts: visual_coverage with Spanish groups (identidad, anatomia, piel, ropa,
    escena, continuidad_corporal). Legacy verdicts: English keys / *_review dicts."""
    cov = as_dict(vd.get("visual_coverage"))
    if any(k in cov for k in ("identidad", "anatomia", "piel", "ropa", "escena")):
        out = _qc_from_coverage(cov)
        tv = as_dict(vd.get("technical_validation"))
        if tv.get("estado"):
            d = as_dict(tv.get("detalle")).get("resumen") if isinstance(tv.get("detalle"), dict) else tv.get("detalle")
            out["Technical"] = (not _is_fail(tv.get("estado")), str(d).strip() if _is_fail(tv.get("estado")) and d else None)
        return out
    anatomy = vd.get("anatomy_review")
    rich = {"identity": vd.get("identity_review"), "anatomy": anatomy, "skin": vd.get("skin_review")}
    out = {}
    for cat in ("identity", "anatomy", "skin", "hands"):
        cv, rv = cov.get(cat), rich.get(cat)
        # Only a real pass/fail field counts as a verdict; free-text reviews are not a ✓.
        has_data = isinstance(cv, dict) or (isinstance(rv, dict) and rv.get("estado") not in (None, ""))
        fail = False
        if isinstance(cv, dict):
            fail = any(isinstance(x, dict) and _is_fail(x.get("estado")) for x in cv.values())
        if isinstance(rv, dict) and _is_fail(rv.get("estado")):
            fail = True
        detail = None
        if cat == "hands" and isinstance(anatomy, dict):
            m = anatomy.get("manos")
            detail = str(m).strip() if m not in (None, "") else None
        out[cat] = (None if not has_data else (not fail), detail)
    return out


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verdict", type=Path, help="path to a verdict JSON file")
    args = parser.parse_args()
    try:
        verdict = json.loads(args.verdict.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        parser.exit(2, f"Cannot read verdict: {error}\n")
    if not isinstance(verdict, dict):
        parser.error("expected a JSON object")

    labels = {True: "pass", False: "fail", None: "unassessed"}
    for name, (status, detail) in qc_status(verdict).items():
        summary = f"{name}: {labels[status]}"
        print(f"{summary} ({detail})" if detail else summary)


if __name__ == "__main__":
    main()
