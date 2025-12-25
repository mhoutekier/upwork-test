"""Name verification module."""

import re
from dataclasses import dataclass
from typing import Optional, List, Tuple

import state
from nickname_map import are_names_equivalent
from string_utils import jaro_winkler_similarity, levenshtein_similarity, phonetic_similarity


@dataclass
class VerificationResult:
    match: bool
    confidence: float
    reason: str
    target_name: Optional[str] = None
    candidate_name: Optional[str] = None


DISTINCT_PAIRS = {
    frozenset({"michael", "michelle"}), frozenset({"maria", "mario"}),
    frozenset({"daniel", "danielle"}), frozenset({"paul", "paula"}),
    frozenset({"joseph", "josephine"}), frozenset({"samuel", "samantha"}),
    frozenset({"gabriel", "gabrielle"}), frozenset({"christian", "christina"}),
    frozenset({"julian", "juliana"}), frozenset({"adrian", "adriana"}),
    frozenset({"victor", "victoria"}), frozenset({"robert", "roberta"}),
    frozenset({"george", "georgia"}), frozenset({"nicholas", "nicola"}),
    frozenset({"alexander", "alexandra"}), frozenset({"andre", "andrea"}),
    frozenset({"emanuel", "belinda"}), frozenset({"christopher", "christian"}),
    frozenset({"john", "james"}), frozenset({"john", "joan"}),
    frozenset({"ivan", "ilya"}), frozenset({"william", "walter"}),
    frozenset({"william", "liam"}), frozenset({"edward", "edmund"}),
    frozenset({"phillip", "felix"}),
}

PARTICLES = {"al", "el", "ibn", "bin", "bint", "von", "van", "de", "la", "le", "du", "des"}

TRANSLITERATIONS = {
    "mohammed": ["muhammad", "mohamed", "mohammad", "muhammed"],
    "yusuf": ["youssef", "yousef", "yosef", "joseph"],
    "hassan": ["hasan", "hasen"],
    "hussein": ["husain", "hussain"],
    "omar": ["umar"],
    "qasim": ["kasim", "qassim", "kassim"],
    "katherine": ["catherine"],
    "steven": ["stephen"],
    "sean": ["shawn", "shaun"],
    "jonathon": ["jonathan"],
    "aleksandr": ["alexander"],
    "alhassan": ["alhasan", "al-hassan", "al-hasan"],
    "alsaud": ["al-saud"],
}


def normalize(name: str) -> str:
    name = name.lower()
    name = re.sub(r"['\-.,]", "", name)
    return re.sub(r"\s+", " ", name).strip()


def tokenize(name: str) -> List[str]:
    return [t for t in normalize(name).split() if t]


def normalize_al_prefix(tokens: List[str]) -> List[str]:
    if len(tokens) < 2:
        return tokens
    result = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.lower() in ('al', 'el') and i + 1 < len(tokens):
            nxt = tokens[i + 1]
            if nxt.lower() not in ('al', 'el', 'ibn', 'bin', 'bint'):
                result.append(tok + nxt)
                i += 2
                continue
        result.append(tok)
        i += 1
    return result


def is_particle(token: str) -> bool:
    return token.lower() in PARTICLES


def are_distinct(t1: str, t2: str) -> bool:
    return frozenset({t1.lower(), t2.lower()}) in DISTINCT_PAIRS


def is_transliteration(s1: str, s2: str) -> bool:
    suffix_pairs = [
        ("ov", "off"), ("ov", "of"), ("ev", "eff"), ("ev", "ef"),
        ("v", "ff"), ("v", "f"), ("ou", "u"), ("ee", "i"), ("oo", "u"),
        ("kh", "h"), ("gh", "g"), ("ph", "f"), ("th", "t"),
    ]
    for old, new in suffix_pairs:
        if s1.endswith(old) and s1[:-len(old)] + new == s2:
            return True
        if s2.endswith(old) and s2[:-len(old)] + new == s1:
            return True
    
    s1_dd = re.sub(r"(.)\1+", r"\1", s1)
    s2_dd = re.sub(r"(.)\1+", r"\1", s2)
    if s1_dd == s2_dd:
        return True
    
    for base, variants in TRANSLITERATIONS.items():
        all_v = [base] + variants
        if s1 in all_v and s2 in all_v:
            return True
    return False


def token_sim(t1: str, t2: str) -> Tuple[float, str]:
    t1, t2 = t1.lower(), t2.lower()
    
    if t1 == t2:
        return 1.0, "exact match"
    if are_distinct(t1, t2):
        return 0.0, "distinct names"
    if are_names_equivalent(t1, t2):
        return 0.95, "nickname/formal name equivalence"
    if is_particle(t1) and is_particle(t2):
        return 0.9, "common particle match"
    
    phonetic = phonetic_similarity(t1, t2)
    jw = jaro_winkler_similarity(t1, t2)
    lev = levenshtein_similarity(t1, t2)
    combined = (phonetic * 0.3) + (jw * 0.5) + (lev * 0.2)
    
    if phonetic > 0.9:
        combined = max(combined, phonetic * 0.95)
    
    if is_transliteration(t1, t2):
        return max(combined, 0.9), "transliteration variant"
    if combined > 0.85:
        return combined, "high string similarity"
    if combined > 0.7:
        return combined, "moderate similarity"
    return combined, "low similarity"


def merge_tokens(tokens: List[str]) -> List[List[str]]:
    alts = [tokens]
    for i in range(len(tokens) - 1):
        alts.append(tokens[:i] + [tokens[i] + tokens[i+1]] + tokens[i+2:])
    return alts


def align_tokens(t_tokens: List[str], c_tokens: List[str]) -> Tuple[float, List[Tuple]]:
    if not t_tokens or not c_tokens:
        return 0.0, []
    
    alignments = []
    used = set()
    last_idx = -1
    
    for t_tok in t_tokens:
        best_score, best_idx, best_reason = 0.0, -1, ""
        for c_idx, c_tok in enumerate(c_tokens):
            if c_idx in used:
                continue
            if c_idx < last_idx and not is_particle(t_tok) and not is_particle(c_tok):
                continue
            score, reason = token_sim(t_tok, c_tok)
            if score > best_score:
                best_score, best_idx, best_reason = score, c_idx, reason
        
        if best_idx >= 0 and best_score > 0.5:
            alignments.append((t_tok, c_tokens[best_idx], best_score, best_reason))
            used.add(best_idx)
            if not is_particle(t_tok):
                last_idx = best_idx
        else:
            alignments.append((t_tok, None, 0.0, "no match"))
    
    if not alignments:
        return 0.0, alignments
    
    matched = [a[2] for a in alignments if a[1] is not None]
    if not matched:
        return 0.0, alignments
    
    avg = sum(matched) / len(matched)
    coverage = len(matched) / max(len(t_tokens), len(c_tokens))
    
    unmatched = sum(1 for a in alignments if a[1] is None and not is_particle(a[0]))
    if unmatched > 0:
        avg *= (1 - 0.3 * unmatched)
    
    return avg * (0.5 + 0.5 * coverage), alignments


def calc_alignment(t_tokens: List[str], c_tokens: List[str]) -> Tuple[float, List[Tuple]]:
    if not t_tokens or not c_tokens:
        return 0.0, []
    
    t_bases = [t_tokens, normalize_al_prefix(t_tokens)]
    c_bases = [c_tokens, normalize_al_prefix(c_tokens)]
    
    t_alts, c_alts = [], []
    for b in t_bases:
        t_alts.extend(merge_tokens(b))
    for b in c_bases:
        c_alts.extend(merge_tokens(b))
    
    seen_t, seen_c = set(), set()
    t_unique = [t for t in t_alts if tuple(t) not in seen_t and not seen_t.add(tuple(t))]
    c_unique = [c for c in c_alts if tuple(c) not in seen_c and not seen_c.add(tuple(c))]
    
    best_score, best_align = 0.0, []
    for t in t_unique:
        for c in c_unique:
            score, aligns = align_tokens(t, c)
            if score > best_score:
                best_score, best_align = score, aligns
    
    return best_score, best_align


def is_order_swap(t_tokens: List[str], c_tokens: List[str]) -> bool:
    if len(t_tokens) < 2 or len(c_tokens) < 2:
        return False
    
    t_sub = [t for t in t_tokens if not is_particle(t)]
    c_sub = [t for t in c_tokens if not is_particle(t)]
    
    if len(t_sub) != len(c_sub) or len(t_sub) < 2:
        return False
    
    t_norm = [normalize(t) for t in t_sub]
    c_norm = [normalize(c) for c in c_sub]
    
    if sorted(t_norm) == sorted(c_norm) and t_norm != c_norm:
        for t in t_norm:
            if not any(token_sim(t, c)[0] > 0.85 for c in c_norm):
                return False
        return True
    return False


def is_similar_surname(t_tokens: List[str], c_tokens: List[str]) -> bool:
    if not t_tokens or not c_tokens:
        return False
    
    t_last = next((t.lower() for t in reversed(t_tokens) if not is_particle(t)), None)
    c_last = next((c.lower() for c in reversed(c_tokens) if not is_particle(c)), None)
    
    if not t_last or not c_last or t_last == c_last:
        return False
    
    if t_last.startswith(c_last) or c_last.startswith(t_last):
        diff = abs(len(t_last) - len(c_last))
        if 0 < diff <= 2:
            shorter = min(t_last, c_last, key=len)
            suffix = max(t_last, c_last, key=len)[len(shorter):]
            if suffix in ['i', 'ii', 'a', 'ia']:
                return True
    return False


def verify_name(candidate: str, target: Optional[str] = None) -> VerificationResult:
    if target is None:
        target = state.get_target_name()
    
    if target is None:
        return VerificationResult(False, 0.0, "No target name generated yet.", None, candidate)
    
    if not candidate or not candidate.strip():
        return VerificationResult(False, 0.0, "Empty candidate name.", target, candidate)
    
    if normalize(target) == normalize(candidate):
        return VerificationResult(True, 1.0, "Exact match after normalization.", target, candidate)
    
    t_tokens = tokenize(target)
    c_tokens = tokenize(candidate)
    
    if is_order_swap(t_tokens, c_tokens):
        return VerificationResult(False, 0.15, 
            "Same tokens in different order - different identity.", target, candidate)
    
    if is_similar_surname(t_tokens, c_tokens):
        return VerificationResult(False, 0.35, 
            "Similar but different surnames.", target, candidate)
    
    score, alignments = calc_alignment(t_tokens, c_tokens)
    
    details = []
    for t_tok, c_tok, sc, reason in alignments:
        if c_tok:
            details.append(f"'{t_tok}' <-> '{c_tok}' ({reason}, score: {sc:.2f})")
        else:
            details.append(f"'{t_tok}' has no match")
    
    confidence = score
    
    t_first = next((t for t in t_tokens if not is_particle(t)), None)
    c_first = next((c for c in c_tokens if not is_particle(c)), None)
    
    if t_first and c_first:
        first_sim, first_reason = token_sim(t_first, c_first)
        if first_reason == "distinct names":
            confidence = min(confidence, 0.25)
        elif first_sim < 0.5:
            first_align = next((a for a in alignments if a[1] and not is_particle(a[0])), None)
            if not first_align or first_align[2] < 0.7:
                confidence *= 0.5
    
    is_match = confidence >= 0.70
    
    if is_match:
        reason = f"Names match with {confidence:.0%} confidence. "
        if details:
            reason += "Token alignment: " + "; ".join(details[:3])
            if len(details) > 3:
                reason += f" (+{len(details) - 3} more)"
    else:
        reason = f"Names do not match (confidence: {confidence:.0%}). "
        if details:
            issues = [d for d in details if "no match" in d or "score: 0" in d]
            reason += ("Issues: " if issues else "Differences: ") + "; ".join((issues or details)[:2])
    
    return VerificationResult(is_match, confidence, reason, target, candidate)


def verify(target: str, candidate: str) -> VerificationResult:
    return verify_name(candidate, target)
