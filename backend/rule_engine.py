"""
Deterministic prescription-to-diet rules for every protocol. No AI, no network, no randomness.

The same extraction always gives the same draft. Every draft still needs a Registered Dietitian's approval.
"""
from __future__ import annotations

import re
from collections.abc import Collection

from drugs import HYPO_RISK, is_known, known_classes, lookalike, matches
from dishes import DISHES, NO_ALLERGY, PROTEIN_TAGS, STAPLES, allergen_tags, understood_allergies
from protocols import PACKAGES, PERSONAL, PROTOCOLS, Protocol
from schemas import DayPlan, DietDraft, PlanCode, PrescriptionExtraction

MIN_LEGIBILITY = 0.75

FLUOROQUINOLONE_STICKER = (
    "Print on dabba sticker: Keep a 2-hour gap between curd/buttermilk/milk and your antibiotic tablet."
)
LOW_SODIUM_MODIFIER = "LOW_SODIUM: Reduce rock salt by 50%."
DIABETIC_MODIFIER = "DIABETIC_SWAP: Low-GI replacements applied."

# ------------------------------------------------------------------ medicines
# Names add to the model's class guess and never overrule it downwards: if it calls Ciplox "other", the rule still fires.
def drug_classes(data: PrescriptionExtraction) -> set[str]:
    found = {med.drug_class_guess for med in data.medications}
    for med in data.medications:
        found |= known_classes(med.brand_or_generic)
        near = lookalike(med.brand_or_generic)
        if near:
            found.add(near[0])
    return found


# ------------------------------------------------------------------ gates
PERSONAL_COMORBIDITIES: dict[str, str] = {
    "kidney_disease": "Kidney disease: potassium, protein and fluid need individual planning.",
    "pregnancy": "Pregnancy: needs an individual plan.",
    "liver_disease": "Liver disease: protein, salt and fat need individual planning.",
    "heart_failure": "Heart failure: salt and fluid need exact limits.",
    "cancer": "Cancer: needs an individual plan.",
    "swallowing_difficulty": "Swallowing difficulty: food thickness must be prescribed.",
}
# Doctor's words that a standard menu could contradict. "Plenty of oral fluids" and "soft bland diet" do not match.
STRICT_ADVICE = re.compile(
    r"nil (?:by|per) (?:mouth|oral)|\bn\.?p\.?o\b|\bnbm\b|only (?:clear )?(?:liquid|fluid)s?|(?:liquid|fluid)s? (?:diet|only)|"
    r"clear (?:liquid|fluid)s?|(?:fluid|water|salt|protein|potassium) restrict\w*|restrict\w* (?:\w+ )?(?:fluid|water|salt|protein|potassium)|"
    r"low.?(?:protein|potassium|residue)|renal diet|salt.?free|no salt|tube feed\w*|ryle\w*|\bng feed\w*|\brt feed\w*|"
    r"gluten.?free|puree\w* diet|thicken\w*",
    re.IGNORECASE,
)


# ------------------------------------------------------------------ red list
def red_list_violations(plan: list[DayPlan], protocol: Protocol) -> list[str]:
    """Foods in an edited plan that this protocol prohibits."""
    found: list[str] = []
    for day in plan:
        for box, dishes in (("morning", day.morning), ("evening", day.evening)):
            for dish in dishes:
                for item in protocol.avoid:
                    hit = re.search(rf"\b(?:{item.pattern})\b", dish, re.IGNORECASE)
                    if hit:
                        found.append(f"Day {day.day} {box}: \"{dish}\" contains {hit.group(0)} ({item.title.lower()}).")
    return found


# ------------------------------------------------------------------ plan building
class CannotSubstitute(Exception):
    """A forbidden dish has no safe replacement, so a person must write this plan."""


FALLBACKS = ("lauki_soup", "moong_broth", "jeera_water", "lauki", "pumpkin", "khichdi", "daliya", "idli")


def _build_box(ids: list[str], forbid: frozenset[str], texture: int) -> list[str]:
    kept = {i for i in ids if not DISHES[i].tags & forbid}
    box: list[str] = []
    for dish_id in ids:
        if dish_id in kept:
            box.append(dish_id)
            continue
        # A staple is replaced by a staple when one is allowed.
        fallbacks = sorted(FALLBACKS, key=lambda i: i not in STAPLES) if dish_id in STAPLES else FALLBACKS
        for option in (*DISHES[dish_id].swaps, *fallbacks):
            dish = DISHES[option]
            if dish.tags & forbid or dish.texture > texture or option in kept or option in box:
                continue
            box.append(option)
            break
        else:
            raise CannotSubstitute(DISHES[dish_id].name)
    if STAPLES & set(ids) and not STAPLES & set(box):
        raise CannotSubstitute("the main dish of a box")
    return box


def build_plan(protocol: Protocol, start: str, forbid: Collection[str] = ()) -> list[DayPlan]:
    banned = frozenset(forbid) | protocol.forbid
    if protocol.diabetic:
        banned |= {"high_gi", "sweet"}
    stages = {s.code: s for s in protocol.stages}
    used: dict[str, int] = {}
    days: list[DayPlan] = []
    for number, code in enumerate(protocol.calendar[start], start=1):
        stage = stages[code]
        morning, evening = stage.menus[used.get(code, 0) % len(stage.menus)]
        used[code] = used.get(code, 0) + 1
        boxes = [_build_box(morning, banned, stage.texture), _build_box(evening, banned, stage.texture)]

        def has_protein(ids: list[str]) -> bool:
            return any(DISHES[i].tags & PROTEIN_TAGS for i in ids)

        if has_protein(morning + evening) and not has_protein(boxes[0] + boxes[1]):
            raise CannotSubstitute("the day's protein")
        days.append(
            DayPlan(
                day=number, stage=code, stage_label=stage.label, purpose=stage.purpose,
                morning=[DISHES[i].name for i in boxes[0]], evening=[DISHES[i].name for i in boxes[1]],
            )
        )
    return days


def starting_stage(protocol: Protocol, fever_status: str) -> str:
    first = protocol.stages[0].code
    if protocol.start == "fever" and fever_status not in ("active_high", "unknown"):
        return "stage_2"
    return first


def build_diet_draft(
    data: PrescriptionExtraction,
    selected_plan: PlanCode = "auto",
    allergies: str = "",
    signed_off: Collection[str] = (),
) -> DietDraft:
    reasons: list[str] = []  # any of these and no plan is drafted
    soft: list[str] = []  # any of these and the plan is only a suggestion
    alerts: list[str] = []
    stickers: list[str] = []
    modifiers: list[str] = []
    forbid: set[str] = set()
    protocol = PROTOCOLS.get(data.primary_condition)
    if protocol is None and data.primary_condition == "unknown":
        # No doctor's diagnosis was found. A suggestion can come from the report, or from the family. Never automatic.
        chosen = data.family_condition or data.suggested_condition
        if chosen:
            protocol = PROTOCOLS.get(chosen)
            label = protocol.name if protocol else PERSONAL.get(chosen, ("Something else", ""))[0]
            if data.family_condition:
                soft.append(f"The family says the illness is: {label}. No document that was read states it.")
            else:
                soft.append(f"No doctor's diagnosis was found. {data.suggestion_reason} This may point to {label}.")
            if data.family_condition and data.suggested_condition and data.family_condition != data.suggested_condition:
                soft.append(f"The report suggests something different. {data.suggestion_reason}")

    # 1. Hard safety gates: no plan is drafted at all
    if data.document_type == "unreadable":
        reasons.append("The document could not be read.")
    if data.document_type == "not_medical":
        reasons.append("This does not look like a medical document.")
    if data.newborn:
        reasons.append("This is a newborn baby's record. Please upload the mother's own discharge summary.")
    # Written as "not >=" so an unexpected value can never slip through as readable.
    if not data.legibility_score >= MIN_LEGIBILITY:
        reasons.append(f"Legibility {data.legibility_score:.2f} is below the {MIN_LEGIBILITY:.2f} safety limit.")
    if data.age_band == "child" and not data.newborn:
        reasons.append("Child under 12: portions and nutrients depend on age and weight.")
    if protocol is None:
        code = data.primary_condition
        if code == "unknown":
            code = data.family_condition or data.suggested_condition or code
        name, why = PERSONAL.get(code, ("", ""))
        more = f" {data.suggestion_reason}" if data.suggestion_reason else ""
        if name:
            reasons.append(f"{name}: {why[0].lower()}{why[1:]}")
        elif data.primary_condition == "unknown" and data.document_type in ("lab_report", "imaging_report"):
            reasons.append(f"This report has test results but no doctor's diagnosis, so no plan is chosen from it.{more}")
        elif data.primary_condition == "unknown":
            reasons.append(f"No clear diagnosis was found on the document.{more}")
        else:
            written = f" The document says: {data.diagnosis_as_written}." if data.diagnosis_as_written else ""
            reasons.append(f"The condition has no standard protocol, so a dietitian writes this plan.{written}")
    reasons += [why for code, why in PERSONAL_COMORBIDITIES.items() if code in data.comorbidities]
    advice = data.doctor_diet_notes and STRICT_ADVICE.search(data.doctor_diet_notes)
    if advice:
        reasons.append(f"The doctor gave a strict food instruction (\"{advice.group(0)}\").")
    reasons += [f"{PERSONAL[c][0]}: also written on the document." for c in data.also_conditions if c in PERSONAL]
    if protocol and selected_plan not in ("auto", protocol.package):
        reasons.append(
            f"The family chose {PACKAGES[selected_plan][0]}, but the document reads as {protocol.name}."
        )

    # 2. Comorbidities, worked out even when the draft is blocked so the dietitian still sees them
    drugs = drug_classes(data)
    com = set(data.comorbidities)
    others = [PROTOCOLS[c] for c in data.also_conditions if c in PROTOCOLS and PROTOCOLS[c] is not protocol]
    both = ([protocol] if protocol else []) + others
    for extra in others:
        forbid |= extra.forbid
        alerts.append(f"Also written: {extra.name}. Its food limits are applied as well.")
    diabetic = "diabetes" in com or "antidiabetic" in drugs or any(p.diabetic for p in both)
    if diabetic:
        modifiers.append(DIABETIC_MODIFIER)
        forbid |= {"high_gi", "sweet"}
        alerts.append(
            "Diabetic: ripe banana, boiled potato and plain white rice are swapped for moong broth, "
            "soft paneer/tofu mash and broken wheat daliya."
        )
        alerts.append("Dietitian: khichdi, idli and fruit still carry carbohydrate. Review portion sizes.")
    if com & {"hypertension", "heart_disease"} or any(p.low_sodium for p in both):
        modifiers.append(LOW_SODIUM_MODIFIER)
    if "heart_disease" in com:
        forbid.add("fat")
        alerts.append("Heart disease: ghee is left out.")
    if "thyroid" in com:
        forbid.add("soy")
        alerts.append("Thyroid: soy and tofu are left out.")
    if "anaemia" in com:
        alerts.append("Dietitian: anaemia noted. Consider palak dal, ragi and vitamin C fruit if the stage allows.")

    # 3. Medicines
    def sticker(text: str) -> None:
        stickers.append(text)
        alerts.append(text)

    if "fluoroquinolone" in drugs:
        forbid.add("paneer")
        sticker(FLUOROQUINOLONE_STICKER)
        if diabetic:
            alerts.append(
                "Dietitian: tofu is used instead of paneer because of the antibiotic. Check that the tofu is not "
                "calcium-set, or keep the same 2-hour gap."
            )
    if "tetracycline" in drugs:
        forbid.add("paneer")
        sticker("Print on dabba sticker: Keep a 2-hour gap between curd/buttermilk/milk and your doxycycline capsule.")
    if "iron" in drugs:
        sticker("Print on dabba sticker: Keep a 2-hour gap between milk, curd, tea or coffee and your iron tablet.")
    if "thyroid_hormone" in drugs:
        forbid.add("soy")
        sticker(
            "Print on dabba sticker: Take your thyroid tablet with water on an empty stomach, 30 to 60 minutes before "
            "the morning box, as your doctor advised."
        )
    if "bisphosphonate" in drugs:
        sticker("Print on dabba sticker: Take your bone tablet with plain water at least 30 minutes before the morning box.")
    if any(matches(x.brand_or_generic, HYPO_RISK) for x in data.medications):
        sticker("Print on dabba sticker: Do not skip or delay this meal after your diabetes tablet or insulin.")
    if "vitamin_k_antagonist" in drugs:
        forbid.add("vit_k")
        alerts.append("Blood thinner (warfarin type): spinach is left out. Dietitian to keep green vegetables steady.")
    if "potassium_sparing" in drugs:
        forbid.add("high_k")
        alerts.append("Potassium-sparing tablet: banana, potato, coconut water and spinach are left out.")
    if "ace_inhibitor_arb" in drugs:
        alerts.append("Dietitian: BP tablet can raise potassium. Check potassium before coconut water or salt substitute.")
    if "antitubercular" in drugs:
        alerts.append("Dietitian: TB medicines. Check the empty-stomach instruction and vitamin B6.")
    if "linezolid" in drugs:
        alerts.append("Dietitian: linezolid. No aged cheese, long-fermented or soy-sauce foods.")
    if "steroid" in drugs:
        alerts.append("Dietitian: steroid. Watch blood sugar and salt.")
    for x in data.medications:
        near = lookalike(x.brand_or_generic)
        if near:
            alerts.append(
                f"Medicine \"{x.brand_or_generic}\" is not in our list but is close to {near[1].title()}. Its food rule is applied "
                "until the dietitian checks."
            )
            soft.append(f"Check the medicine written as \"{x.brand_or_generic}\" (it may be {near[1].title()}).")
    unclear = [x.brand_or_generic for x in data.medications if x.drug_class_guess == "unknown" and not is_known(x.brand_or_generic)]
    if unclear:
        alerts.append(f"Medicine class not identified: {', '.join(unclear)}. Dietitian to check food interactions.")

    # 4. Allergies reported by the family
    if not NO_ALLERGY.fullmatch(allergies):
        blocked = allergen_tags(allergies)
        forbid |= blocked
        alerts.insert(0, f"Family reported allergies: {allergies}. Check every dish.")
        if not understood_allergies(allergies):
            reasons.append("An allergy was reported that the kitchen rules do not know. A dietitian must check every dish.")

    if data.allergies_written:
        forbid |= allergen_tags("; ".join(data.allergies_written))
        alerts.insert(0, f"Allergy written on the document: {', '.join(data.allergies_written)}. Check every dish.")
        soft.append(f"An allergy is written on the document: {', '.join(data.allergies_written)}.")
    for result in data.critical_results:
        alerts.insert(0, f"{result} is far outside the usual range. Please call your doctor today.")
        soft.append(f"Far outside the usual range: {result}.")
    soft += [d for d in data.disagreements if d.startswith("Two readings differ")]

    draft = DietDraft(
        status="MANUAL_REVIEW_REQUIRED",
        protocol_code=protocol.code if protocol else None,
        clinical_alerts=alerts + [f"Dietitian: {n}" for n in (protocol.notes if protocol else ())],
        sticker_alerts=stickers,
        kitchen_modifiers=modifiers,
        danger_signs=list(protocol.danger) if protocol else [],
        forbidden_tags=sorted(forbid),
        selected_plan=selected_plan,
        manual_review_reasons=reasons + soft,
    )
    if reasons or protocol is None:
        return draft

    # 5. The plan
    start = starting_stage(protocol, data.fever_status)
    try:
        draft.plan = build_plan(protocol, start, forbid)
    except CannotSubstitute as exc:
        draft.manual_review_reasons.append(f"No safe replacement was found for {exc}.")
        return draft
    draft.starting_stage = start
    for extra in others:
        clash = red_list_violations(draft.plan, extra)
        if clash:
            draft.manual_review_reasons.append(f"The {protocol.name} menu has foods to avoid in {extra.name}. {clash[0]}")
            draft.plan, draft.starting_stage = [], None
            return draft
    if soft:
        return draft
    if protocol.pre_approved or protocol.code in signed_off:
        draft.status = "PENDING_DIETITIAN_APPROVAL"
    else:
        draft.manual_review_reasons.append(
            f"The {protocol.name} protocol has not been signed off by a Registered Dietitian yet. "
            "The plan is a suggestion only."
        )
    return draft
