"""String similarity utilities."""

from difflib import SequenceMatcher
from typing import Tuple


def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            current_row.append(min(
                previous_row[j + 1] + 1,
                current_row[j] + 1,
                previous_row[j] + (c1 != c2)
            ))
        previous_row = current_row
    return previous_row[-1]


def levenshtein_similarity(s1: str, s2: str) -> float:
    if not s1 and not s2:
        return 1.0
    if not s1 or not s2:
        return 0.0
    return 1.0 - (levenshtein_distance(s1, s2) / max(len(s1), len(s2)))


def jaro_similarity(s1: str, s2: str) -> float:
    if s1 == s2:
        return 1.0
    
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0
    
    match_dist = max(len1, len2) // 2 - 1
    if match_dist < 0:
        match_dist = 0
    
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    matches = 0
    
    for i in range(len1):
        start = max(0, i - match_dist)
        end = min(i + match_dist + 1, len2)
        for j in range(start, end):
            if s2_matches[j] or s1[i] != s2[j]:
                continue
            s1_matches[i] = s2_matches[j] = True
            matches += 1
            break
    
    if matches == 0:
        return 0.0
    
    transpositions = 0
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1
    
    return ((matches/len1) + (matches/len2) + ((matches - transpositions//2)/matches)) / 3


def jaro_winkler_similarity(s1: str, s2: str, prefix_weight: float = 0.1) -> float:
    jaro = jaro_similarity(s1, s2)
    prefix_len = 0
    for i in range(min(len(s1), len(s2), 4)):
        if s1[i] == s2[i]:
            prefix_len += 1
        else:
            break
    return jaro + (prefix_len * prefix_weight * (1 - jaro))


def sequence_similarity(s1: str, s2: str) -> float:
    return SequenceMatcher(None, s1, s2).ratio()


def metaphone(word: str) -> str:
    if not word:
        return ""
    
    word = word.upper()
    result = []
    i = 0
    length = len(word)
    
    if word[:2] in ('GN', 'KN', 'PN', 'AE', 'WR'):
        i = 1
    elif word[0] == 'X':
        word = 'S' + word[1:]
    elif word[:2] == 'WH':
        word = 'W' + word[2:]
    
    while i < length:
        c = word[i]
        
        if c in 'AEIOU':
            if i == 0:
                result.append(c)
            i += 1
            continue
        
        if i > 0 and c == word[i-1]:
            i += 1
            continue
        
        if c == 'B':
            if not (i == length - 1 and i > 0 and word[i-1] == 'M'):
                result.append('B')
        elif c == 'C':
            if i + 1 < length and word[i+1] in 'EIY':
                result.append('S')
            elif i + 1 < length and word[i+1] == 'H':
                result.append('X')
                i += 1
            else:
                result.append('K')
        elif c == 'D':
            if i + 2 < length and word[i+1:i+3] in ('GE', 'GI', 'GY'):
                result.append('J')
            else:
                result.append('T')
        elif c == 'F':
            result.append('F')
        elif c == 'G':
            if i + 1 < length and word[i+1] in 'EIY':
                result.append('J')
            elif i + 1 < length and word[i+1] == 'H':
                i += 1
            elif not (i + 1 < length and word[i+1] == 'N'):
                result.append('K')
        elif c == 'H':
            if not (i > 0 and word[i-1] in 'AEIOU' and (i + 1 >= length or word[i+1] in 'AEIOU')):
                if i == 0 or word[i-1] not in 'CSPTG':
                    result.append('H')
        elif c == 'J':
            result.append('J')
        elif c == 'K':
            if not (i > 0 and word[i-1] == 'C'):
                result.append('K')
        elif c in 'LMN':
            result.append(c)
        elif c == 'P':
            if i + 1 < length and word[i+1] == 'H':
                result.append('F')
                i += 1
            else:
                result.append('P')
        elif c == 'Q':
            result.append('K')
        elif c == 'R':
            result.append('R')
        elif c == 'S':
            if i + 1 < length and word[i+1] == 'H':
                result.append('X')
                i += 1
            elif i + 2 < length and word[i+1:i+3] in ('IO', 'IA'):
                result.append('X')
            else:
                result.append('S')
        elif c == 'T':
            if i + 1 < length and word[i+1] == 'H':
                result.append('0')
                i += 1
            elif i + 2 < length and word[i+1:i+3] in ('IO', 'IA'):
                result.append('X')
            else:
                result.append('T')
        elif c == 'V':
            result.append('F')
        elif c == 'W':
            if i + 1 < length and word[i+1] in 'AEIOU':
                result.append('W')
        elif c == 'X':
            result.append('KS')
        elif c == 'Y':
            if i + 1 < length and word[i+1] in 'AEIOU':
                result.append('Y')
        elif c == 'Z':
            result.append('S')
        
        i += 1
    
    return ''.join(result)


def phonetic_similarity(s1: str, s2: str) -> float:
    m1, m2 = metaphone(s1), metaphone(s2)
    if not m1 or not m2:
        return 0.0
    if m1 == m2:
        return 1.0
    return jaro_winkler_similarity(m1, m2)


def combined_similarity(s1: str, s2: str) -> Tuple[float, str]:
    if s1.lower() == s2.lower():
        return 1.0, "exact"
    
    s1_lower, s2_lower = s1.lower(), s2.lower()
    jw = jaro_winkler_similarity(s1_lower, s2_lower)
    lev = levenshtein_similarity(s1_lower, s2_lower)
    phonetic = phonetic_similarity(s1_lower, s2_lower)
    seq = sequence_similarity(s1_lower, s2_lower)
    
    combined = (jw * 0.35) + (phonetic * 0.30) + (lev * 0.20) + (seq * 0.15)
    
    scores = [(jw, "string"), (phonetic, "phonetic"), (lev, "edit"), (seq, "sequence")]
    return combined, max(scores, key=lambda x: x[0])[1]
