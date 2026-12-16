"""Antigravity CLI in headless print mode (``agy -p``), using the local login.

No API key is needed. Each call runs in a fresh empty temporary directory::

    agy --output-format json --model MODEL --disable-slash-commands
        --settings SETTINGS.json --agent mm-arena [--effort LEVEL] -p=PROMPT

with the system prompt placed in a workspace-local custom agent definition that disables tools,
and ``--settings`` denying all tool permissions, disabling slash commands and disabling extra
credit spend. ``max_tokens`` is not supported by the CLI and is ignored. Auth, quota,
rate-limit and unknown-model failures raise ``InfraError`` immediately without retrying.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Mapping
from functools import lru_cache
from typing import Any

from mmarena.agents.base import InfraError
from mmarena.pricing import list_cost
from mmarena.providers.base import Completion, TransientError, UserInput, join_user, with_retries

EFFORTS = ("low", "medium", "high", "xhigh", "max")

# Auth, quota, rate-limit, and model-selection failures: never retry-hammer.
_FATAL = re.compile(
    r"authentication|not logged in|/login|oauth|unauthori[sz]ed|credentials|forbidden"
    r"|credit balance|usage limit|quota|rate[- ]?limit|too many requests|resource[-_ ]?exhausted"
    r"|invalid model|not recognized as a known model|model .* not found"
    r"|\b(?:401|403|404|429)\b",
    re.IGNORECASE,
)
_TAIL = 400

_AGENT_NAME = "mm-arena"
_ISOLATED_SETTINGS: dict[str, Any] = {
    "enableTerminalSandbox": False,
    "disableSlashCommands": True,
    "useG1Credits": False,
    "permissions": {
        "allow": [],
        "deny": [
            "command(*)",
            "read_file(*)",
            "write_file(*)",
            "read_url(*)",
            "execute_url(*)",
            "download_url(*)",
            "mcp(*)",
        ],
    },
}


@lru_cache(maxsize=8)
def cli_version(exe: str, timeout: float = 30.0) -> str | None:
    """``agy --version`` output (for example ``"1.5.29"``); ``None`` on failure.

    Makes no model call. Cached per executable path for the life of the process.
    """
    try:
        proc = subprocess.run(
            [exe, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    out = (proc.stdout or "").strip().splitlines()
    return out[0].strip()[:200] if proc.returncode == 0 and out else None


def _tail(text: str, n: int = _TAIL) -> str:
    return text.strip()[-n:]


def _result_object(stdout: str) -> dict[str, Any] | None:
    """The JSON envelope printed by ``agy --output-format json`` (possibly after log lines)."""
    stripped = stdout.strip()
    if not stripped:
        return None
    try:
        obj = json.loads(stripped)
        if isinstance(obj, dict):
            return obj
    except ValueError:
        pass
    decoder = json.JSONDecoder()
    found = None
    for line in stdout.splitlines():
        start = line.find("{")
        if start < 0:
            continue
        try:
            obj, _ = decoder.raw_decode(line, start)
        except ValueError:
            continue
        if isinstance(obj, dict) and ("status" in obj or "response" in obj):
            found = obj
    return found


def _int(v: Any) -> int:
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else 0


def parse_cli_output(
    stdout: str, stderr: str, exit_code: int | None, requested_model: str | None = None
) -> Completion:
    """Turn ``agy --output-format json`` output into a Completion.

    Raises ``InfraError`` immediately for auth, quota, rate-limit, unknown-model and canceled
    failures, and ``TransientError`` for other transient failures.
    """
    obj = _result_object(stdout)
    if obj is None:
        detail = _tail(stderr) or _tail(stdout) or "no output"
        if _FATAL.search(detail):
            raise InfraError(f"agy-cli: {detail}")
        raise TransientError(f"agy-cli: exit code {exit_code} without a JSON result: {detail}")

    status = obj.get("status")
    error = obj.get("error") if isinstance(obj.get("error"), str) else ""
    text = obj.get("response") if isinstance(obj.get("response"), str) else ""
    if status != "SUCCESS" or error or (exit_code not in (None, 0)):
        detail = f"{status}: {_tail(error) or _tail(stderr) or _tail(text)}"
        if _FATAL.search(detail) or status in ("CANCELED", "INTERRUPTED", "INVALID"):
            raise InfraError(f"agy-cli: {detail}")
        raise TransientError(f"agy-cli: {detail}")

    tokens = obj.get("usage") if isinstance(obj.get("usage"), Mapping) else {}
    usage = {
        "input_tokens": _int(tokens.get("input_tokens")),
        "output_tokens": _int(tokens.get("output_tokens")),
        "cache_read_tokens": _int(tokens.get("cache_read_tokens")),
        "cache_write_tokens": _int(tokens.get("cache_write_tokens")),
    }
    if _int(tokens.get("thinking_tokens")):
        usage["reasoning_tokens"] = _int(tokens.get("thinking_tokens"))

    raw_model = obj.get("model")
    model = raw_model if isinstance(raw_model, str) and raw_model else (requested_model or "")
    listed = list_cost(model, usage)
    stop_reason = obj.get("stop_reason")
    return Completion(
        text=text,
        usage=usage,
        cost_usd=listed,
        model=model,
        stop_reason=stop_reason if isinstance(stop_reason, str) else None,
    )


def _agent_markdown(system: str) -> str:
    body = system.rstrip() + "\n" if system else ""
    return (
        "---\n"
        f"name: {_AGENT_NAME}\n"
        "description: Stateless market maker for mm-arena\n"
        "tools: []\n"
        "mainAgent: true\n"
        "subagent: false\n"
        "---\n"
        f"{body}"
    )


class AgyCLIProvider:
    name = "agy-cli"

    def __init__(
        self,
        model: str,
        *,
        effort: str | None = None,
        executable: str = "agy",
        timeout: float = 600.0,
        retries: int = 2,
        extra_args: tuple[str, ...] = (),
    ):
        if effort is not None and effort not in EFFORTS:
            raise ValueError(f"effort must be one of {', '.join(EFFORTS)}, got {effort!r}")
        self.model = model
        self.effort = effort
        self.executable = executable
        self.timeout = timeout
        self.retries = retries
        self.extra_args = tuple(extra_args)
        self.options: dict[str, Any] = {"effort": effort, "extra_args": list(self.extra_args)}

    def argv(self, exe: str, settings_file: str, prompt: str) -> list[str]:
        argv = [
            exe,
            "--output-format",
            "json",
            "--model",
            self.model,
            "--disable-slash-commands",
            "--settings",
            settings_file,
            "--agent",
            _AGENT_NAME,
        ]
        if self.effort:
            argv += ["--effort", self.effort]
        argv += list(self.extra_args)
        argv.append(f"-p={prompt}")
        return argv

    def _run_once(self, exe: str, system: str, user: str) -> Completion:
        with tempfile.TemporaryDirectory(prefix="mmarena-agy-", ignore_cleanup_errors=True) as tmp:
            settings_file = os.path.join(tmp, "settings.json")
            with open(settings_file, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(_ISOLATED_SETTINGS, fh)
            work = os.path.join(tmp, "work")
            agent_dir = os.path.join(work, ".agents", "agents", _AGENT_NAME)
            os.makedirs(agent_dir)
            with open(
                os.path.join(agent_dir, "agent.md"), "w", encoding="utf-8", newline="\n"
            ) as fh:
                fh.write(_agent_markdown(system))
            started = time.perf_counter()
            try:
                proc = subprocess.run(
                    self.argv(exe, settings_file, user),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=work,
                    timeout=self.timeout,
                )
            except subprocess.TimeoutExpired as exc:
                raise TransientError(f"agy-cli: timed out after {self.timeout}s") from exc
            except OSError as exc:
                raise InfraError(f"agy-cli: could not start {exe}: {exc}") from exc
            latency = time.perf_counter() - started
        comp = parse_cli_output(proc.stdout or "", proc.stderr or "", proc.returncode, self.model)
        comp.latency_s = round(latency, 3)
        comp.model = comp.model or self.model
        return comp

    def harness_version(self) -> str | None:
        """Antigravity CLI version, recorded in each trace's provenance."""
        exe = shutil.which(self.executable)
        return cli_version(exe) if exe else None

    def complete(self, system: str, user: UserInput, *, max_tokens: int) -> Completion:
        exe = shutil.which(self.executable)
        if exe is None:
            raise InfraError(f"agy-cli: executable {self.executable!r} not found on PATH")
        text = join_user(user)
        return with_retries(
            lambda: self._run_once(exe, system, text), attempts=self.retries, what="agy-cli"
        )
