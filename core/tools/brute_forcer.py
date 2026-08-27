"""Bounded offline password brute-forcing for local encrypted files."""
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import dataclass
import io
import multiprocessing
from pathlib import Path
import zipfile


SUPPORTED_FORMATS = ("ZIP", "PDF", "MS Office", "7z")


@dataclass
class BruteForceResult:
	format_name: str
	password: str | None
	checked: int
	cancelled: bool = False


def detect_file_format(file_path: str | Path) -> str:
	"""Identify common encrypted file containers using signatures and extensions."""
	path = Path(file_path)
	with path.open("rb") as file_handle:
		header = file_handle.read(8)

	if header.startswith(b"%PDF"):
		return "PDF"
	if header.startswith(b"7z\xbc\xaf'\x1c"):
		return "7z"
	if header.startswith(b"PK"):
		return "ZIP"
	if header.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
		return "MS Office"

	by_extension = {
		".doc": "MS Office", ".docx": "MS Office", ".xls": "MS Office",
		".xlsx": "MS Office", ".ppt": "MS Office", ".pptx": "MS Office",
		".zip": "ZIP", ".7z": "7z", ".pdf": "PDF",
	}
	try:
		return by_extension[path.suffix.lower()]
	except KeyError as error:
		raise ValueError("Unsupported or unrecognized file format.") from error


def worker_count() -> int:
	"""Use available CPU information without spawning an excessive process pool."""
	return max(1, multiprocessing.cpu_count() - 1)


def _try_password(arguments: tuple[str, str, str]) -> str | None:
	file_path, format_name, password = arguments
	try:
		if format_name == "ZIP":
			try:
				import pyzipper
				with pyzipper.AESZipFile(file_path) as archive:
					archive.setpassword(password.encode("utf-8"))
					archive.testzip()
				return password
			except ImportError:
				with zipfile.ZipFile(file_path) as archive:
					archive.setpassword(password.encode("utf-8"))
					archive.testzip()
				return password

		if format_name == "7z":
			import py7zr
			with py7zr.SevenZipFile(file_path, mode="r", password=password) as archive:
				archive.list()
			return password

		if format_name == "PDF":
			import pikepdf
			with pikepdf.open(file_path, password=password):
				return password

		if format_name == "MS Office":
			import msoffcrypto
			with open(file_path, "rb") as encrypted_file:
				office_file = msoffcrypto.OfficeFile(encrypted_file)
				office_file.load_key(password=password)
				office_file.decrypt(io.BytesIO())
			return password
	except Exception:
		return None
	return None


def _is_encrypted(file_path: str, format_name: str) -> bool:
	if format_name == "ZIP":
		with zipfile.ZipFile(file_path) as archive:
			return any(info.flag_bits & 0x1 for info in archive.infolist())
	if format_name == "7z":
		import py7zr
		with py7zr.SevenZipFile(file_path, mode="r") as archive:
			return archive.needs_password()
	if format_name == "PDF":
		import pikepdf
		try:
			with pikepdf.open(file_path) as document:
				return document.is_encrypted
		except pikepdf.PasswordError:
			return True
	if format_name == "MS Office":
		import msoffcrypto
		with open(file_path, "rb") as source:
			office_file = msoffcrypto.OfficeFile(source)
			return office_file.is_encrypted()
	return False


def brute_force_password(
	file_path: str | Path,
	wordlist_path: str | Path,
	progress_callback=None,
	cancel_event=None,
	batch_size: int = 1_000,
) -> BruteForceResult:
	"""Stream a local wordlist through bounded worker processes."""
	file_path = str(file_path)
	wordlist = Path(wordlist_path)
	if not wordlist.is_file():
		raise FileNotFoundError(f"Wordlist not found: {wordlist}")
	format_name = detect_file_format(file_path)
	if not _is_encrypted(file_path, format_name):
		raise ValueError(f"The selected {format_name} file is not encrypted.")
	workers = worker_count()
	checked = 0

	def batches():
		with wordlist.open("r", encoding="utf-8", errors="replace") as source:
			batch = []
			for line in source:
				candidate = line.rstrip("\r\n")
				if candidate:
					batch.append(candidate)
				if len(batch) >= batch_size:
					yield batch
					batch = []
			if batch:
				yield batch

	pool = ProcessPoolExecutor(max_workers=workers)
	pool_stopped = False
	try:
		pending = set()
		batch_source = iter(batches())
		for _ in range(workers):
			try:
				batch = next(batch_source)
			except StopIteration:
				break
			pending.add(pool.submit(_check_batch, file_path, format_name, batch))

		while pending:
			if cancel_event and cancel_event.is_set():
				for future in pending:
					future.cancel()
				_stop_pool(pool)
				pool_stopped = True
				pending.clear()
				return BruteForceResult(format_name, None, checked, cancelled=True)

			done, pending = wait(pending, return_when=FIRST_COMPLETED)
			for future in done:
				batch_checked, match = future.result()
				checked += batch_checked
				if progress_callback:
					progress_callback(checked)
				if match:
					for other in pending:
						other.cancel()
					_stop_pool(pool)
					pool_stopped = True
					pending.clear()
					return BruteForceResult(format_name, match, checked)
				try:
					batch = next(batch_source)
				except StopIteration:
					continue
				pending.add(pool.submit(_check_batch, file_path, format_name, batch))

		return BruteForceResult(format_name, None, checked)
	finally:
		if not pool_stopped:
			pool.shutdown(wait=True)


def _stop_pool(pool: ProcessPoolExecutor) -> None:
	"""Cancel queued work and terminate workers when supported by Python."""
	if hasattr(pool, "terminate_workers"):
		pool.terminate_workers()
	else:
		pool.shutdown(wait=False, cancel_futures=True)


def _check_batch(file_path: str, format_name: str, candidates: list[str]) -> tuple[int, str | None]:
	for candidate in candidates:
		if _try_password((file_path, format_name, candidate)):
			return candidates.index(candidate) + 1, candidate
	return len(candidates), None
