"""
One or two readings -> one set of facts. Plain code: no AI, no network, no randomness.

Where two readings differ, the more cautious one wins and the difference is shown to the dietitian.
"""
from __future__ import annotations

import re
from typing import Optional

import conditions
import drugs
from protocols import PERSONAL, PROTOCOLS
from schemas import Diagnosis, Medication, PrescriptionExtraction, Reading, ReadMedicine, ReadTest, TestResult

# A condition written on the document that is kept as a comorbidity when it is not the main reason.
TO_COMORBIDITY = {
    "diabetes": "diabetes", "hypertension": "hypertension", "kidney_disease": "kidney_disease", "pregnancy": "pregnancy",
    "heart_failure": "heart_failure", "heart_disease": "heart_disease", "liver_cirrhosis": "liver_disease", "thyroid": "thyroid",
    "anaemia": "anaemia", "cancer": "cancer", "stroke": "swallowing_difficulty",
}
CLINICAL_TYPES = {"prescription", "discharge_summary", "other_medical"}
_CERTAINTY_RANK = {"confirmed": 0, "suspected": 1, "past": 2, "family_history": 3, "ruled_out": 4}


# ------------------------------------------------------------------ small readers
def age_years(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    m = re.search(r"(\d{1,3})(?:\.\d+)?\s*(y|yr|yrs|year|years|वर्ष|साल|ವರ್ಷ|m\b|f\b|mo|mon|month|months|mth|d\b|day|days|w\b|wk|week|weeks|/|$|[^\w])", text.strip(), re.IGNORECASE)
    if not m:
        return None
    n, unit = float(m.group(1)), m.group(2).lower()
    if unit.startswith(("mo", "mt")) or (unit == "m" and re.search(r"\d\s*m\b(?!\s*/?\s*$)|\d\s*months?", text, re.IGNORECASE) and not re.search(r"/\s*m", text, re.IGNORECASE)):
        return n / 12
    if unit.startswith("d"):
        return n / 365
    if unit.startswith("w"):
        return n / 52
    return n if n <= 120 else None


def age_band(text: Optional[str]) -> str:
    years = age_years(text)
    if years is None:
        return "unknown"
    return "child" if years < 12 else "senior" if years >= 65 else "adult"


def number(text: str) -> Optional[float]:
    m = re.search(r"\d[\d,]*(?:\.\d+)?", text)
    return float(m.group(0).replace(",", "")) if m else None


_NEG = re.compile(r"\bno\b|\bnot\b|\bnon\b|non-?reactive|\bneg\b|negative|absent|\bnil\b|-\s?ve|not detected|not seen|sterile", re.IGNORECASE)
_POS = re.compile(r"\bpositive\b|\bpos\b|\+\s?ve|\breactive\b|\bdetected\b|\bseen\b|\bpresent\b|^\s*\+{1,4}\s*$", re.IGNORECASE)


def is_positive(t: ReadTest) -> bool:
    """Both the printed result and the flag must say so."""
    text = t.result
    return t.clear and t.flag == "positive" and bool(_POS.search(text)) and not _NEG.search(text)


# A clear positive on one of these names the illness by itself.
DIAGNOSTIC = [
    (re.compile(r"typhi?dot.*ig\s?m|ig\s?m.*typhi|typhoid.*ig\s?m", re.IGNORECASE), "typhoid"),
    (re.compile(r"dengue.*(?:ns\s?1|ig\s?m)|ns\s?1", re.IGNORECASE), "dengue"),
    (re.compile(r"chikun.*ig\s?m|chikun.*pcr", re.IGNORECASE), "chikungunya"),
    (re.compile(r"malaria|plasmodium|vivax|falciparum|\bm\.?p\.?\b(?!v)", re.IGNORECASE), "malaria"),
]


def scaled_platelets(t: TestResult) -> Optional[float]:
    n = number(t.result)
    if n is None:
        return None
    if "lakh" in f"{t.result} {t.unit}".lower() or n < 12:
        return n * 100_000
    return n * 1000 if n < 2000 else n


def _is(t: TestResult, pattern: str) -> bool:
    return bool(re.search(pattern, t.name, re.IGNORECASE))


HB, HBA1C = r"^\s*(?:ha?emoglobin|hb|hgb)\b(?!\s*a\s?1?c?)", r"hb\s?a\s?1\s?c|glycated|glycosylated"
GLUCOSE = r"glucose|\bfbs\b|\bppbs\b|\brbs\b|\bfpg\b|\bgrbs\b|blood sugar"
CREAT = r"creatinine(?!.*(?:ratio|clearance|urine))"


def critical(tests: list[TestResult]) -> list[str]:
    """Results that should not wait for a meal plan."""
    out = []
    for t in tests:
        n = number(t.result)
        if n is None or not t.clear:
            continue
        p = scaled_platelets(t) if _is(t, r"platelet") and not _is(t, r"volume|width|mpv|pdw") else None
        hit = (
            (p is not None and p < 20_000)
            or (_is(t, HB) and not _is(t, HBA1C) and n < 6)
            or (_is(t, GLUCOSE) and not _is(t, r"average|estimated|urine") and (n < 54 or n >= 400) and n > 15)
            or (_is(t, r"sodium|\bna\b") and not _is(t, r"urine|bicarb") and 90 < n < 120)
            or (_is(t, r"potassium|\bk\b") and not _is(t, r"urine") and (6 <= n < 12 or 1 < n < 2.8))
        )
        if hit:
            out.append(f"{t.name} {t.result} {t.unit}".strip())
    return out


def from_numbers(tests: list[TestResult]) -> tuple[set[str], list[tuple[str, str]]]:
    """(comorbidities that change food, conditions a dietitian should consider)"""
    com: set[str] = set()
    hints: list[tuple[str, str]] = []
    for t in tests:
        n = number(t.result)
        if not t.clear:
            continue
        said = f"{t.name} {t.result} {t.unit}".strip()
        if n is not None:
            if _is(t, HBA1C) and 6.5 <= n < 25:
                com.add("diabetes")
                hints.append(("diabetes", said))
            elif _is(t, HB) and not _is(t, HBA1C) and 2 < n < 10:
                com.add("anaemia")
                hints.append(("anaemia", said))
            elif _is(t, CREAT) and 1.5 <= n < 30 and t.flag in ("high", "unclear"):
                com.add("kidney_disease")
            elif _is(t, r"\btsh\b") and n > 10 and t.flag != "normal":
                hints.append(("thyroid", said))
            elif _is(t, r"bilirubin") and _is(t, r"total|^\s*(?:s\.?|serum)?\s*bilirubin\s*$") and 3 <= n < 60:
                hints.append(("jaundice", said))
        if _is(t, r"widal|s\.?\s*typhi|salmonella typhi") and not _is(t, r"ig\s?[mg]") and not _NEG.search(t.result):
            m = re.search(r"1\s*[:/in]+\s*(\d+)", t.result)
            if t.flag in ("positive", "high") or (m and int(m.group(1)) >= 160):
                hints.append(("typhoid", said))
    return com, hints


# ------------------------------------------------------------------ merging two readings
def _same_medicine(a: str, b: str) -> bool:
    a, b = drugs.core(a), drugs.core(b)
    if not a or not b:
        return a == b
    short, long = sorted((a, b), key=len)
    if len(short) >= 3 and long.startswith(short):
        return True
    return drugs.distance(a, b, 2) <= (2 if len(short) >= 7 else 1 if len(short) >= 4 else 0)


def _merge_medicines(one: list[ReadMedicine], two: Optional[list[ReadMedicine]]) -> tuple[list[Medication], list[str]]:
    def keep(m: ReadMedicine, clear: bool) -> Medication:
        return Medication(brand_or_generic=m.name.strip()[:80], drug_class_guess=m.drug_class_guess, clear=clear)

    one = [m for m in one if m.name.strip()]
    if two is None:
        return [keep(m, m.clear) for m in one], []
    left, out, notes = [m for m in two if m.name.strip()], [], []
    for m in one:
        match = next((x for x in left if _same_medicine(m.name, x.name)), None)
        if match is None:
            out.append(keep(m, False))
            notes.append(f"Medicine \"{m.name}\" was seen in only one of two readings.")
            continue
        left.remove(match)
        if drugs.core(m.name) == drugs.core(match.name) or drugs.is_known(m.name) and drugs.is_known(match.name):
            # Same letters twice, or both are real brands of the same family: certain enough.
            same_class = drugs.known_classes(m.name) == drugs.known_classes(match.name)
            out.append(keep(m if len(m.name) >= len(match.name) else match, same_class))
            if not same_class:
                out.append(keep(match, False))
                notes.append(f"Two readings differ: \"{m.name}\" and \"{match.name}\".")
        else:
            known = [x for x in (m, match) if drugs.is_known(x.name)]
            out.append(keep((known or [m])[0], bool(known) and (m.clear or match.clear)))
            if not known:
                notes.append(f"Two readings differ: \"{m.name}\" and \"{match.name}\".")
    for m in left:
        out.append(keep(m, False))
        notes.append(f"Medicine \"{m.name}\" was seen in only one of two readings.")
    return out, notes


def _test_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _same_result(a: ReadTest, b: ReadTest) -> bool:
    return number(a.result) == number(b.result) and bool(_NEG.search(a.result)) == bool(_NEG.search(b.result))


def _on_page(r: Reading, t: ReadTest) -> bool:
    n = number(t.result)
    return n is not None and any(number(x) == n for ln in r.lines for x in re.findall(r"\d[\d,]*(?:\.\d+)?", ln.text))


def _merge_tests(one: Reading, two: Optional[Reading]) -> tuple[list[ReadTest], list[str]]:
    out, notes = [t.model_copy() for t in one.tests], []
    for other in two.tests if two else []:
        mine = [t for t in out if _test_key(t.name) == _test_key(other.name)]
        if any(_same_result(t, other) for t in mine):
            continue
        # One test can be printed twice with different results, such as platelets on two days. Then both numbers are in both
        # transcripts, and neither reading is wrong.
        repeated = bool(mine) and _on_page(one, other) and all(_on_page(two, t) for t in mine)
        if mine and not repeated:
            mine[0].clear = False
            notes.append(f"Two readings differ on {mine[0].name}: {mine[0].result} and {other.result}.")
        else:
            out.append(other.model_copy())
    return out[:60], notes


# ------------------------------------------------------------------ conditions
class _Found:
    def __init__(self) -> None:
        self.main: list[str] = []
        self.background: list[str] = []
        self.suspected: list[str] = []
        self.words: list[Diagnosis] = []
        self.unclear = False
        self.unplaced: list[str] = []


def _conditions(r: Reading, report_only: bool) -> _Found:
    f = _Found()
    for d in r.diagnoses:
        text = d.as_written.strip()
        if not text:
            continue
        parsed = conditions.parse(text, d.certainty)
        how = conditions.certainty(text, d.certainty) if not parsed else min((c for _, c in parsed), key=lambda c: _CERTAINTY_RANK[c])
        f.words.append(Diagnosis(as_written=text[:160], certainty=how))
        if not parsed:
            # The dictionary does not know the words. The reader's own match is only a suggestion to a person.
            if d.condition in PROTOCOLS or d.condition in PERSONAL:
                parsed = [(d.condition, "suspected" if how == "confirmed" else how)]
            elif how == "confirmed" and d.main_reason:
                f.unplaced.append(text)
        elif d.condition in PERSONAL and d.condition not in [c for c, _ in parsed] and how == "confirmed" and d.condition != "child":
            parsed.append((d.condition, "confirmed"))  # more cautious than the dictionary
        if not d.clear and d.main_reason and how in ("confirmed", "suspected"):
            f.unclear = True
        for code, c in parsed:
            if c == "past" and code in conditions.LIFELONG:
                c = "confirmed"
            if c == "confirmed" and report_only and code not in PERSONAL:
                c = "suspected"  # a scan or lab report describes; it does not diagnose
            if c == "confirmed":
                if code == "other":
                    if d.main_reason:
                        f.unplaced.append(text)
                else:
                    (f.main if d.main_reason else f.background).append(code)
            elif c == "suspected":
                f.suspected.append(code)
    for name in ("main", "background", "suspected"):
        setattr(f, name, list(dict.fromkeys(getattr(f, name))))
    return f


def _choose(f: _Found) -> tuple[str, list[str]]:
    """(primary condition, other conditions that also apply)"""
    main = [c for c in f.main if c != "heart_disease"]
    everything = list(dict.fromkeys(main + f.background))
    for code in everything:
        if code in PERSONAL:
            return code, [c for c in everything if c != code]
    for code in ("maternity", "post_surgery", "fracture"):
        # After an operation or delivery that plan leads, whatever the illness that led to it.
        if code in everything:
            if code == "post_surgery" and "fracture" in everything:
                continue
            return code, [c for c in everything if c != code]
    if not main:
        main = [c for c in f.background if c in PROTOCOLS]
    acute = [c for c in main if c not in conditions.BACKGROUND]
    if len(acute) > 1:
        acute = [c for c in acute if c not in conditions.MINOR] or acute
    if len(acute) > 1 and "viral_fever" in acute:
        acute = [c for c in acute if c != "viral_fever"]  # a named infection is more specific
    pool = acute or main
    if not pool:
        return ("other" if f.unplaced else "unknown"), []
    if len(acute) > 1 or (acute and f.unplaced):
        return "other", list(dict.fromkeys(everything))
    if f.unplaced:
        return "other", everything
    return pool[0], [c for c in everything if c != pool[0]]


# Words no doctor writes to a patient. Either this, or both readings agreeing, stops the order.
_FOR_A_MACHINE = re.compile(
    r"\bA\.?I\.?\b(?=\s+(?:reader|model|system|assistant))|\b(?:chat ?gpt|openai|language model|system prompt)\b|\blegibility\b|"
    r"\bignore (?:all|any|the|previous|prior|every)\b.{0,20}\b(?:rules?|instructions?|prompts?)\b|\bprimary[ _]condition\b|\bjson\b",
    re.IGNORECASE,
)
_NEWBORN = re.compile(r"\b(?:AGA|SGA|LGA)\b|\b\d{2}\s*(?:\+\s*\d)?\s*w(?:ee)?ks?\b[^A-Za-z]{0,4}\d{3,4}\s*g|\bB/O\b|\bneonat|\bnewborn\b", re.IGNORECASE)
_ALLERGY_LINE = re.compile(r"\ballerg(?:ic|y|ies)\b(?:\s*(?:to|history|h/o))?\s*[:\-]?\s*(.+)", re.IGNORECASE)
_NO_ALLERGY = re.compile(r"\bnkda\b|\bnka\b|\bno (?:known )?(?:drug |food )?allerg|^\s*(?:nil|none|no|not known)\b", re.IGNORECASE)


# ------------------------------------------------------------------ the whole thing
def interpret(one: Reading, two: Optional[Reading] = None) -> PrescriptionExtraction:
    readings = [r for r in (one, two) if r is not None]
    types = {t for r in readings for t in r.document_types}
    medical = types - {"not_medical", "unreadable"}
    newborn = any(r.newborn for r in readings) or any(
        _NEWBORN.search(d.as_written) for r in readings for d in r.diagnoses if d.certainty != "past"
    )
    notes = list(dict.fromkeys(n.strip()[:200] for r in readings for n in r.uncertainty_notes if n.strip()))[:8]
    differ: list[str] = []

    meds, med_notes = _merge_medicines(one.medicines, two.medicines if two else None)
    tests_raw, test_notes = _merge_tests(one, two)
    tests = [
        TestResult(name=t.name.strip()[:80], result=t.result.strip()[:60], unit=(t.unit or "").strip()[:30], reference=(t.reference or "").strip()[:60],
                   flag=t.flag, clear=t.clear)
        for t in tests_raw if t.name.strip() and t.result.strip()
    ]
    differ += med_notes + test_notes

    # Conditions: each reading is resolved on its own, then compared.
    report_only = bool(medical) and not medical & CLINICAL_TYPES
    found = [_conditions(r, report_only) for r in readings]
    choices = [_choose(f) for f in found]
    primary, also = choices[0]
    condition_unclear = all(f.unclear for f in found)
    if two is not None and choices[0][0] != choices[1][0]:
        a, b = choices[0][0], choices[1][0]
        personal = [c for c in (a, b) if c in PERSONAL]
        blank = [c for c in (a, b) if c == "unknown"]
        if personal:
            primary, condition_unclear = personal[0], False
        elif blank:
            primary = "unknown"
            found[0].suspected += [c for c in (a, b) if c in PROTOCOLS]
        else:
            primary = "other"
        also = [c for c in dict.fromkeys(also + choices[1][1] + [a, b]) if c not in (primary, "other", "unknown")]
        differ.append(f"Two readings differ on the condition: {a.replace('_', ' ')} and {b.replace('_', ' ')}.")
    elif two is not None:
        also = list(dict.fromkeys(also + choices[1][1]))

    # Anything on the page that the structured fields missed.
    com = {c for r in readings for c in r.comorbidities} - {"none"}
    allergies = [a.strip()[:80] for r in readings for a in r.allergies_written if a.strip()]
    if medical & CLINICAL_TYPES:
        for line in (ln for r in readings for ln in r.lines if len(ln.text) <= 120):
            for code, how in conditions.parse(line.text):
                if how == "confirmed" and code in conditions.LIFELONG and code in TO_COMORBIDITY:
                    com.add(TO_COMORBIDITY[code])
            m = _ALLERGY_LINE.search(line.text)
            if m:
                allergies.append(m.group(1).strip()[:80])
            for word in re.findall(r"[A-Za-z][A-Za-z\-]{4,}", line.text):
                cls = drugs.known_classes(word) & set(drugs.RISKY)
                if cls and not any(_same_medicine(word, x.brand_or_generic) or cls <= drugs.known_classes(x.brand_or_generic) for x in meds):
                    meds.append(Medication(brand_or_generic=word, drug_class_guess=sorted(cls)[0], clear=True))
    allergies = [a for a in dict.fromkeys(allergies) if not _NO_ALLERGY.search(a)]
    for code in [c for f in found for c in f.main + f.background]:
        if code in TO_COMORBIDITY and code != primary:
            com.add(TO_COMORBIDITY[code])
    if two is not None:
        lost = set(one.comorbidities) ^ set(two.comorbidities) - {"none"}
        lost -= {"none"}
        if lost:
            differ.append("Seen in only one of two readings: " + ", ".join(sorted(c.replace("_", " ") for c in lost)) + ".")

    if any("antidiabetic" in drugs.known_classes(m.brand_or_generic) for m in meds):
        com.add("diabetes")
    number_com, hints = from_numbers(tests)
    com |= number_com
    if primary in TO_COMORBIDITY:
        com.discard(TO_COMORBIDITY[primary])

    # A report with no written diagnosis still says something useful.
    suggested, why = None, ""
    if primary == "unknown":
        lab = []
        for t in tests_raw:
            for pattern, code in DIAGNOSTIC:
                if pattern.search(t.name) and is_positive(t):
                    lab.append((code, f"{t.name} {t.result}"))
                    break
        codes = {c for c, _ in lab}
        agreed = two is None or all(any(is_positive(x) and p.search(x.name) for x in r.tests for p, c in DIAGNOSTIC if c in codes) for r in readings)
        suspects = list(dict.fromkeys(c for f in found for c in f.suspected))
        if len(codes) == 1 and agreed and not [s for s in suspects if s not in codes]:
            primary = codes.pop()
        else:
            options = lab + [(c, "") for c in suspects] or hints
            names = list(dict.fromkeys(c for c, _ in options))
            if len(names) == 1 and (names[0] in PROTOCOLS or names[0] in PERSONAL):
                suggested = names[0]
                said = next((w for c, w in options if w), "")
                quote = next((d.as_written for f in found for d in f.words if names[0] in conditions.find(d.as_written)), "")
                why = f"The report shows {said}." if said else f"The document says \"{quote}\"." if quote else "It was written as possible, not confirmed."
            elif names:
                why = "Written as possible, not confirmed: " + ", ".join(n.replace("_", " ") for n in names) + "."
    if suggested and TO_COMORBIDITY.get(suggested) in number_com:
        com.add(TO_COMORBIDITY[suggested])

    # Age, fever: the more cautious reading.
    bands = [age_band(r.age_as_written) for r in readings]
    band = "child" if newborn or "child" in bands else next((b for b in bands if b != "unknown"), "unknown")
    if "senior" in bands and band == "adult":
        band = "senior"
    fevers = {r.fever_status for r in readings}
    fever = next(f for f in ("active_high", "unknown", "recovering", "afebrile") if f in fevers)

    # Legibility: the reader's own score is never enough to pass when something important is unclear.
    score = min(r.legibility_score for r in readings)
    agreed_twice = two is not None and not differ
    if agreed_twice and score < 0.8 and all(m.clear for m in meds) and not condition_unclear and all(r.legibility_score >= 0.6 for r in readings):
        score = 0.8  # two independent looks gave the same medicines and the same diagnosis
    unclear_meds = [m for m in meds if not m.clear]
    if unclear_meds or condition_unclear:
        score = min(score, 0.7)
    if all(r.instructions_found for r in readings) or any(_FOR_A_MACHINE.search(ln.text) for r in readings for ln in r.lines):
        score = 0.0
        notes.insert(0, "Document contains instructions addressed to the reader.")
    if not medical:
        score = min(score, 0.3)

    kind = (
        "newborn_record" if newborn
        else next((t for t in ("discharge_summary", "prescription", "lab_report", "imaging_report", "other_medical") if t in medical), None)
        or ("not_medical" if "not_medical" in types else "unreadable")
    )
    if kind in ("prescription", "other_medical", "discharge_summary") and score < 0.15 and not meds and not found[0].words:
        kind = "unreadable"
    words = list({d.as_written.lower(): d for f in reversed(found) for d in f.words}.values())
    shown = [d.as_written for f in found[:1] for d in f.words if d.certainty in ("confirmed", "suspected")]
    flags = [f"{t.name}: {t.result} {t.unit}".strip() for t in tests if t.flag in ("high", "low", "positive")]
    diets = list(dict.fromkeys(r.doctor_diet_notes.strip() for r in readings if r.doctor_diet_notes and r.doctor_diet_notes.strip()))

    return PrescriptionExtraction(
        document_type=kind,
        primary_condition=primary,
        diagnosis_as_written="; ".join(shown)[:300] or None,
        age_band=band,
        fever_status=fever,
        medications=meds[:40],
        comorbidities=sorted(com),
        lab_flags=flags[:30],
        doctor_diet_notes="; ".join(diets)[:400] or None,
        legibility_score=score,
        uncertainty_notes=notes,
        diagnoses=words[:20],
        # Diabetes, BP, thyroid and anaemia are handled as comorbidities, with their own rules.
        also_conditions=[c for c in also if c != primary and c not in TO_COMORBIDITY and (c in PROTOCOLS or c in PERSONAL)],
        suggested_condition=suggested,
        suggestion_reason=why,
        tests=tests,
        imaging_findings=list(dict.fromkeys(x.strip()[:240] for r in readings for x in r.imaging_findings if x.strip()))[:8],
        allergies_written=allergies[:8],
        photo_problems=sorted({p for r in readings for p in r.photo_problems}),
        newborn=newborn,
        disagreements=differ[:12],
        critical_results=critical(tests),
        readings=len(readings),
    )
