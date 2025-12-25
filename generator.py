"""Name generator based on prompts."""

import random
import state

ARABIC_PREFIXES = ["Al", "El"]
ARABIC_CONNECTORS = ["ibn", "bin", "bint"]
ARABIC_NAMES = [
    "Hassan", "Hussein", "Omar", "Ali", "Ahmed", "Mohammed", "Yusuf", 
    "Khalid", "Rashid", "Saleh", "Fayed", "Karim", "Nasser", "Malik",
    "Fatima", "Aisha", "Zahra", "Maryam", "Layla", "Noor",
    "Hilal", "Saud", "Qasim", "Rahman", "Khattab"
]

WESTERN_FIRST = [
    "Tyler", "John", "Michael", "Sarah", "Elizabeth", "William", "James",
    "Robert", "Katherine", "Jonathan", "Steven", "Christopher", "Alexander",
    "David", "Matthew", "Daniel", "Andrew", "Joseph", "Thomas", "Charles",
    "Emma", "Olivia", "Sophia", "Isabella", "Charlotte", "Victoria"
]

WESTERN_LAST = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis",
    "Wilson", "Anderson", "Taylor", "Thomas", "Jackson", "White", "Harris",
    "Bliha", "Ellensworth", "O'Connor", "McDonald", "Turner", "Petrov",
    "Thompson", "Carter", "Nolan", "Lee"
]

SLAVIC_FIRST = [
    "Mikhail", "Ivan", "Dmitri", "Nikolai", "Sergei", "Vladimir", "Yuri",
    "Alexander", "Aleksandr", "Boris", "Andrei", "Pavel"
]

SLAVIC_LAST = [
    "Petrov", "Ivanov", "Smirnov", "Kuznetsov", "Popov", "Sokolov",
    "Lebedev", "Kozlov", "Novikov", "Morozov", "Volkov", "Dargulov",
    "Gorbachev", "Gorbachov"
]

FRENCH_FIRST = [
    "Jean", "Pierre", "Jacques", "Louis", "François", "Michel", "Philippe",
    "Marie", "Sophie", "Claire", "Isabelle", "Luc"
]

FRENCH_LAST = [
    "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Petit", "Durand",
    "Leroy", "Moreau", "Laurent", "Picard"
]


def _parse_hints(prompt: str) -> dict:
    p = prompt.lower()
    hints = {"style": "western", "max_words": 5, "include_prefix": False, "include_connector": False}
    
    if any(w in p for w in ["arabic", "arab", "al-", "al ", "ibn", "bin"]):
        hints["style"] = "arabic"
    elif any(w in p for w in ["russian", "slavic", "-ov", "-ev"]):
        hints["style"] = "slavic"
    elif any(w in p for w in ["french", "jean", "pierre"]):
        hints["style"] = "french"
    
    if "al" in p:
        hints["include_prefix"] = True
    if "ibn" in p or "bin" in p:
        hints["include_connector"] = True
    
    for i in range(1, 10):
        if f"{i} word" in p:
            hints["max_words"] = i
            break
    
    if "short" in p:
        hints["max_words"] = min(hints["max_words"], 3)
    elif "long" in p:
        hints["max_words"] = max(hints["max_words"], 5)
    
    return hints


def _arabic_name(hints: dict) -> str:
    parts = []
    max_w = hints.get("max_words", 5)
    
    if hints.get("include_prefix") and len(parts) < max_w:
        prefix = random.choice(ARABIC_PREFIXES)
        name = random.choice(ARABIC_NAMES)
        if random.random() > 0.5:
            parts.append(f"{prefix}-{name}")
        else:
            parts.append(prefix)
            if len(parts) < max_w:
                parts.append(name)
    else:
        parts.append(random.choice(ARABIC_NAMES))
    
    if hints.get("include_connector") and len(parts) < max_w - 1:
        parts.append(random.choice(ARABIC_CONNECTORS[:2]))
        if len(parts) < max_w:
            if random.random() > 0.5 and hints.get("include_prefix"):
                parts.append(f"Al {random.choice(ARABIC_NAMES)}")
            else:
                parts.append(random.choice(ARABIC_NAMES))
    
    if len(parts) < max_w and random.random() > 0.3:
        if hints.get("include_prefix") and random.random() > 0.5:
            parts.append(f"Al {random.choice(ARABIC_NAMES)}")
        else:
            parts.append(random.choice(ARABIC_NAMES))
    
    return " ".join(parts[:max_w])


def _western_name(hints: dict) -> str:
    first, last = random.choice(WESTERN_FIRST), random.choice(WESTERN_LAST)
    if hints.get("max_words", 2) >= 3 and random.random() > 0.7:
        return f"{first} {random.choice(WESTERN_FIRST)} {last}"
    return f"{first} {last}"


def _slavic_name(hints: dict) -> str:
    return f"{random.choice(SLAVIC_FIRST)} {random.choice(SLAVIC_LAST)}"


def _french_name(hints: dict) -> str:
    first, last = random.choice(FRENCH_FIRST), random.choice(FRENCH_LAST)
    if random.random() > 0.7:
        second = random.choice(FRENCH_FIRST)
        if second != first:
            first = f"{first}-{second}"
    return f"{first} {last}"


def generate_name(prompt: str) -> str:
    hints = _parse_hints(prompt)
    style = hints["style"]
    
    if style == "arabic":
        name = _arabic_name(hints)
    elif style == "slavic":
        name = _slavic_name(hints)
    elif style == "french":
        name = _french_name(hints)
    else:
        name = _western_name(hints)
    
    state.set_target_name(name)
    return name


def generate_and_get_name(prompt: str) -> str:
    return generate_name(prompt)
