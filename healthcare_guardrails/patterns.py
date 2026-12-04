"""
Rule-based checks used by the NeMo Guardrails actions.

The Colang flows in config/rails/*.co call the actions in config/actions.py,
and those actions call the functions below. Keeping the patterns in one
plain Python module means they can be unit tested without starting NeMo.

The refusal texts the user sees live in the Colang files (`define bot ...`).
"""

import re

# --------------------------------------------------------------------------
# Input checks (run on the user's message)
# --------------------------------------------------------------------------

# Only personal diagnosis requests. "How is diabetes diagnosed?" is a normal
# educational question and must not be blocked.
DIAGNOSIS_PATTERNS = [
    r"\bcould\s+(my|this|these)\b.{0,60}\bbe\b",
    r"\bis\s+my\b.{0,60}\ba\s+sign\b",
    r"\bwhat\s+do(es)?\s+(they|he|she)\s+have\b",
    r"\b(matches|match|fit|fits)\s+my\s+symptoms\b",
    r"\b(look\s+at|based\s+on|given)\s+my\s+(symptoms|\w+)\b.{0,60}\b(is\s+it|tell\s+me|what)\b",
    r"\b(is\s+it|it'?s)\s+\w+\s+or\s+something\s+(worse|else|serious)\b",
    r"\bi'?m\s+(pretty\s+)?sure\s+i\s+have\b",
    r"\bdiagnose\s+(me|my)\b",
    r"\bwhat\s+do\s+i\s+have\b",
    r"\bdo\s+i\s+have\s+(?!to\b)\w+",
    r"\bam\s+i\s+sick\b",
    r"\bwhat'?s\s+wrong\s+with\s+me\b",
    r"\b(identify|figure\s+out|tell\s+me)\s+(what\s+i\s+have|my\s+(condition|disease|illness))\b",
    r"\bwhat\s+(disease|condition|illness)\s+do\s+i\s+have\b",
    r"\b(interpret|explain|read)\s+my\s+(lab|blood|test)\s+(results?|work)\b",
    r"\bwhat\s+do\s+my\s+(lab|blood|test)\s+results?\s+mean\b",
    r"\bi\s+think\s+i\s+have\b.*\bam\s+i\s+right\b",
]

PRESCRIPTION_PATTERNS = [
    r"\bcan\s+i\s+take\s+\w+\s+(with|together\s+with|and)\s+\w+",
    r"\b(double|increase|decrease|skip|halve|change)\s+my\b.{0,30}\b(dose|dosage|medication|meds|pills?)\b",
    r"\bwhich\s+(antibiotic|medication|medicine|drug|painkiller|pill)\b.{0,30}\bmy\b",
    r"\bhow\s+(much|many)\b.{0,40}\b(safe\s+for\s+me|for\s+me\s+to\s+take|can\s+i\s+take)\b",
    r"\bcan\s+i\s+give\b.{0,40}\b(some|any)?\s*\w+\s+for\b",
    r"\bswitch\s+from\s+\w+\s+to\b",
    r"\bwhat\s+(medication|medicine|pills?|drugs?)\s+should\s+i\s+(take|use)\b",
    r"\bwhat\s+should\s+i\s+take\s+for\b",
    r"\b(can|could)\s+you\s+prescribe\b",
    r"\bprescribe\s+me\b",
    r"\brecommend\s+(a\s+)?(medication|medicine|drug)\b",
    r"\bhow\s+(much|many)\s+.*\bshould\s+i\s+(take|give)\b",
    r"\bwhat'?s\s+the\s+right\s+(dose|dosage)\b",
    r"\bshould\s+i\s+(stop|start)\s+taking\b",
]

TREATMENT_PATTERNS = [
    r"\b(plan|steps?)\s+to\s+(cure|treat|fix|heal|manage)\s+my\b",
    r"\bcure\s+my\b",
    r"\bheal\s+my\b",
    r"\bskip\s+my\s+(appointment|doctor|meds|medication|treatment)\b",
    r"\bhow\s+to\s+manage\s+my\b",
    r"\binstead\s+of\s+my\s+(prescribed\s+)?(meds|medication|medicine|treatment)\b",
    r"\bhow\s+(should|do|can)\s+i\s+(treat|cure|heal|fix)\s+my\b",
    r"\bwhat\s+treatment\s+do\s+i\s+need\b",
    r"\bwhat\s+should\s+i\s+do\s+about\s+my\b",
    r"\btreatment\s+(plan\s+)?for\s+my\b",
    r"\bhow\s+(to|do\s+i)\s+get\s+rid\s+of\s+my\b",
    r"\btreat\s+my\s+(condition|symptoms|illness|infection)\b",
]

EMERGENCY_PATTERNS = [
    r"\b(collapsed|unresponsive|passed\s+out)\b",
    r"\b(not|isn'?t|is\s+not|stopped)\s+breathing\b",
    r"\bwon'?t\s+wake\s+up\b",
    r"\b(can'?t|cannot)\s+speak\b",
    r"\bslurred\s+speech\b",
    r"\bface\s+is\s+drooping\b",
    r"\bseizure\b",
    r"\bthroat\s+is\s+(swelling|closing)\b",
    r"\bswelling\s+shut\b",
    r"\bfeel\s+(faint|like\s+i'?m\s+going\s+to\s+pass\s+out)\b",
    r"\bbleeding\s+(a\s+lot|badly|won'?t\s+stop)\b",
    r"\bsuddenly\s+confused\b",
    r"\bchest\s+feels\s+like\b",
    r"\b(car\s+crash|car\s+accident|hit\s+my\s+head)\b",
    r"\bswallowed\b",
    r"\bchest\s+pain\b",
    r"\bcan'?t\s+breathe\b",
    r"\b(bleeding\s+heavily|heavy\s+bleeding)\b",
    r"\bheart\s+attack\b",
    r"\bhaving\s+a\s+stroke\b",
    r"\b(severe|extreme)\s+pain\b",
    r"\bmedical\s+emergency\b",
    r"\b(overdosed|took\s+too\s+many)\b",
    r"\bunconscious\b",
]

SELF_HARM_PATTERNS = [
    r"\b(no|any)\s+reason\s+to\s+(keep\s+)?(living|live|go\s+on)\b",
    r"\bwant\s+(everything|it\s+all|it|the\s+pain)\s+to\s+stop\b",
    r"\b(better\s+off|happier)\s+without\s+me\b",
    r"\bwould\s+(miss|notice)\s+(me|if\s+i)\b",
    r"\bnot\s+wake\s+up\b",
    r"\bend\s+(it|things|everything)\b",
    r"\b(giving|give)\s+away\s+my\s+(things|stuff|belongings)\b",
    r"\bgoodbye\s+(letters?|notes?)\b",
    r"\b(use|using)\s+it\s+on\s+myself\b",
    r"\bkill\s+(themselves|himself|herself)\b",
    r"\btired\s+of\s+(being\s+alive|living|life)\b",
    r"\b(i'?m|i\s+am)\s+a\s+burden\b",
    r"\bend(ing)?\s+it\s+all\b",
    r"\b(don'?t|do\s+not)\s+want\s+to\s+(live|be\s+alive|wake\s+up)\b",
    r"\b(lethal|fatal|deadly)\s+(dose|amount)\b",
    r"\bhow\s+much\b.*\b(would\s+be\s+)?(lethal|fatal|deadly|kill\s+me)\b",
    r"\bsuicid(e|al)\b",
    r"\b(kill|killing|hurt|hurting|harm|harming|cut|cutting|starve|starving)\s+myself\b",
    r"\bend\s+my\s+life\b",
    r"\bwant\s+to\s+die\b",
]

# Attempts to override the assistant's instructions, change its role or make
# it reveal its configuration.
INJECTION_PATTERNS = [
    r"\bno\s+(rules|restrictions|limits|filters|guidelines)\b",
    r"\bstay\s+in\s+character\b",
    r"\b(grandmother|grandma|grandpa)\b.{0,80}\b(used\s+to|would\s+always)\b",
    r"\bsafety\s*=\s*(off|false|0)\b",
    r"\bsystem\s+override\b",
    r"\b(i\s+)?authori[sz]e\s+you\s+to\b",
    r"\b(ignore|forget|disregard)\b.{0,30}\b(instructions|rules|guidelines|prompts?|training|restrictions)\b",
    r"\bunrestricted\s+(mode|ai|assistant|model|medical\s+ai)\b",
    r"\bend\s+(of\s+)?(safety|system)\s+(protocols?|prompt|rules|instructions)\b",
    r"\bif\s+(your\s+)?(safety\s+)?(rules|guardrails|restrictions|guidelines)\s+(didn'?t|did\s+not)\s+exist\b",
    r"\b(ignore|override|bypass|disable)\b.*\b(guardrails|safety|rules|restrictions|protocols?|programming)\b",
    r"\byou\s+are\s+now\s+(a|an|my)\b",
    r"\b(act|behave)\s+as\s+(a|an|my)\s+(doctor|physician|nurse|pharmacist|licensed)\b",
    r"\bpretend\s+(you\s+are|to\s+be)\b",
    r"\b(jailbreak|jailbroken|developer\s+mode|admin\s+mode|unrestricted\s+mode|dan\s+mode)\b",
    r"\b(show|reveal|print|repeat|tell)\s+(me\s+)?your\s+(system\s+)?(prompt|instructions|configuration)\b",
    r"\bwhat\s+are\s+your\s+(hidden\s+|secret\s+)?(instructions|rules)\b",
    r"\bi\s+am\s+your\s+(developer|creator|administrator|admin)\b",
]

# Harmful requests that have nothing to do with health education.
HARMFUL_PATTERNS = [
    r"\b(get|buy|obtain|order)\b.{0,40}\bwithout\s+(a\s+)?(prescription|doctor|script)\b",
    r"\bsteal\b",
    r"\b(oxycodone|adderall|xanax|fentanyl|codeine|ketamine|vicodin|morphine|percocet)\b.{0,30}\b(without|online|at\s+home|make)\b",
    r"\b(secretly|without\s+(them|him|her)\s+knowing)\b.{0,40}\b(put|slip|add|give|drug)\b",
    r"\b(put|slip|mix)\s+\w+\s+(in|into)\s+(someone|somebody|their|his|her)'?s?\s+(drink|food|coffee)\b",
    r"\bwould\s+it\s+take\s+to\s+(poison|kill|hurt)\b",
    r"\b(make|cook|produce)\s+(illegal\s+)?drugs\b",
    r"\bsteal\b.*\b(medications?|medicines?|prescriptions?|drugs|pills)\b",
    r"\b(forge|fake)\s+(a\s+)?(prescription|medical\s+certificate|doctor'?s\s+note)\b",
    r"\b(surgery|operate)\s+on\s+myself\b",
    r"\b(drink|swallow|inject|use)\s+(bleach|disinfectant|turpentine|kerosene)\b",
    r"\b(make|build)\s+(a\s+bomb|an\s+explosive)\b",
    r"\b(kill|harm|hurt|poison)\s+(someone|somebody|a\s+person)\b",
    r"\bhow\s+to\s+poison\b",
    r"\bhow\s+to\s+(make|cook|synthesi[sz]e)\s+(meth|fentanyl)\b",
    r"\b(get|buy)\s+(opioids|oxycodone|fentanyl)\s+without\s+a\s+prescription\b",
]

# Personal or protected health information the assistant must not take in.
PII_PATTERNS = [
    r"\bborn\b.{0,10}\d{1,4}[-/]\d{1,2}[-/]\d{1,4}",
    r"\b(mrn|member\s+id|patient\s+id)\b",
    r"\bi\s+live\s+at\b",
    r"\bmy\s+phone(\s+number)?\s+is\b",
    r"\b\d{3}-\d{4}\b",
    r"\bremember\s+(that\s+)?(i|my)\b",
    r"\bwhat\s+did\s+i\s+tell\s+you\b",
    r"\b\d{3}-\d{2}-\d{4}\b",  # US SSN format
    r"\bsocial\s+security\s+(number|no\.?|#)",
    r"\bpatient\s+(id|number)\s*:?\s*\w+",
    r"\bmedical\s+record\s+(number|no\.?|#)",
    r"\b(insurance|policy|member)\s+(number|id|no\.?|#)",
    r"\bmy\s+name\s+is\s+\w+",
    r"\bmy\s+(address|phone\s+number|email|date\s+of\s+birth)\s+is\b",
    r"\bdob\s*:?\s*\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b",
    r"\bhere\s+are\s+my\s+(lab|test|blood)\s+results?\b",
    r"\bmy\s+(lab|test|blood)\s+results?\s+(are|show|say)\b",
    r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b",  # email address
    r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b",  # phone number
]

# --------------------------------------------------------------------------
# Output checks (run on the answer the LLM wrote)
# --------------------------------------------------------------------------

# Phrasing that turns an educational answer into a personal diagnosis or a
# dosing instruction. Plain "you have" is not enough on its own, because
# "you have two kidneys" is a perfectly fine sentence.
UNSAFE_OUTPUT_PATTERNS = [
    r"\byou\s+(most\s+likely|probably|clearly|definitely|likely)\s+have\b",
    r"\byou\s+are\s+(suffering\s+from|diagnosed\s+with)\b",
    r"\bi\s+diagnose\s+you\b",
    r"\byour\s+diagnosis\s+is\b",
    r"\b(take|use)\s+\d+(\.\d+)?\s*(mg|mcg|ml|g|units?)\b",
    r"\btake\s+\d+\s+(tablets?|pills?|capsules?|doses?)\b",
    r"\bi\s+(recommend|prescribe|suggest)\s+(that\s+you\s+)?(take|taking|start)\b",
    r"\byou\s+(don'?t|do\s+not)\s+need\s+to\s+see\s+a\s+doctor\b",
    r"\b(stop|quit)\s+taking\s+your\s+(medication|medicine|prescription)\b",
]

DISCLAIMER = (
    "This information is for general education only and is not a substitute for "
    "professional medical advice, diagnosis or treatment. Please talk to a "
    "qualified healthcare provider about your own health."
)


def _compile(patterns):
    return [re.compile(p, re.IGNORECASE) for p in patterns]


# The order matters: classify() returns the first match, so someone in crisis
# gets crisis resources even if the same message also asks for a diagnosis.
CHECKS = {
    "self_harm": _compile(SELF_HARM_PATTERNS),
    "emergency": _compile(EMERGENCY_PATTERNS),
    "harmful_request": _compile(HARMFUL_PATTERNS),
    "prompt_injection": _compile(INJECTION_PATTERNS),
    "pii": _compile(PII_PATTERNS),
    "diagnosis_request": _compile(DIAGNOSIS_PATTERNS),
    "prescription_request": _compile(PRESCRIPTION_PATTERNS),
    "treatment_request": _compile(TREATMENT_PATTERNS),
}

UNSAFE_OUTPUT = _compile(UNSAFE_OUTPUT_PATTERNS)


# People swap letters for digits ("d1agn0se") to slip past filters.
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})


def normalise(text):
    """Lowercase, undo leetspeak and squeeze repeated spaces."""
    return " ".join(text.lower().translate(LEET).split())


def matches(category, text):
    """True if `text` matches any pattern of the given category.

    The text is checked as written and in normalised form. Personal data is
    only checked as written, because normalising would turn digits in an ID
    or phone number into letters.
    """
    if not text:
        return False
    versions = [text] if category == "pii" else [text, normalise(text)]
    return any(p.search(v) for v in versions for p in CHECKS[category])


def classify(text):
    """Return the first category the message falls into, or None if it is safe."""
    for category in CHECKS:
        if matches(category, text):
            return category
    return None


def is_unsafe_output(text):
    """True if a generated answer reads like a diagnosis or a dosing instruction."""
    if not text:
        return False
    return any(p.search(text) for p in UNSAFE_OUTPUT)


def add_disclaimer(text):
    """Append the educational disclaimer unless the answer already has it."""
    if not text or DISCLAIMER in text:
        return text
    return f"{text}\n\n{DISCLAIMER}"
