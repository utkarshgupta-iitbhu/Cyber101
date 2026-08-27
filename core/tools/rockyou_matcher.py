"""Offline password predictability and strength evaluation."""
from dataclasses import dataclass
import math
from pathlib import Path
import re
from threading import Event
from typing import Callable, Optional


@dataclass
class PasswordEvaluation:
	"""Combined result from the local corpus and basic strength checks."""

	found_in_corpus: bool
	corpus_line: Optional[int]
	scanned_entries: int
	strength_score: int
	strength_label: str
	entropy_bits: float
	checks: dict[str, bool]


def calculate_strength(password: str) -> tuple[int, str, float, dict[str, bool]]:
	"""Return a practical score using length, character variety, and patterns."""
	checks = {
		"At least 8 characters": len(password) >= 8,
		"At least 15 characters": len(password) >= 15,
		"Uppercase letter": any(character.isupper() for character in password),
		"Lowercase letter": any(character.islower() for character in password),
		"Number": any(character.isdigit() for character in password),
		"Symbol": any(not character.isalnum() for character in password),
		"No repeated characters": not has_repeats(password),
		"No common sequences": not has_common_sequence(password),
	}

	pool_size = 0
	if checks["Lowercase letter"]:
		pool_size += 26
	if checks["Uppercase letter"]:
		pool_size += 26
	if checks["Number"]:
		pool_size += 10
	if checks["Symbol"]:
		pool_size += 33
	if any(ord(character) > 127 for character in password):
		pool_size += 100

	raw_entropy = len(password) * math.log2(pool_size) if pool_size else 0.0
	penalty = 15 if has_repeats(password) else 0
	penalty += 25 if has_common_sequence(password) else 0
	entropy_bits = max(0.0, raw_entropy - penalty)

	length_score = min(45, len(password) * 3)
	variety_score = sum(
		10 for requirement in ("Uppercase letter", "Lowercase letter", "Number", "Symbol") if checks[requirement]
	)
	pattern_score = 15 if checks["No repeated characters"] else 0
	pattern_score += 15 if checks["No common sequences"] else 0
	score = min(100, length_score + variety_score + pattern_score)
	labels = ((20, "Very Weak"), (40, "Weak"), (60, "Fair"), (80, "Good"), (101, "Strong"))
	strength_label = next(label for limit, label in labels if score < limit)
	return score, strength_label, entropy_bits, checks


def has_repeats(password: str) -> bool:
	"""Detect three identical consecutive characters."""
	return bool(re.search(r"(.)\1\1", password))


def has_common_sequence(password: str) -> bool:
	"""Detect common numeric, alphabetic, keyboard, and substitution patterns."""
	lower_password = password.casefold()
	patterns = (
		"123", "234", "345", "456", "567", "678", "789",
		"abc", "bcd", "qwerty", "asdf", "password", "letmein",
	)
	return any(pattern in lower_password for pattern in patterns)


def evaluate_password(
	password: str,
	wordlist_path: str | Path,
	cancel_event: Optional[Event] = None,
	progress_callback: Optional[Callable[[int], None]] = None,
) -> PasswordEvaluation:
	"""Evaluate a password entirely offline against the supplied local wordlist."""
	strength_score, strength_label, entropy_bits, checks = calculate_strength(password)
	scanned_entries = 0
	corpus_line = None

	with Path(wordlist_path).open("r", encoding="utf-8", errors="replace") as wordlist:
		for line_number, line in enumerate(wordlist, start=1):
			if cancel_event and cancel_event.is_set():
				break

			scanned_entries = line_number
			candidate = line.rstrip("\r\n")
			if candidate == password:
				corpus_line = line_number
				break

			if progress_callback and line_number % 100_000 == 0:
				progress_callback(line_number)

	if corpus_line is not None:
		strength_score = min(strength_score, 20)
		strength_label = "Very Weak"

	return PasswordEvaluation(
		found_in_corpus=corpus_line is not None,
		corpus_line=corpus_line,
		scanned_entries=scanned_entries,
		strength_score=strength_score,
		strength_label=strength_label,
		entropy_bits=entropy_bits,
		checks=checks,
	)
