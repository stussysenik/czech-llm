"""Model paradigm tables from RECIPE.md section 2.2-2.4.

Small and hand-auditable on purpose. Every list is indexed by the order in
CASES or PERSONS below; the generator turns each cell into a training item.
"""

CASES = ["nom", "gen", "dat", "acc", "voc", "loc", "ins"]
PERSONS = ["1sg", "2sg", "3sg", "1pl", "2pl", "3pl"]

NOUNS = {
    "dům": {
        "features": "m inanimate hard",
        "sg": ["dům", "domu", "domu", "dům", "dome", "domě", "domem"],
        "pl": ["domy", "domů", "domům", "domy", "domy", "domech", "domy"],
    },
    "pes": {
        "features": "m animate hard",
        "sg": ["pes", "psa", "psovi", "psa", "pse", "psovi", "psem"],
        "pl": ["psi", "psů", "psům", "psy", "psi", "psech", "psy"],
    },
    "kůň": {
        "features": "m animate soft",
        "sg": ["kůň", "koně", "koni", "koně", "kůň", "koni", "koněm"],
        "pl": ["koně", "koní", "koním", "koně", "koně", "koních", "koni"],
    },
    "žena": {
        "features": "f hard",
        "sg": ["žena", "ženy", "ženě", "ženu", "ženo", "ženě", "ženou"],
        "pl": ["ženy", "žen", "ženám", "ženy", "ženy", "ženách", "ženami"],
    },
    "město": {
        "features": "n hard",
        "sg": ["město", "města", "městu", "město", "město", "městě", "městem"],
        "pl": ["města", "měst", "městům", "města", "města", "městech", "městy"],
    },
}

VERBS = {
    "být":    {"aspect": "imperf", "present": ["jsem", "jsi", "je", "jsme", "jste", "jsou"]},
    "dělat":  {"aspect": "imperf", "present": ["dělám", "děláš", "dělá", "děláme", "děláte", "dělají"]},
    "udělat": {"aspect": "perf",   "present": ["udělám", "uděláš", "udělá", "uděláme", "uděláte", "udělají"]},
    "číst":   {"aspect": "imperf", "present": ["čtu", "čteš", "čte", "čteme", "čtete", "čtou"]},
    "pít":    {"aspect": "imperf", "present": ["piji", "piješ", "pije", "pijeme", "pijete", "pijí"]},
    "psát":   {"aspect": "imperf", "present": ["píšu", "píšeš", "píše", "píšeme", "píšete", "píšou"]},
    "napsat": {"aspect": "perf",   "present": ["napíšu", "napíšeš", "napíše", "napíšeme", "napíšete", "napíšou"]},
}

ASPECT_PAIRS = [
    ("dělat", "udělat"),
    ("psát", "napsat"),
    ("číst", "přečíst"),
    ("brát", "vzít"),
    ("jít", "dojít"),
]

# Past tense agrees with the subject in gender and number.
PAST = {
    "dělat": {
        "m": "dělal", "f": "dělala", "n": "dělalo",
        "pl_m_anim": "dělali", "pl_other": "dělaly",
    }
}

ADJECTIVE_NOM = {
    "dobrý": {
        "m_anim": "dobrý", "m_inanim": "dobrý", "f": "dobrá", "n": "dobré",
        "pl_m_anim": "dobří", "pl_m_inanim": "dobré", "pl_f": "dobré", "pl_n": "dobrá",
    }
}

# (verb, government, correct Czech example)
VALENCY = [
    ("pomáhat", "dat", "Pomáhám kamarádovi."),
    ("dát", "acc+dat", "Dávám knihu kamarádovi."),
    ("číst", "acc", "Čtu knihu."),
    ("zajímat se", "o+acc", "Zajímám se o historii."),
    ("spoléhat se", "na+acc", "Spoléhám se na tebe."),
    ("děkovat", "dat", "Děkuji učiteli."),
]

CASE_NAMES = {
    "nom": "nominativ", "gen": "genitiv", "dat": "dativ", "acc": "akuzativ",
    "voc": "vokativ", "loc": "lokativ", "ins": "instrumentál",
}

PERSON_NAMES = dict(zip(PERSONS, [
    "1. osoba singuláru", "2. osoba singuláru", "3. osoba singuláru",
    "1. osoba plurálu", "2. osoba plurálu", "3. osoba plurálu",
]))
