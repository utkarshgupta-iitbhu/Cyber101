"""Free HIBP Pwned Passwords k-anonymity checker."""
from dataclasses import dataclass
import hashlib

import requests


HIBP_RANGE_URL = "https://api.pwnedpasswords.com/range/{}"
USER_AGENT = "Cyber-101-Toolkit/1.0"


@dataclass
class HIBPResult:
	"""Result returned by the HIBP Pwned Passwords range API."""

	count: int
	severity: str

	@property
	def found(self) -> bool:
		return self.count > 0


class HIBPCheckError(Exception):
	"""Raised when HIBP cannot complete a password range check."""


def classify_severity(count: int) -> str:
	"""Map the occurrence count to clear, user-facing exposure guidance."""
	if count == 0:
		return "No match found"
	if count <= 10:
		return "Low exposure"
	if count <= 1_000:
		return "Significant exposure"
	if count <= 10_000:
		return "High exposure"
	return "Critical exposure"


def check_password(password: str, timeout: float = 15.0) -> HIBPResult:
	"""Check a password through HIBP without sending the password or full hash."""
	if not password:
		raise ValueError("Password cannot be empty")

	full_hash = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
	prefix, suffix = full_hash[:5], full_hash[5:]

	try:
		response = requests.get(
			HIBP_RANGE_URL.format(prefix),
			headers={"User-Agent": USER_AGENT, "Add-Padding": "true"},
			timeout=timeout,
		)
	except requests.RequestException as error:
		raise HIBPCheckError(f"Network request failed: {error}") from error

	if response.status_code != 200:
		if response.status_code == 429:
			raise HIBPCheckError("HIBP rate limit reached. Please try again later.")
		if response.status_code in (403, 503):
			raise HIBPCheckError("HIBP or Cloudflare rejected the request temporarily.")
		raise HIBPCheckError(f"HIBP returned HTTP {response.status_code}.")

	for line in response.text.splitlines():
		try:
			returned_suffix, returned_count = line.strip().split(":", 1)
			if returned_suffix.upper() == suffix:
				count = int(returned_count)
				return HIBPResult(count=count, severity=classify_severity(count))
		except (ValueError, TypeError):
			continue

	return HIBPResult(count=0, severity=classify_severity(0))
