"""
Threaded execution engine to stream subprocess output directly to CustomTkinter widgets.
"""
import subprocess
import threading
import os
from typing import Callable, List, Optional


class AsyncCommandRunner:
    """Runs shell commands / scripts in a background thread and streams stdout/stderr."""

    def __init__(
        self,
        command: List[str],
        on_output: Callable[[str, str], None],
        on_complete: Optional[Callable[[int], None]] = None,
    ):
        """
        :param command: Command arguments list (e.g. ['ffuf', '-u', ...])
        :param on_output: Callback function taking (line_text, stream_type: 'stdout'|'stderr'|'system')
        :param on_complete: Callback function taking (return_code)
        """
        self.command = command
        self.on_output = on_output
        self.on_complete = on_complete
        self.process: Optional[subprocess.Popen] = None
        self._thread: Optional[threading.Thread] = None
        self.is_running = False

    def start(self):
        """Starts process execution on a background thread."""
        self.is_running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        """Terminates the running process gracefully."""
        if self.process and self.is_running:
            try:
                self.process.terminate()
                self.on_output("\n[!] Process terminated by user.\n", "stderr")
            except Exception as e:
                self.on_output(f"\n[!] Error terminating process: {e}\n", "stderr")
            finally:
                self.is_running = False

    def _run(self):
        try:
            display_command = self._display_command()
            self.on_output(f"[*] Executing: {display_command}\n\n", "system")

            self.process = subprocess.Popen(
                self.command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",    # <--- FORCES UTF-8 DECODING
                errors="replace",
                bufsize=1,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW if subprocess.os.name == "nt" else 0,
            )

            # Stream output line by line
            if self.process.stdout:
                for line in iter(self.process.stdout.readline, ""):
                    if not self.is_running:
                        break
                    self.on_output(line, "stdout")
                self.process.stdout.close()

            self.process.wait()
            return_code = self.process.returncode

            if self.on_complete:
                self.on_complete(return_code)

        except FileNotFoundError:
            self.on_output(f"\n[X] Error: Binary not found -> {os.path.basename(self.command[0])}\n", "stderr")
            if self.on_complete:
                self.on_complete(-1)
        except Exception as ex:
            self.on_output(f"\n[X] Execution Exception: {str(ex)}\n", "stderr")
            if self.on_complete:
                self.on_complete(-1)
        finally:
            self.is_running = False

    def _display_command(self) -> str:
        """Show a readable command without exposing machine-specific full paths."""
        display_parts = []
        for part in self.command:
            if part.lower().endswith(("python.exe", "python")):
                display_parts.append("python")
            elif os.path.isabs(part) and not part.startswith(("http://", "https://")):
                display_parts.append(os.path.basename(part))
            else:
                display_parts.append(part)
        return " ".join(display_parts)