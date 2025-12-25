"""Test suite for name verification."""

from verifier import verify
from dataclasses import dataclass


@dataclass
class TestCase:
    id: int
    target: str
    candidate: str
    should_match: bool
    rationale: str


TESTS = [
    # Expected matches
    TestCase(1, "Tyler Bliha", "Tlyer Bilha", True, "Transposition/misspelling"),
    TestCase(2, "Al-Hilal", "alhilal", True, "Hyphen and casing"),
    TestCase(3, "Dargulov", "Darguloff", True, "Phonetic suffix (v/ff)"),
    TestCase(4, "Bob Ellensworth", "Robert Ellensworth", True, "Nickname"),
    TestCase(5, "Mohammed Al Fayed", "Muhammad Alfayed", True, "Transliteration"),
    TestCase(6, "Sarah O'Connor", "Sara Oconnor", True, "Apostrophe removal"),
    TestCase(7, "Jonathon Smith", "Jonathan Smith", True, "Spelling variant"),
    TestCase(8, "Abdul Rahman ibn Saleh", "Abdulrahman ibn Saleh", True, "Spacing"),
    TestCase(9, "Al Hassan Al Saud", "Al-Hasan Al Saud", True, "Hyphenation"),
    TestCase(10, "Katherine McDonald", "Catherine Macdonald", True, "Phonetic/Mc-Mac"),
    TestCase(11, "Yusuf Al Qasim", "Youssef Alkasim", True, "Transliteration"),
    TestCase(12, "Steven Johnson", "Stephen Jonson", True, "Phonetic spelling"),
    TestCase(13, "Alexander Petrov", "Aleksandr Petrof", True, "Slavic transliteration"),
    TestCase(14, "Jean-Luc Picard", "Jean Luc Picard", True, "Hyphen removal"),
    TestCase(15, "Mikhail Gorbachov", "Mikhail Gorbachev", True, "Transliteration ending"),
    TestCase(16, "Elizabeth Turner", "Liz Turner", True, "Nickname"),
    TestCase(17, "Omar ibn Al Khattab", "Omar Ibn Alkhattab", True, "Case/spacing"),
    TestCase(18, "Sean O'Brien", "Shawn Obrien", True, "Phonetic + punctuation"),
    
    # Expected non-matches
    TestCase(19, "Emanuel Oscar", "Belinda Oscar", False, "Different first name"),
    TestCase(20, "Michael Thompson", "Michelle Thompson", False, "Distinct names"),
    TestCase(21, "Ali Hassan", "Hassan Ali", False, "Order swap"),
    TestCase(22, "John Smith", "James Smith", False, "Different first name"),
    TestCase(23, "Abdullah ibn Omar", "Omar ibn Abdullah", False, "Patronymic reversal"),
    TestCase(24, "Maria Gonzalez", "Mario Gonzalez", False, "Gendered difference"),
    TestCase(25, "Christopher Nolan", "Christian Nolan", False, "Distinct names"),
    TestCase(26, "Ahmed Al Rashid", "Ahmed Al Rashidi", False, "Different surname"),
    TestCase(27, "Samantha Lee", "Samuel Lee", False, "Different first name"),
    TestCase(28, "Ivan Petrov", "Ilya Petrov", False, "Distinct names"),
    TestCase(29, "Fatima Zahra", "Zahra Fatima", False, "Order inversion"),
    TestCase(30, "William Carter", "Liam Carter", False, "Not equivalent"),
]


def run_test(tc: TestCase) -> tuple:
    result = verify(tc.target, tc.candidate)
    passed = result.match == tc.should_match
    status = "[PASS]" if passed else "[FAIL]"
    expected = "MATCH" if tc.should_match else "NO MATCH"
    actual = "MATCH" if result.match else "NO MATCH"
    
    msg = (f"{status} #{tc.id}: {tc.target} vs {tc.candidate}\n"
           f"       Expected: {expected}, Got: {actual} ({result.confidence:.2f})\n"
           f"       {tc.rationale}")
    return passed, msg


def run_all():
    print("=" * 70)
    print("NAME VERIFIER TESTS")
    print("=" * 70 + "\n")
    
    passed = failed = 0
    failures = []
    
    for tc in TESTS:
        ok, msg = run_test(tc)
        print(msg + "\n")
        if ok:
            passed += 1
        else:
            failed += 1
            failures.append(tc)
    
    print("=" * 70)
    print(f"RESULTS: {passed}/{len(TESTS)} passed ({100*passed/len(TESTS):.1f}%)")
    if failures:
        print("\nFailed:")
        for tc in failures:
            print(f"  #{tc.id}: {tc.target} vs {tc.candidate}")
    print("=" * 70)
    
    return passed, failed


if __name__ == "__main__":
    _, failed = run_all()
    exit(0 if failed == 0 else 1)
