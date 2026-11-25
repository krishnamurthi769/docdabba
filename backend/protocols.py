"""
Recovery protocols, one per condition. Plain data: no AI writes here.

Typhoid is DocDabba's own protocol from the founder's playbook. Every other protocol is a draft from general dietary
practice and stays in manual review until a Registered Dietitian signs it off in the dashboard. Editing a protocol
changes its fingerprint, which cancels the sign-off.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Literal

from dishes import DISHES

StartRule = Literal["fever", "first"]
PackageCode = Literal["typhoid", "digestive", "post_surgery", "maternity", "long_term", "personal"]


@dataclass(frozen=True)
class Avoid:
    title: str
    why: str
    pattern: str  # checked against every dish a dietitian types


@dataclass(frozen=True)
class StageDef:
    code: str
    label: str
    texture: int
    purpose: str
    menus: list[tuple[list[str], list[str]]]


@dataclass(frozen=True)
class Protocol:
    code: str
    name: str
    package: PackageCode
    summary: str
    start: StartRule
    stages: list[StageDef]
    avoid: list[Avoid]
    danger: list[str]
    forbid: frozenset[str] = frozenset()
    low_sodium: bool = False
    diabetic: bool = False
    notes: tuple[str, ...] = ()
    pre_approved: bool = False
    calendar: dict[str, list[str]] = field(default_factory=dict)

    def fingerprint(self) -> str:
        data = {
            "start": self.start, "forbid": sorted(self.forbid), "low": self.low_sodium, "dm": self.diabetic,
            "cal": self.calendar, "notes": self.notes,
            "stages": [[s.code, s.label, s.texture, [[[_content(d) for d in box] for box in m] for m in s.menus]] for s in self.stages],
            "avoid": [[a.title, a.why, a.pattern] for a in self.avoid], "danger": self.danger, "summary": self.summary,
        }
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _content(dish_id: str) -> list:
    d = DISHES[dish_id]
    return [d.name, d.texture, sorted(d.tags)]


# ------------------------------------------------------------------ building blocks
def m(morning: str, evening: str) -> tuple[list[str], list[str]]:
    return morning.split(), evening.split()


THREE = {
    "stage_1": ["stage_1"] * 2 + ["stage_2"] * 3 + ["stage_3"] * 2,
    "stage_2": ["stage_2"] * 3 + ["stage_3"] * 4,
    "stage_3": ["stage_3"] * 7,
}
STEADY = {"steady": ["steady"] * 7}

LIQUID = ("Semi-Liquid", "Semi-liquid. Zero chewing strain; hydrates and calms intestinal swelling.")
SOFT = ("Soft & Bland", "Soft and bland. Adds gentle calories and plant protein to fight weakness.")
STRONG = ("Strength Building", "Strength building. Moves the gut safely back towards normal food.")


def three(one, two, strong, textures=(0, 1, 1), purposes=(LIQUID[1], SOFT[1], STRONG[1])) -> list[StageDef]:
    labels = (LIQUID[0], SOFT[0], STRONG[0])
    return [
        StageDef(f"stage_{i + 1}", labels[i], textures[i], purposes[i], menus)
        for i, menus in enumerate((one, two, strong))
    ]


def steady(label: str, purpose: str, menus) -> list[StageDef]:
    return [StageDef("steady", label, 2, purpose, menus)]


HIGH_FIBRE = Avoid(
    "High-fibre millets and rotis",
    "Jowar, bajra, brown rice and raw oats scrape an intestinal lining that is already inflamed.",
    r"jowar|bajra|ragi|millets?|rotis?|chapatis?|phulkas?|brown rice|oats",
)
RAW = Avoid(
    "Raw salads and unpeeled fruit",
    "Raw cucumber, onion and tomato are rough to digest and can carry germs when immunity is low.",
    r"raw|salads?|cucumbers?|onions?|tomato(?:es)?|unpeeled",
)
RAW_ONLY = Avoid(
    "Raw salads and cut fruit from outside", "Raw food can carry germs while the body is weak.", r"raw|salads?|unpeeled"
)
FATTY_PATTERN = r"ghee|butter(?!milk)|cream|malai|deep.?fried|fried|vanaspati|cheese"
SPICE = Avoid(
    "Chillies, garam masala, heavy tadka",
    "Chillies, refined oils and strong spices irritate the gut wall and slow healing.",
    r"chill?i(?:es|s)?|chill?y|mirchi|masala|tadka|refined oil|deep.?fried|fried|pakod\w*|bhaji|vada|puri",
)
HOT = Avoid(
    "Chillies, masala and oily tadka", "They bring oil and salt the body does not need now.", SPICE.pattern
)
SAT_FAT = Avoid("Ghee, butter, cream and fried food", "They raise cholesterol and weight.", FATTY_PATTERN)
GAS = Avoid(
    "Toor dal and gas-forming foods",
    "Toor dal, rajma, chana, cabbage and cauliflower cause gas and stretch a swollen bowel. We use yellow moong dal only.",
    r"cabbage|cauliflower|gobi|toor|tur dal|arhar|rajma|chana|chole|chickpeas?",
)
DARK = Avoid(
    "Beetroot and dark red foods",
    "They can colour vomit or stool and hide, or look like, bleeding.",
    r"beet\w*|pomegranate|tomato(?:es)?|red grape\w*|watermelon",
)
FATTY = Avoid(
    "Ghee, butter, cream and fried food",
    "Fat is slow to digest and heavy on a weak stomach or liver.",
    FATTY_PATTERN,
)
FRIED = Avoid(
    "Fried and oily food", "It is heavy on a weak stomach.", r"deep.?fried|fried|pakod\w*|bhaji|vada|puri|vanaspati"
)
SWEET = Avoid(
    "Sugar, jaggery, sweets and juice",
    "They raise blood sugar quickly.",
    r"sugar|jaggery|bella|honey|sweets?|laddus?|halwa|juice|soft drink",
)
HIGH_GI = Avoid(
    "White rice, potato, ripe banana",
    "They turn into sugar quickly. We use broken wheat, millets and pulses.",
    r"white rice|boiled rice|mashed rice|potato(?:es)?|banana|sabudana|maida|ganji",
)
SALTY = Avoid(
    "Pickle, papad, packaged and salty food",
    "Salt holds water in the body and raises blood pressure.",
    r"pickles?|papads?|chips|packaged|sauce|namkeen|extra salt|bakery",
)
MILK = Avoid(
    "Plain milk and paneer",
    "The gut often cannot digest milk sugar for some days after an infection. Small amounts of fresh curd are easier.",
    r"(?<!butter)milk(?!-free)|paneer|cheese|khoa",
)
ACID = Avoid(
    "Citrus, tomato, coffee, tea and vinegar",
    "They add to stomach acid.",
    r"orange|lemon|lime|tomato(?:es)?|coffee|tea|vinegar|tamarind|imli|pickles?",
)
REFINED = Avoid(
    "Maida, bakery food and chillies",
    "They harden the stool or burn while passing.",
    r"maida|bakery|biscuits?|bread|chill?i(?:es|s)?|masala|fried",
)
TEA_IRON = Avoid(
    "Tea, coffee and milk with iron-rich meals",
    "They block iron from being absorbed.",
    r"\btea\b|coffee|(?<!butter)milk",
)
ALCOHOL = Avoid("Alcohol", "It damages a healing liver and reacts with many medicines.", r"alcohol|wine|beer")

DANGER_FEVER = [
    "Fever above 103°F, or fever that comes back",
    "Confusion, unusual sleepiness or fits",
    "Cannot keep fluids down, or very little urine",
]
DANGER_BELLY = ["Severe or worsening belly pain", "Blood in stool or black stool"]
DANGER_HEART = ["Chest pain or breathlessness", "Face, arm or speech weakness", "Severe headache with very high BP"]

PROTOCOLS: dict[str, Protocol] = {}


def add(p: Protocol) -> None:
    calendar = THREE if p.stages[0].code == "stage_1" else STEADY
    p = Protocol(**{**p.__dict__, "calendar": calendar})
    assert p.code not in PROTOCOLS
    PROTOCOLS[p.code] = p


# ------------------------------------------------------------------ fever and infection
add(Protocol(
    code="typhoid", name="Typhoid", package="typhoid", start="fever", pre_approved=True,
    summary="Low in fibre, high in fluid and easy to digest. The food changes as the gut heals.",
    stages=three(
        [m("khichdi_thin apple", "veg_soup ganji"), m("khichdi_thin apple", "veg_soup curd_rice")],
        [m("upma banana", "moong_soup mashed_rice potato"), m("idli banana", "moong_soup mashed_rice potato")],
        [m("daliya buttermilk", "soft_rice thick_dal pumpkin turmeric_milk"),
         m("khichdi buttermilk", "soft_rice thick_dal pumpkin turmeric_milk")],
    ),
    avoid=[HIGH_FIBRE, RAW, SPICE, GAS], forbid=frozenset({"high_fibre", "gas", "raw", "acidic"}),
    danger=DANGER_BELLY + DANGER_FEVER,
))
add(Protocol(
    code="dengue", name="Dengue", package="typhoid", start="first",
    summary="Fluids first, in every box. Dengue can turn serious just as the fever drops, so everyone starts at stage 1.",
    stages=three(
        [m("khichdi_thin coconut_water apple", "veg_soup ganji barley_water"),
         m("kanji_moong coconut_water pear", "lauki_soup ganji buttermilk")],
        [m("idli papaya coconut_water", "moong_soup soft_rice lauki"),
         m("upma papaya barley_water", "moong_soup khichdi pumpkin")],
        [m("daliya papaya buttermilk", "soft_rice thick_dal lauki"),
         m("veg_khichdi pear buttermilk", "soft_rice thick_dal pumpkin")],
        purposes=("Semi-liquid with fluid in every box, to protect against dehydration.",
                  "Soft meals, still with extra fluid.", "Protein and calories for the weakness after dengue."),
    ),
    avoid=[DARK, SPICE, FATTY, RAW_ONLY], forbid=frozenset({"dark_red", "fat", "raw", "gas"}),
    danger=["Severe belly pain or repeated vomiting", "Bleeding from gums or nose, or black stool",
            "Cold hands, restlessness or drowsiness", "Very little urine"],
))
add(Protocol(
    code="viral_fever", name="Viral fever", package="typhoid", start="fever",
    summary="Warm fluids and light meals until appetite comes back.",
    stages=three(
        [m("khichdi_thin apple", "veg_soup ganji"), m("kanji_moong pear", "pumpkin_soup ganji")],
        [m("idli banana", "moong_soup mashed_rice lauki"), m("upma papaya", "moong_soup khichdi pumpkin")],
        [m("veg_khichdi papaya", "soft_rice thick_dal beans_palya"), m("daliya buttermilk", "phulka thick_dal lauki")],
        textures=(0, 1, 2),
        purposes=("Warm fluids and energy while there is no appetite.", SOFT[1], "Back to normal food, with protein."),
    ),
    avoid=[SPICE, RAW_ONLY, FRIED], forbid=frozenset({"raw", "gas"}), danger=DANGER_FEVER + ["Breathlessness or a rash that bleeds"],
))
add(Protocol(
    code="malaria", name="Malaria", package="typhoid", start="fever",
    summary="Fluids between fever spikes, then iron and protein to rebuild the blood.",
    stages=three(
        [m("khichdi_thin coconut_water", "veg_soup ganji"), m("kanji_moong apple", "moong_soup ganji")],
        [m("idli banana", "moong_soup mashed_rice pumpkin"), m("upma papaya", "moong_soup khichdi lauki")],
        [m("daliya guava", "soft_rice palak_dal beans_palya"), m("ragi_malt idli", "phulka palak_dal pumpkin")],
        textures=(0, 1, 2),
        purposes=("Fluids and easy energy between fever spikes.", SOFT[1], "Iron-rich food to rebuild blood after malaria."),
    ),
    avoid=[SPICE, RAW_ONLY, FRIED], forbid=frozenset({"raw", "gas"}),
    danger=DANGER_FEVER + ["Yellow eyes, dark urine or severe paleness"],
))
add(Protocol(
    code="chikungunya", name="Chikungunya", package="typhoid", start="fever",
    summary="Light meals for the fever, then protein and calcium for weeks of joint pain.",
    stages=three(
        [m("khichdi_thin coconut_water", "veg_soup ganji"), m("kanji_moong apple", "pumpkin_soup ganji")],
        [m("idli papaya", "moong_soup khichdi lauki"), m("upma banana", "moong_soup mashed_rice pumpkin")],
        [m("ragi_milk idli", "phulka thick_dal paneer_bhurji"), m("daliya badam", "soft_rice palak_dal beans_palya")],
        textures=(0, 1, 2),
        purposes=("Fluids and easy energy.", SOFT[1], "Protein and calcium for sore joints."),
    ),
    avoid=[SPICE, RAW_ONLY, FRIED], forbid=frozenset({"raw"}), danger=DANGER_FEVER + ["Joint that is hot and cannot be moved"],
))
add(Protocol(
    code="respiratory_infection", name="Pneumonia and chest infection", package="typhoid", start="fever",
    summary="Warm, easy to swallow and rich in protein, in small portions that do not tire the patient.",
    stages=three(
        [m("khichdi_thin apple", "moong_soup ganji"), m("kanji_moong pear", "pumpkin_soup ganji")],
        [m("idli banana", "moong_soup khichdi pumpkin"), m("upma papaya", "drumstick_soup mashed_rice lauki")],
        [m("daliya guava", "phulka thick_dal paneer_bhurji"), m("veg_khichdi papaya", "soft_rice thick_dal beans_palya")],
        textures=(0, 1, 2),
        purposes=("Warm fluids that loosen the chest.", SOFT[1], "Protein to rebuild muscle lost to infection."),
    ),
    avoid=[SPICE, FRIED, Avoid("Cold and refrigerated food", "It can set off coughing.", r"ice\w*|cold|chilled|refrigerated")],
    forbid=frozenset({"raw", "gas"}), danger=["Breathlessness at rest or blue lips", "Coughing blood", "Confusion or drowsiness"],
))
add(Protocol(
    code="urinary_infection", name="Urine infection (UTI)", package="typhoid", start="fever",
    summary="Plenty of fluid in every box, with light home food.",
    stages=three(
        [m("khichdi_thin coconut_water", "lauki_soup ganji barley_water"), m("kanji_moong barley_water", "veg_soup ganji buttermilk")],
        [m("idli coconut_water", "moong_soup soft_rice lauki"), m("upma barley_water", "moong_soup khichdi ridge")],
        [m("daliya buttermilk", "phulka thick_dal lauki"), m("veg_khichdi coconut_water", "soft_rice thick_dal beans_palya")],
        textures=(0, 1, 2),
        purposes=("Fluids to flush the infection.", "Soft meals, still high in fluid.", "Normal food with good fluid."),
    ),
    avoid=[HOT, SALTY, Avoid("Coffee, tea and cola", "They irritate the bladder.", r"coffee|\btea\b|cola")],
    forbid=frozenset({"raw"}), danger=["High fever with shivering or back pain", "Blood in urine", "Very little urine, or vomiting"],
))

# ------------------------------------------------------------------ stomach and liver
add(Protocol(
    code="gastroenteritis", name="Loose motions and vomiting", package="digestive", start="first",
    summary="Gentle, binding food with no milk. ORS stays as your doctor advised.",
    stages=three(
        [m("ganji apple", "moong_broth ganji"), m("khichdi_thin apple", "lauki_soup ganji")],
        [m("idli banana", "khichdi potato"), m("soft_rice curd apple", "khichdi lauki")],
        [m("upma banana", "soft_rice thick_dal lauki"), m("idli buttermilk", "khichdi pumpkin")],
        purposes=("Replaces fluid and rests the gut.", "Binding food that is easy to absorb.", STRONG[1]),
    ),
    avoid=[MILK, HIGH_FIBRE, SPICE, RAW, FATTY, GAS],
    forbid=frozenset({"milk", "paneer", "high_fibre", "fat", "gas", "raw", "acidic", "sweet", "vit_k"}),
    danger=["Sunken eyes, very little urine or fainting", "Blood in stool", "Vomiting everything for 6 hours"],
))
add(Protocol(
    code="gastritis", name="Acidity, gastritis and ulcer", package="digestive", start="first",
    summary="Bland and low in acid, in modest portions.",
    stages=three(
        [m("khichdi_thin apple", "lauki_soup ganji"), m("kanji_moong pear", "pumpkin_soup ganji")],
        [m("idli banana", "moong_soup soft_rice lauki"), m("upma pear", "khichdi pumpkin")],
        [m("oats_water banana", "soft_rice thick_dal lauki"), m("daliya papaya", "phulka thick_dal ridge")],
        textures=(0, 1, 2),
        purposes=("Rests an irritated stomach.", "Soft food that does not set off acid.", "Regular mild meals to prevent a return."),
    ),
    avoid=[ACID, SPICE, FATTY, GAS], forbid=frozenset({"acidic", "fat", "gas", "raw", "milk"}),
    danger=["Vomiting blood or black stool", "Sudden severe stomach pain", "Weight loss or trouble swallowing"],
))
add(Protocol(
    code="jaundice", name="Jaundice and hepatitis", package="digestive", start="first",
    summary="Very low in fat, with clean carbohydrate and modest protein, while the liver recovers.",
    stages=three(
        [m("ganji apple coconut_water", "moong_broth ganji"), m("khichdi_thin pear", "veg_soup ganji")],
        [m("idli banana", "soft_rice thick_dal lauki"), m("upma papaya", "khichdi pumpkin")],
        [m("daliya papaya", "phulka thick_dal lauki"), m("idli banana", "soft_rice thick_dal beans_palya")],
        textures=(0, 1, 2),
        purposes=("Fluids and energy without any fat.", "Soft food, no ghee.", "Normal food, still with no ghee or oil."),
    ),
    avoid=[FATTY, ALCOHOL, SPICE, RAW_ONLY, Avoid("Roadside sugarcane juice", "It is a common source of the same virus.", r"sugar ?cane")],
    forbid=frozenset({"fat", "raw", "gas", "nuts", "milk"}),
    danger=["Confusion, drowsiness or changed sleep", "Bleeding, or swelling of the belly", "Cannot keep food down"],
))
add(Protocol(
    code="piles_fissure", name="Constipation, piles and fissure", package="digestive", start="first",
    summary="Soft fibre and plenty of fluid, so stool passes without strain.",
    stages=three(
        [m("ragi_malt papaya", "veg_soup khichdi_thin"), m("ragi_malt pear", "lauki_soup khichdi_thin")],
        [m("oats_water papaya", "millet_khichdi lauki buttermilk"), m("daliya papaya", "millet_khichdi ridge buttermilk")],
        [m("oats_water guava", "phulka palak_dal lauki"), m("daliya papaya", "jowar thick_dal ridge")],
        textures=(1, 1, 2),
        purposes=("Soft, moist food with fluid.", "Soluble fibre to soften stool.", "Regular fibre to prevent a return."),
    ),
    avoid=[REFINED, SPICE], forbid=frozenset({"gas"}),
    danger=["Heavy or continuing bleeding", "Severe pain with fever", "No stool or gas with a swollen belly"],
))

# ------------------------------------------------------------------ surgery and injury
add(Protocol(
    code="post_surgery", name="After surgery", package="post_surgery", start="first",
    summary="Moves from liquids to soft food to protein, only as your surgeon's discharge note allows.",
    stages=three(
        [m("khichdi_thin apple", "veg_soup ganji"), m("kanji_moong pear", "pumpkin_soup moong_broth ganji")],
        [m("idli papaya", "khichdi paneer_mash lauki"), m("upma banana", "moong_soup mashed_rice pumpkin")],
        [m("daliya papaya turmeric_milk", "phulka thick_dal paneer_bhurji"),
         m("veg_khichdi pear buttermilk", "soft_rice thick_dal beans_palya")],
        textures=(0, 1, 2),
        purposes=("Rests the gut after anaesthesia.", "Soft protein so the wound starts to heal.", "Protein for healing, fibre to avoid straining."),
    ),
    avoid=[SPICE, GAS, FRIED, RAW_ONLY], forbid=frozenset({"gas", "raw"}),
    notes=("Confirm with the discharge note that oral feeding is allowed, and from which stage.",),
    danger=["Fever, pus or redness at the wound", "Vomiting, or a swollen belly with no gas passed", "Leg swelling or sudden breathlessness"],
))
add(Protocol(
    code="fracture", name="Fracture and bone surgery", package="post_surgery", start="first",
    summary="Calcium and protein for bone, with fibre because the patient is not moving much.",
    stages=three(
        [m("ragi_malt apple", "khichdi_thin drumstick_soup"), m("khichdi_thin pear", "moong_soup ganji")],
        [m("ragi_milk idli", "khichdi paneer_mash lauki"), m("daliya papaya turmeric_milk", "moong_soup mashed_rice pumpkin")],
        [m("ragi_milk badam idli", "phulka palak_dal paneer_bhurji"), m("daliya guava curd", "ragi_mudde thick_dal beans_palya")],
        textures=(1, 1, 2),
        purposes=("Light food after the injury or surgery.", "Soft protein and calcium.", "Calcium, protein and fibre every day."),
    ),
    avoid=[HOT, SALTY, FRIED], forbid=frozenset({"raw"}),
    danger=["Numb, cold or blue fingers or toes", "Severe pain under the plaster", "Leg swelling or sudden breathlessness"],
))

# ------------------------------------------------------------------ mother
add(Protocol(
    code="maternity", name="After delivery", package="maternity", start="first",
    summary="Warm traditional food for healing and breastfeeding, gentle on mother and baby.",
    stages=three(
        [m("khichdi_thin ajwain_water", "veg_soup ginger_rice moong_soup"), m("methi_khichdi ajwain_water", "drumstick_soup mashed_rice")],
        [m("methi_khichdi badam_milk", "ginger_rice thick_dal lauki"), m("daliya papaya turmeric_milk", "drumstick_soup mashed_rice pumpkin")],
        [m("ragi_milk badam", "phulka palak_dal lauki"), m("methi_khichdi til_laddu", "ginger_rice thick_dal ridge")],
        textures=(1, 1, 2),
        purposes=("Warm, light food for the first days.", "Protein, calcium and fluid for milk supply.", "Full meals with iron and calcium."),
    ),
    avoid=[HOT, GAS, RAW_ONLY, Avoid("Strong coffee and tea", "Caffeine passes into breast milk.", r"coffee|\btea\b|cola")],
    forbid=frozenset({"gas", "raw", "dark_red"}),
    danger=["Heavy bleeding", "Fever or foul discharge", "Severe headache, blurred vision or fits", "Painful red breast or calf"],
))

# ------------------------------------------------------------------ long term
add(Protocol(
    code="diabetes", name="Diabetes", package="long_term", start="first", diabetic=True,
    summary="Low-GI millets, pulses and vegetables at the same time every day.",
    stages=steady("Steady week", "Slow carbohydrate and protein at fixed times to keep sugar even.", [
        m("oats_water guava", "phulka palak_dal lauki"), m("millet_khichdi buttermilk", "jowar thick_dal beans_palya"),
        m("idli sprouts", "ragi_mudde palak_dal ridge"), m("daliya badam", "phulka tofu_bhurji beans_palya"),
    ]),
    avoid=[SWEET, HIGH_GI, HOT, SAT_FAT], forbid=frozenset({"sweet"}),
    danger=["Sweating, shaking or confusion: sugar may be low", "Sugar above 300, or vomiting", "A wound on the foot"],
))
add(Protocol(
    code="hypertension", name="High blood pressure and heart care", package="long_term", start="first", low_sodium=True,
    summary="Half the salt and almost no fat, with vegetables, pulses and whole grain.",
    stages=steady("Steady week", "Low salt and low fat to ease the load on the heart.", [
        m("oats_water papaya", "phulka thick_dal lauki"), m("daliya guava", "jowar thick_dal beans_palya"),
        m("idli pear", "millet_khichdi ridge buttermilk"), m("ragi_malt badam", "phulka tofu_bhurji lauki"),
    ]),
    avoid=[SALTY, SAT_FAT, HOT], forbid=frozenset({"fat"}), danger=DANGER_HEART,
))
add(Protocol(
    code="anaemia", name="Anaemia (low iron)", package="long_term", start="first",
    summary="Iron from greens, ragi and dates, with vitamin C fruit to absorb it.",
    stages=steady("Steady week", "Iron with vitamin C in the same box, and no milk beside it.", [
        m("ragi_malt guava", "phulka palak_dal beet_carrot"), m("daliya orange dates", "jowar palak_dal beans_palya"),
        m("idli guava", "ragi_mudde palak_dal beet_carrot"), m("millet_khichdi orange", "phulka thick_dal beet_carrot"),
    ]),
    avoid=[TEA_IRON, HOT], forbid=frozenset({"milk"}),
    danger=["Breathless at rest or fainting", "Chest pain or a racing heart", "Black stool or heavy bleeding"],
))
add(Protocol(
    code="tuberculosis", name="Tuberculosis", package="long_term", start="first",
    summary="High protein and extra calories through months of treatment.",
    stages=steady("Steady week", "More protein and energy to regain lost weight.", [
        m("ragi_milk banana badam", "phulka thick_dal paneer_bhurji"), m("idli badam_milk", "soft_rice palak_dal lauki curd"),
        m("daliya banana turmeric_milk", "phulka palak_dal paneer_bhurji"), m("veg_khichdi dates", "soft_rice thick_dal beans_palya curd"),
    ]),
    avoid=[ALCOHOL, HOT, RAW_ONLY], forbid=frozenset({"raw"}),
    danger=["Yellow eyes or dark urine", "Coughing blood", "Blurred or changed colour vision"],
))
add(Protocol(
    code="thyroid", name="Thyroid (underactive)", package="long_term", start="first",
    summary="Balanced, fibre-rich meals timed around the thyroid tablet, with no soy.",
    stages=steady("Steady week", "Balanced meals that leave the tablet time to work.", [
        m("daliya guava", "phulka thick_dal lauki"), m("idli papaya", "jowar palak_dal beans_palya"),
        m("oats_water pear", "millet_khichdi ridge buttermilk"), m("upma guava", "phulka paneer_bhurji lauki"),
    ]),
    avoid=[Avoid("Soy and tofu", "They reduce how much of the tablet is absorbed.", r"soya?|tofu"),
           Avoid("Raw cabbage and cauliflower", "Large raw amounts can slow the thyroid.", r"cabbage|cauliflower|gobi"), SWEET, SAT_FAT],
    forbid=frozenset({"soy", "sweet", "fat"}),
    danger=["Severe drowsiness or feeling very cold", "Chest pain or a racing heart", "Swelling of face or breathlessness"],
))
add(Protocol(
    code="senior_care", name="Senior citizen care", package="long_term", start="first",
    summary="Soft, easy to chew and rich in protein, with enough fibre and fluid.",
    stages=[StageDef("steady", "Steady week", 1, "Soft protein and calcium to keep strength and balance.", [
        m("ragi_malt banana", "khichdi lauki buttermilk"), m("idli papaya", "soft_rice thick_dal pumpkin curd"),
        m("daliya pear turmeric_milk", "khichdi paneer_mash ridge"), m("upma papaya", "mashed_rice thick_dal lauki"),
    ])],
    avoid=[SALTY, HOT, FRIED], forbid=frozenset({"raw", "gas"}),
    notes=("Ask about chewing and swallowing before the first box.",),
    danger=["Sudden confusion or a fall", "Coughing or choking while eating", "Not eating or drinking for a day"],
))

# ------------------------------------------------------------------ never automatic
PERSONAL: dict[str, tuple[str, str]] = {
    "kidney_disease": ("Kidney disease and dialysis", "Protein, potassium and fluid limits differ for every patient."),
    "liver_cirrhosis": ("Liver cirrhosis", "Protein and salt must be set with blood reports."),
    "pancreatitis": ("Pancreatitis", "Food can only restart on the doctor's word."),
    "cancer": ("Cancer and chemotherapy", "Low immunity and taste changes need a plan that changes each cycle."),
    "heart_failure": ("Heart failure and recent heart attack", "Fluid and salt are limited to exact amounts."),
    "pregnancy": ("Pregnancy and gestational diabetes", "Two people are being fed, so sugar targets are strict."),
    "stroke": ("Stroke and difficulty swallowing", "The wrong thickness can enter the lungs."),
    "child": ("Children under 12", "Portions and nutrients depend on age and weight."),
    "kidney_stone": ("Kidney stones and gout", "It depends on the type of stone and uric acid."),
    "ibd": ("Crohn's, colitis and coeliac disease", "Triggers differ for each person."),
}

PACKAGES: dict[str, tuple[str, int | None]] = {
    "typhoid": ("Fever & Typhoid Care", 1500),
    "post_surgery": ("Post-Surgery Soft Diet", 1800),
    "maternity": ("Maternity & Post-Partum", 2200),
    "digestive": ("Stomach & Liver Care", None),
    "long_term": ("Long-Term Care", None),
    "personal": ("Personal Plan", None),
}
