"""
Doctor's words -> condition codes, in plain code. The AI copies the words; this decides what they mean.

English, common Indian shorthand, Hindi and Kannada. Order matters: each match is cut out before the next pattern runs,
so "gestational diabetes" is never also read as diabetes.
"""
from __future__ import annotations

import re

# code "ignore" swallows phrases that would otherwise match something wrong.
_PATTERNS: list[tuple[str, str]] = [
    ("ignore", r"pre.?diabet\w*|blood group|no known (?:case|comorbidit)\w*"),
    ("other", r"diabetes insipidus|keto.?acidosis|\bdka\b|\bhhs\b|pulmonary (?:artery )?hypertension|\bpah\b|hyper.?thyroid\w*|thyrotoxicosis|"
              r"graves|obstructive jaundice|neonatal jaundice|\bnnj\b|scrub typhus|rickettsi\w*|leptospirosis|meningitis|encephalitis|seps[ie]s|septic\w*"),
    ("pregnancy", r"gestational (?:diabetes|hypertension)(?: mellitus)?|\bgdm\b|\bpih\b|pre.?eclampsia|eclampsia|hyperemesis|"
                  r"\d{1,2}\s*(?:\+\s*\d\s*)?(?:wks?|weeks?)(?: of)? (?:gestation|pregnan\w*|poa|\bga\b)|\bpregnan(?:t|cy)\b|"
                  r"\bprimi(?:gravida)?\b|\bg\s?\d\s?p\s?\d\w*|\banc\b|गर्भ(?:वती|ावस्था)|ಗರ್ಭಿಣಿ"),
    ("maternity", r"post.?(?:partum|natal)|puerper\w*|\bpnc\b|\bftnd\b|\bfnd\b|normal (?:vaginal )?delivery|(?:vaginal|forceps|vacuum) delivery|post.?delivery|"
                  r"(?:post|s/?p|status post|emergency|elective|em\.?|el\.?)?\s*\blscs\b|c(?:a)?esar(?:e|i)an(?: section)?|c.?section|प्रसव|ಹೆರಿಗೆ"),
    ("liver_cirrhosis", r"cirrhosis|\bcld\b|\bdcld\b|chronic liver disease|portal hypertension|ascites|hepatic encephalopathy|hepatocellular"),
    ("cancer", r"carcinoma|malignan\w*|metasta\w*|lymphoma|leuk(?:a)?emia|myeloma|sarcoma|\bchemo\w*|\bcancer\b|कैंसर|ಕ್ಯಾನ್ಸರ್|"
               r"\bca\.? (?:of )?(?:breast|lung|stomach|colon|rectum|cervix|ovary|prostate|o?esophagus|tongue|buccal|oral|thyroid|pancreas|liver|bladder|kidney|endometrium)"),
    ("kidney_disease", r"\bckd\b|\baki\b|\besrd\b|\barf\b|\bcrf\b|renal (?:failure|insufficiency)|kidney (?:disease|failure|injury)|nephropathy|nephrotic\w*|"
                       r"nephritic\w*|glomerulo\w*|dialysis|\bmhd\b|\bcapd\b|renal transplant|kidney transplant|azot(?:a)?emia|ur(?:a)?emia"),
    ("heart_failure", r"heart failure|\bccf\b|\bchf\b|\bhfref\b|\bhfpef\b|\bdcm\b|cardiomyopathy|\blvef?\b.{0,12}\b[1-3]\d\s*%|\bef\s*[:=-]?\s*[1-3]\d\s*%|"
                      r"lv dysfunction|myocardial infarction|\bstemi\b|\bnstemi\b|\bawmi\b|\biwmi\b|\bacs\b|\bptca\b|angioplasty|\bcabg\b"),
    ("heart_disease", r"\bihd\b|\bcad\b|coronary artery disease|angina|\bmi\b|\brhd\b|\bmvr\b|\bavr\b|\bdvr\b|valve replacement|atrial fibrillation|\baf\b|valvular heart"),
    ("stroke", r"\bcva\b|\bstroke\b|hemi(?:plegia|paresis)|cerebral infarct\w*|intracerebral|\btia\b|dysphagia|bulbar pals\w*"),
    ("pancreatitis", r"pancreatitis"),
    ("ibd", r"crohn'?s?|ulcerative colitis|\bibd\b|c(?:o)?eliac"),
    ("kidney_stone", r"(?:renal|ureteric|kidney|vesical|\bvuj\b|\bpuj\b)\s*(?:calcul\w*|stones?|colic)|nephrolithiasis|urolithiasis|ureterolithiasis|"
                     r"calcul(?:us|i) in (?:the )?(?:\w+ ){0,4}(?:kidney|calyx|pole|ureter)|\bgout\w*|hyperuric(?:a)?emia"),
    ("post_surgery", r"post.?op(?:erative)?\w*|\bpod\b|s/?p \w*ectomy|\w{3,}(?:ectomy|otomy|ostomy|plasty|orrhaphy)\b|hernia repair|laparoscop\w*|"
                     r"surgery done|operated (?:for|on|case)|ऑपरेशन|ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ"),
    ("fracture", r"fracture\w*|\borif\b|\bcrif\b|#\s*(?:of |the |left |right |\(?[lr]\)? )*[a-z]+|joint replacement|\btkr\b|\bthr\b|plaster of paris|"
                 r"(?:ankle|wrist|shaft).{0,12}#|हड्डी टूट\w*"),
    ("typhoid", r"(?:para)?typhoid|enteric fever|salmonella (?:para)?typhi\w*|टाइ?फ़?फॉ?ाइ?ड|टाइफाइड|टायफाइड|टायफॉइड|मियादी बुखार|ಟೈಫಾಯ್ಡ್|ಟೈಫಾಯಿಡ್"),
    ("dengue", r"dengue|\bdhf\b|\bdss\b|डेंगू|ಡೆಂಗ್ಯೂ|ಡೆಂಗಿ"),
    ("chikungunya", r"chikun?gun(?:y|i)a\w*|चिकनगुनिया|ಚಿಕುನ್‌?ಗುನ್ಯಾ"),
    ("malaria", r"malaria\w*|plasmodium|\bp\.? ?(?:vivax|falciparum)|मलेरिया|ಮಲೇರಿಯಾ"),
    ("tuberculosis", r"tubercul\w*|\bkoch'?s?\b|\bp?tb\b|\beptb\b|\bdots\b|टीबी|क्षय रोग|ಕ್ಷಯ"),
    ("respiratory_infection", r"pneumon(?:ia|itis)\w*|\blrti\b|\blrtl\b|bronch(?:itis|iolitis)|chest infection|covid\S*|sars.?cov\S*|consolidation|निमोनिया|ನ್ಯುಮೋನಿಯಾ"),
    ("urinary_infection", r"\buti\b|urinary (?:tract )?infection|cystitis|pyelonephritis|urosepsis|मूत्र संक्रमण"),
    ("gastroenteritis", r"gastro.?enteritis|(?-i:\bAGE\b)(?!\s*[:/]|\s*\d)|(?-i:\bA?GE\b)(?!\s*[:/]|\s*\d)|diarrh(?:o)?ea\w*|loose (?:motions?|stools?)|food poisoning|dysentery|\bcholera\b|दस्त|ಭೇದಿ"),
    ("jaundice", r"jaundice|(?:viral |acute )*hepatitis(?: [abce])?|\bhav\b|\bhev\b|पीलिया|ಕಾಮಾಲೆ"),
    ("gastritis", r"gastritis|\bapd\b|\bgerd\b|acid.?peptic\w*|peptic ulcer\w*|\bpud\b|(?:duodenal|gastric) ulcer|hyper.?acidity|\bacidity\b|reflux|dyspepsia|एसिडिटी"),
    ("piles_fissure", r"\bpiles\b|h(?:a)?emorrhoid\w*|fissure|constipation|बवासीर|कब्ज|ಮೂಲವ್ಯಾಧಿ"),
    ("thyroid", r"hypo.?thyroid\w*|hashimoto\w*|थायराइड|ಥೈರಾಯ್ಡ್"),
    ("anaemia", r"an(?:a)?emi[ac]\w*|\bida\b|एनीमिया|खून की कमी|ರಕ್ತಹೀನತೆ"),
    ("diabetes", r"diabet\w*|\bt[12i]{1,2}\s?dm\b|\bdm\b|\bniddm\b|\biddm\b|hyperglyc(?:a)?emia|मधुमेह|शुगर|ಮಧುಮೇಹ|ಸಕ್ಕರೆ ಕಾಯಿಲೆ"),
    ("hypertension", r"hyper.?tens\w*|\bs?htn\b|high (?:bp|blood pressure)|उच्च रक्तचाप|बीपी|ರಕ್ತದೊತ್ತಡ"),
    ("viral_fever", r"viral (?:fever|pyrexia|illness|syndrome|infection)|\bvf\b|\bafi\b|acute febrile illness|influenza|\bflu\b|\bh[1-9]n[1-9]\b|"
                    r"वायरल(?: बुखार| फीवर)?|ವೈರಲ್ ಜ್ವರ"),
    ("senior_care", r"general(?:i[sz]ed)? (?:weakness|debility)|old age|frailty"),
]
PATTERNS = [(code, re.compile(p, re.IGNORECASE)) for code, p in _PATTERNS]

_SPLIT = re.compile(r"[;\n]|,(?!\d)|\.\s+(?=[A-Z])|\s/\s|\s\+\s|\bwith\b|\band\b|\bc\b(?=\s[a-z])|(?:^|\s)\(?\d{1,2}[.)](?=\s)|(?=\?)", re.IGNORECASE)
_RULED_OUT = re.compile(
    r"\bno\b|\bnot\b|\bnil\b|\bwithout\b|\bnegative\b|\bneg\b|-ve\b|\bruled out\b|\babsent\b|\bdenies\b|\bnon.?reactive\b|\bexcluded\b|नहीं|ಇಲ್ಲ", re.IGNORECASE)
_SUSPECTED = re.compile(
    r"\?|\bsuspect\w*|\bprobable\b|\bpossibl[ey]\b|\blikely\b|\br/o\b|\brule out\b|\bto rule out\b|\bd/?d\b|\bdifferential\b|\bquery\b|\bsuggestive\b|\bclinically\b.{0,12}\bcorrelat",
    re.IGNORECASE)
_FAMILY = re.compile(r"\bf/?h\b|family h(?:istory|/o)|\b(?:father|mother|brother|sister|sibling|parents?)\b", re.IGNORECASE)
_PAST = re.compile(r"\bh/o\b|\bhistory of\b|\bpast\b|\bold\b(?! age)|\btreated\b|\bprevious\w*|\bin (?:19|20)\d\d\b|\b(?:19|20)\d\d\b|\bchildhood\b", re.IGNORECASE)
_NO_LIST = re.compile(r"\s*(?:no\b|denies\b|not a k/?c/?o)", re.IGNORECASE)
_KNOWN = re.compile(r"k/?c/?o|known case|\bon (?:treatment|rx|medication)", re.IGNORECASE)

# Illnesses that stay with a person: "history of diabetes" still means diabetes.
LIFELONG = frozenset(
    "diabetes hypertension kidney_disease liver_cirrhosis heart_failure heart_disease cancer thyroid stroke ibd pregnancy".split())
# Never the reason for the plan when a short-term illness is also written; they still change the food.
BACKGROUND = ("diabetes", "hypertension", "thyroid", "anaemia", "senior_care")
MINOR = ("gastritis", "piles_fissure")

Certainty = str  # confirmed | suspected | ruled_out | past | family_history


def find(text: str) -> list[str]:
    """Every condition named in the text, ignoring negation."""
    found: list[str] = []
    for code, pattern in PATTERNS:
        text, n = pattern.subn(" ~ ", text)
        if n and code != "ignore" and code not in found:
            found.append(code)
    return found


def certainty(text: str, stated: Certainty = "confirmed") -> Certainty:
    """The more cautious of the reader's view and the words themselves."""
    if _FAMILY.search(text) or stated == "family_history":
        return "family_history"
    if _RULED_OUT.search(text) or stated == "ruled_out":
        return "ruled_out"
    if _SUSPECTED.search(text) or stated == "suspected":
        return "suspected"
    undated = re.sub(r"\d{1,2}\s*[/.\-]\s*(?:\d{1,2}|[a-z]{3,9})\s*[/.\-]\s*\d{2,4}", " ", text, flags=re.IGNORECASE)
    if (_PAST.search(undated) and not _KNOWN.search(text)) or stated == "past":
        return "past"
    return "confirmed"


def parse(text: str, stated: Certainty = "confirmed") -> list[tuple[str, Certainty]]:
    """'Enteric fever, K/C/O DM, ?malaria' -> typhoid confirmed, diabetes confirmed, malaria suspected."""
    whole_family = bool(_FAMILY.match(text.strip()))
    out: list[tuple[str, Certainty]] = []
    negated_list = False
    for part in _SPLIT.split(text):
        if not part or not part.strip():
            continue
        # "No h/o DM, HTN" denies both; "No fever, K/C/O DM" does not.
        starts_negative = bool(_NO_LIST.match(part))
        negated_list = starts_negative or (negated_list and len(part.split()) <= 3 and not _KNOWN.search(part))
        for code in find(part):
            if code in [c for c, _ in out]:
                continue
            how = "family_history" if whole_family else "ruled_out" if negated_list else certainty(part, stated)
            out.append((code, how))
    if not out:  # a phrase broken by the split, such as "dengue fever with warning signs" variants
        out = [(code, certainty(text, stated)) for code in find(text)]
    return out
