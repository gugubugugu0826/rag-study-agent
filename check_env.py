"""
Windows environment checker for the RAG / Agent study project.

The script checks common developer tools, Python imports, and local service
ports. It keeps running after failures and writes a text report at the end.
"""

from __future__ import annotations

import datetime as _dt
import importlib
import os
import platform
import shutil
import socket
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


PROJECT_PATH = Path(r"D:\AI_Study\01_RAG_Agent_Project\rag-study-agent")
CONDA_ENV_PATH = Path(r"D:\AI_Study\conda_envs\rag-agent")
TARGET_PYTHON_MAJOR = 3
TARGET_PYTHON_MINOR = 11
REPORT_FILE = PROJECT_PATH / "environment_check_report.txt"


TOOLS = [
    ("Python", "python", ["python", "--version"]),
    ("pip", "pip", ["pip", "--version"]),
    ("conda", "conda", ["conda", "--version"]),
    ("git", "git", ["git", "--version"]),
    ("node", "node", ["node", "--version"]),
    ("npm", "npm", ["npm", "--version"]),
    ("docker", "docker", ["docker", "--version"]),
    ("ollama", "ollama", ["ollama", "--version"]),
    ("redis-cli", "redis-cli", ["redis-cli", "--version"]),
    ("mysql", "mysql", ["mysql", "--version"]),
    ("psql", "psql", ["psql", "--version"]),
    ("mongod", "mongod", ["mongod", "--version"]),
    ("mongosh", "mongosh", ["mongosh", "--version"]),
]


PYTHON_PACKAGES = [
    ("langchain", "langchain"),
    ("langgraph", "langgraph"),
    ("chromadb", "chromadb"),
    ("faiss", "faiss"),
    ("streamlit", "streamlit"),
    ("fastapi", "fastapi"),
    ("uvicorn", "uvicorn"),
    ("pypdf", "pypdf"),
    ("fitz", "fitz"),
    ("docx", "docx"),
    ("markdown", "markdown"),
    ("sentence_transformers", "sentence_transformers"),
    ("tiktoken", "tiktoken"),
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("sklearn", "sklearn"),
    ("dotenv", "dotenv"),
    ("requests", "requests"),
    ("rich", "rich"),
    ("tqdm", "tqdm"),
    ("jupyter", "jupyter"),
]


PORTS = [
    ("Ollama", "127.0.0.1", 11434),
    ("Redis", "127.0.0.1", 6379),
    ("MySQL", "127.0.0.1", 3306),
    ("PostgreSQL", "127.0.0.1", 5432),
    ("MongoDB", "127.0.0.1", 27017),
]


@dataclass
class CheckResult:
    category: str
    name: str
    status: str
    message: str


class Reporter:
    def __init__(self) -> None:
        self.results: list[CheckResult] = []

    def add(self, category: str, name: str, status: str, message: str) -> None:
        result = CheckResult(category, name, status, message)
        self.results.append(result)
        print(format_result(result))

    def section(self, title: str) -> None:
        print()
        print("=" * 72)
        print(title)
        print("=" * 72)

    def write_report(self, path: Path) -> None:
        counts = {
            "OK": sum(1 for item in self.results if item.status == "OK"),
            "WARNING": sum(1 for item in self.results if item.status == "WARNING"),
            "FAIL": sum(1 for item in self.results if item.status == "FAIL"),
        }
        lines = [
            "RAG / Agent Environment Check Report",
            f"Generated at: {_dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Computer: {platform.node()}",
            f"OS: {platform.platform()}",
            f"Python executable: {sys.executable}",
            f"Python version: {platform.python_version()}",
            f"Project path: {PROJECT_PATH}",
            f"Conda env path: {CONDA_ENV_PATH}",
            "",
            f"Summary: OK={counts['OK']} WARNING={counts['WARNING']} FAIL={counts['FAIL']}",
            "",
        ]

        current_category = None
        for result in self.results:
            if result.category != current_category:
                current_category = result.category
                lines.extend(["", f"[{current_category}]"])
            lines.append(f"{result.status:7} {result.name:24} {result.message}")

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def format_result(result: CheckResult) -> str:
    return f"[{result.status:7}] {result.category:14} {result.name:24} {result.message}"


def run_command(command: list[str], timeout: int = 8) -> tuple[bool, str]:
    try:
        # On Windows, tools such as conda/npm are often .BAT or .CMD files.
        # Running through the shell lets those wrappers execute correctly.
        use_shell = os.name == "nt" and Path(shutil.which(command[0]) or "").suffix.lower() in {".bat", ".cmd"}
        command_to_run = subprocess.list2cmdline(command) if use_shell else command
        completed = subprocess.run(
            command_to_run,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=use_shell,
        )
        output = (completed.stdout or completed.stderr or "").strip()
        if completed.returncode == 0:
            return True, first_line(output)
        return False, first_line(output) or f"exit code {completed.returncode}"
    except FileNotFoundError:
        return False, "command not found"
    except subprocess.TimeoutExpired:
        return False, f"command timed out after {timeout}s"
    except Exception as exc:  # Keep checking even on unexpected command issues.
        return False, f"{type(exc).__name__}: {exc}"


def first_line(text: str) -> str:
    return text.splitlines()[0].strip() if text else ""


def check_path(reporter: Reporter) -> None:
    reporter.section("Basic Paths")
    current_path = Path.cwd()

    if PROJECT_PATH.exists():
        reporter.add("Path", "Project directory", "OK", str(PROJECT_PATH))
    else:
        reporter.add("Path", "Project directory", "WARNING", f"not found: {PROJECT_PATH}")

    if current_path.resolve() == PROJECT_PATH.resolve() if PROJECT_PATH.exists() else False:
        reporter.add("Path", "Current directory", "OK", str(current_path))
    else:
        reporter.add("Path", "Current directory", "WARNING", f"currently running from: {current_path}")

    if CONDA_ENV_PATH.exists():
        reporter.add("Path", "Conda env directory", "OK", str(CONDA_ENV_PATH))
    else:
        reporter.add("Path", "Conda env directory", "WARNING", f"not found: {CONDA_ENV_PATH}")

    active_prefix = os.environ.get("CONDA_PREFIX", "")
    if active_prefix:
        status = "OK" if Path(active_prefix).resolve() == CONDA_ENV_PATH.resolve() else "WARNING"
        reporter.add("Path", "Active CONDA_PREFIX", status, active_prefix)
    else:
        reporter.add("Path", "Active CONDA_PREFIX", "WARNING", "CONDA_PREFIX is not set")


def check_python_version(reporter: Reporter) -> None:
    reporter.section("Python Runtime")
    version = sys.version_info
    if version.major == TARGET_PYTHON_MAJOR and version.minor == TARGET_PYTHON_MINOR:
        reporter.add("Python", "Version", "OK", platform.python_version())
    else:
        reporter.add(
            "Python",
            "Version",
            "WARNING",
            f"running {platform.python_version()}, target is {TARGET_PYTHON_MAJOR}.{TARGET_PYTHON_MINOR}.x",
        )
    reporter.add("Python", "Executable", "OK", sys.executable)


def check_tools(reporter: Reporter) -> None:
    reporter.section("Command Line Tools")
    for display_name, executable, version_command in TOOLS:
        path = shutil.which(executable)
        if not path:
            reporter.add("Tool", display_name, "FAIL", f"{executable} not found in PATH")
            continue

        ok, output = run_command(version_command)
        if ok:
            reporter.add("Tool", display_name, "OK", f"{output} ({path})")
        else:
            reporter.add("Tool", display_name, "WARNING", f"found at {path}, but version check failed: {output}")


def check_python_packages(reporter: Reporter) -> None:
    reporter.section("Python Packages")
    for display_name, import_name in PYTHON_PACKAGES:
        try:
            importlib.import_module(import_name)
            reporter.add("Package", display_name, "OK", f"import {import_name}")
        except Exception as exc:
            reporter.add("Package", display_name, "FAIL", f"cannot import {import_name}: {type(exc).__name__}: {exc}")


def check_ports(reporter: Reporter) -> None:
    reporter.section("Local Service Ports")
    for service, host, port in PORTS:
        if is_port_open(host, port):
            reporter.add("Port", service, "OK", f"{host}:{port} is open")
        else:
            reporter.add("Port", service, "WARNING", f"{host}:{port} is not open")


def is_port_open(host: str, port: int, timeout: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run_checks(checks: list[Callable[[Reporter], None]], reporter: Reporter) -> None:
    for check in checks:
        try:
            check(reporter)
        except Exception as exc:
            reporter.add("Internal", check.__name__, "FAIL", f"{type(exc).__name__}: {exc}")


def main() -> int:
    reporter = Reporter()
    print("RAG / Agent Windows Environment Checker")
    print(f"Report file: {REPORT_FILE}")

    run_checks(
        [
            check_path,
            check_python_version,
            check_tools,
            check_python_packages,
            check_ports,
        ],
        reporter,
    )

    reporter.section("Summary")
    ok_count = sum(1 for item in reporter.results if item.status == "OK")
    warning_count = sum(1 for item in reporter.results if item.status == "WARNING")
    fail_count = sum(1 for item in reporter.results if item.status == "FAIL")
    print(f"OK: {ok_count} | WARNING: {warning_count} | FAIL: {fail_count}")

    try:
        reporter.write_report(REPORT_FILE)
        print(f"\nReport written to: {REPORT_FILE}")
    except Exception as exc:
        print(f"\n[FAIL   ] Could not write report: {type(exc).__name__}: {exc}")
        return 1

    return 0 if fail_count == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
