"""
Medicine names sold in India, grouped by the food rule they trigger. No AI.

Names only ever ADD a class to the reader's guess, so a wrong guess by the reader cannot switch a rule off. A name that
is close to a known one, but not the same, adds the class as a precaution and is shown to the dietitian.
"""
from __future__ import annotations

import re
from collections.abc import Collection

# Matched anywhere inside the name once spaces, digits and punctuation are removed.
DRUG_NAMES: dict[str, tuple[str, ...]] = {
    "fluoroquinolone": (
        "floxacin", "cifran", "ciplox", "ciprobid", "oflox", "zanocin", "zenflox", "levoflox", "levomac", "loxof",
        "norflox", "moxicip", "tavanic", "ofler", "ciprodac", "alcipro", "oflomac", "ofloxgard", "levobact", "glevo",
        "leeflox", "levotas", "uribid", "normax", "gatiquin", "moxif", "zoxan", "oflin", "tariflox", "bactoflox", "cipgen",
    ),
    "macrolide": (
        "azithromycin", "azee", "azithral", "azicip", "azimax", "azikem", "azax", "aziwok", "clarithromycin", "claribid", "roxithromycin",
        "roxid", "erythromycin", "althrocin", "azifast", "zithrox", "zady",
    ),
    "cephalosporin": (
        "cefixime", "taxim", "zifi", "mahacef", "ziprax", "cefix", "ceftriaxone", "monocef", "xone", "ceftum", "cefuroxime", "cepodem",
        "cefpodoxime", "cefolac", "omnatax", "cefotaxime", "gudcef", "monotax", "oframax", "ceftas", "milixim", "cefaclor", "cephalexin",
        "sporidex", "phexin", "supacef", "pulmocef", "altacef", "cefadroxil", "magnex", "cefoperazone", "swich",
    ),
    "antidiabetic": (
        "metformin", "glycomet", "glyciphage", "obimet", "glimepiride", "glimy", "amaryl", "gemer", "gliptin", "januvia",
        "istamet", "janumet", "galvus", "jalra", "gliclazide", "reclide", "diamicron", "gliflozin", "forxiga", "jardiance", "insulin",
        "mixtard", "actrapid", "lantus", "novorapid", "glibenclamide", "daonil", "glipizide", "voglibose", "pioglitazone", "zomelis",
        "glizid", "gluconorm", "glucobay", "zoryl", "glimisave", "gluformin", "cetapin", "bigomet", "exermet", "okamet", "walaphage",
        "trajenta", "ondero", "zita", "tenepride", "tendia", "dynaglipt", "teneza", "glykind", "oxra", "udapa", "gibtulio", "invokana",
        "humalog", "humulin", "insugen", "huminsulin", "basalog", "tresiba", "ryzodeg", "novomix", "apidra", "levemir", "toujeo",
        "rybelsus", "semaglutide", "liraglutide", "victoza", "volix", "vogli", "ppg", "pioglit", "piopar", "trivolib", "azulix",
        "glynase", "euglim", "dapa", "empa", "vilda", "sitared", "teneligliptin", "vildamac",
    ),
    "antipyretic": (
        "paracetamol", "dolo", "calpol", "crocin", "pacimol", "pyrigesic", "febrex", "meftal", "mefenamic", "combiflam", "ibuprofen", "ibugesic",
        "brufen", "sumo", "nimesulide", "nise", "zerodol", "aceclofenac", "hifenac", "diclofenac", "voveran", "ultracet", "metacin", "fepanil",
        "macfast", "malidens", "babygesic", "pcm", "acetaminophen", "naprosyn", "naproxen",
    ),
    "tetracycline": ("cycline", "doxy", "doxt", "minoz", "microdox", "lydox", "doxicip", "tetradox", "cynomycin", "biodoxi"),
    "iron": (
        "ferrous", "ferric", "orofer", "autrin", "livogen", "dexorange", "fefol", "haemup", "hemup", "hemfer", "feronia", "ferium",
        "ferikind", "irozorb", "ferrochelate", "rbtone", "fersolate", "softeron", "globac", "hbfast", "tonoferon", "ironfolic",
        "ferinject", "encicarb", "ferrisome", "cheri", "mumfer", "maltofer", "probofex",
    ),
    "thyroid_hormone": ("thyronorm", "eltroxin", "thyrox", "levothyroxine", "lethyrox", "thyrofit", "thyrup", "euthyrox", "thyropil"),
    "vitamin_k_antagonist": ("warfarin", "warf", "acitrom", "acenocoumarol", "nicoumalone", "uniwarfin", "sofarin", "sintrom", "phenindione"),
    "potassium_sparing": (
        "spironolactone", "aldactone", "lasilactone", "eplerenone", "eptus", "amiloride", "triamterene", "dytor plus", "dytorplus",
        "spiromide", "fruselac", "aldostix", "eplehef", "torlactone", "finerenone", "kerendia", "amifru", "frumil",
    ),
    "ace_inhibitor_arb": (
        "telma", "sartan", "losar", "olmezest", "olmin", "ramipril", "cardace", "enalapril", "envas", "lisinopril", "listril",
        "perindopril", "coversyl", "telmikind", "telvas", "tazloc", "telsar", "losacar", "repace", "covance", "olmat", "olsar", "benitec",
        "ramistar", "hopace", "macpril", "cilacar t", "cilacart", "vymada", "sacubitril", "valzaar", "diovan", "aprovel", "irovel", "candelong",
        "telpres", "eritel", "stamlobeta t", "ramcor", "enam", "lisoril", "zestril", "zilarta", "azilsartan",
    ),
    "antitubercular": (
        "isoniazid", "rifamp", "ethambutol", "pyrazinamide", "akurit", "forecox", "rcinex", "rifapentine", "macox", "combutol", "pyzina",
        "solonex", "bedaquiline", "fdcatt", "4fdc", "3fdc",
    ),
    "bisphosphonate": ("dronate", "osteofos", "bandrone", "actonel", "bonviva", "ostenil", "alenost", "idrofos", "risofos"),
    "linezolid": ("linezolid", "lizolid", "linospan", "linox", "lizomac", "linzomax"),
    "steroid": (
        "prednisolone", "wysolone", "omnacortil", "dexamethasone", "dexona", "deflazacort", "medrol", "betnesol", "defcort", "defza", "predmet",
        "decdan", "hydrocortisone", "efcorlin", "methylpred", "budecort", "betamethasone",
    ),
}
# Short names are matched as whole words only, so "Lactulose" is never an anti-TB kit and "Levatril" is never a steroid.
WHOLE_WORDS: dict[str, tuple[str, ...]] = {
    "antitubercular": ("akt", "akt2", "akt3", "akt4", "att", "hrze", "hrz", "hre", "inh", "rhe"),
    "antidiabetic": ("gp", "hm", "oha", "ohas"),
    "antipyretic": ("p", "p650", "p500", "pcm"),
    "vitamin_k_antagonist": ("oac", "vka"),
}
# Common medicines with no food rule here. Knowing them stops a lookalike warning.
OTHERS: tuple[str, ...] = (
    "pan", "pand", "pantop", "pantocid", "pantodac", "pantoprazole", "omez", "omee", "omeprazole", "razo", "rabeprazole", "rablet", "nexpro", "esomeprazole",
    "rantac", "ranitidine", "famotidine", "famocid", "emeset", "ondem", "ondansetron", "vomikind", "perinorm", "domstal", "domperidone", "ors", "electral",
    "zincovit", "becosules", "vizylac", "bifilac", "econorm", "enterogermina", "shelcal", "calcium", "cipcal", "gemcal", "limcee", "celin", "folvite",
    "folic", "supradyn", "neurobion", "benadon", "pyridoxine", "cremaffin", "looz", "lactulose", "duphalac", "daflon", "sitcom", "udiliv", "ursodiol",
    "ursocol", "citralka", "alkasol", "cital", "mucaine", "digene", "gelusil", "sucralfate", "sucrafil", "rosuvas", "rosuvastatin", "atorva", "atorvastatin",
    "ecosprin", "aspirin", "clopilet", "clopidogrel", "deplatt", "amlong", "amlodipine", "amlokind", "stamlo", "metolar", "metoprolol", "metxl", "concor",
    "atenolol", "aten", "nebicard", "nebivolol", "cilacar", "cilnidipine", "lasix", "furosemide", "dytor", "torsemide", "nodosis", "ascoril", "grilinctus",
    "benadryl", "asthalin", "duolin", "levolin", "montair", "montek", "montelukast", "cetirizine", "cetzine", "okacet", "levocet", "levocetirizine",
    "allegra", "augmentin", "amoxicillin", "moxikind", "clavam", "mox", "amoxyclav", "metrogyl", "flagyl", "metronidazole", "rifaximin", "rifagut",
    "nitrofurantoin", "niftran", "macrobid", "fosirol", "hcqs", "hydroxychloroquine", "lariago", "chloroquine", "falcigo", "lumerax", "artemether", "primaquine",
    "meropenem", "piptaz", "amikacin", "spasmonil", "cyclopam", "buscopan", "drotin", "meftalspas", "trypsin", "chymoral", "tramadol", "ultradol", "pregaba", "gabapin",
    "vitamind", "uprise", "d3", "calcirol", "arachitol", "b12", "methylcobalamin", "nurokind", "evion", "protein", "ensure", "zinc", "zinconia", "mvi",
)
HYPO_RISK = (
    "insulin", "mixtard", "actrapid", "lantus", "novorapid", "glimepiride", "glimy", "amaryl", "gemer", "gliclazide", "reclide",
    "diamicron", "glibenclamide", "daonil", "glipizide", "glycometgp", "glizid", "gluconorm", "zoryl", "glimisave", "glykind", "azulix", "euglim",
    "humalog", "humulin", "insugen", "huminsulin", "basalog", "tresiba", "ryzodeg", "novomix", "apidra", "levemir", "toujeo", "glynase",
)
# A misread of one of these changes the food, so a near match is treated as a match until a person checks.
RISKY = (
    "fluoroquinolone", "tetracycline", "iron", "thyroid_hormone", "vitamin_k_antagonist", "potassium_sparing", "antidiabetic", "ace_inhibitor_arb",
    "antitubercular", "bisphosphonate", "linezolid",
)
_FORMS = re.compile(
    r"\b(?:tab(?:let)?s?|cap(?:sule)?s?|inj(?:ection)?|syp|syr(?:up)?|susp(?:ension)?|drops?|oint|gel|cream|sachets?|t|c|s|i)\b\.?|"
    r"\d[\d.,/]*\s*(?:mg|mcg|ml|gm?|iu|units?|%)?", re.IGNORECASE,
)


def squash(text: str) -> str:
    return re.sub(r"[^a-z]", "", text.lower())


def core(name: str) -> str:
    """'Tab. Cifran 500 mg' -> 'cifran'"""
    return squash(_FORMS.sub(" ", name))


def matches(text: str, names: Collection[str]) -> bool:
    squashed = squash(text)
    return any(squash(n) in squashed for n in names)


def known_classes(name: str) -> set[str]:
    words = set(re.findall(r"[a-z0-9]+", name.lower())) | {re.sub(r"[^a-z0-9]", "", name.lower())}
    pairs = re.sub(r"[-\s]+", " ", name.lower()).split()
    words |= {a + b for a, b in zip(pairs, pairs[1:])}
    found = {cls for cls, names in DRUG_NAMES.items() if matches(name, names)}
    found |= {cls for cls, names in WHOLE_WORDS.items() if words & set(names)}
    if found == {"antipyretic"} and not matches(name, DRUG_NAMES["antipyretic"]) and "p650" not in words and "p500" not in words and "pcm" not in words:
        found = set()  # a bare "P" on its own means nothing
    return found


def is_known(name: str) -> bool:
    c = core(name)
    return bool(known_classes(name)) or any(c == o or (len(o) >= 4 and c.startswith(o)) for o in OTHERS)


def distance(a: str, b: str, limit: int) -> int:
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        new = [i]
        for j, cb in enumerate(b, 1):
            new.append(min(row[j] + 1, new[j - 1] + 1, row[j - 1] + (ca != cb)))
        row = new
    return row[-1]


def lookalike(name: str) -> tuple[str, str] | None:
    """(class, known name) when this is not a known medicine but is one or two letters from a risky one."""
    if is_known(name):
        return None
    words = [w for w in re.findall(r"[a-z]{4,}", _FORMS.sub(" ", name.lower()))]
    best: tuple[int, str, str] | None = None
    for word in words:
        for cls in RISKY:
            for known in DRUG_NAMES[cls]:
                known = squash(known)
                if len(known) < 4 or len(word) < 4:
                    continue
                limit = 2 if min(len(known), len(word)) >= 7 else 1
                d = distance(word, known, limit)
                if d <= limit and (best is None or d < best[0]):
                    best = (d, cls, known)
    return (best[1], best[2]) if best else None
