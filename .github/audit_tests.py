"""Дополнительные проверки tests/. Любое новое замечание требует разбора."""

import json
import subprocess
from collections import Counter
from pathlib import Path


def scan(command, findings_code):
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print("$", *command, f"(код {result.returncode})")
    if result.returncode not in (0, findings_code):
        raise SystemExit(result.stderr or result.stdout or "Ошибка анализатора")
    if result.returncode and not result.stdout.strip():
        raise SystemExit(result.stderr or "Нет вывода анализатора")
    return result.stdout


def findings():
    dead = scan(["vulture", "tests"], 3)
    for line in dead.splitlines():
        yield line.replace("\\", "/")
    report = json.loads(scan(["bandit", "-r", "tests", "-f", "json"], 1))
    if report["errors"]:
        raise SystemExit(str(report["errors"]))
    for issue in report["results"]:
        path = Path(issue["filename"])
        number = issue["line_number"]
        source = path.read_text(encoding="utf-8").splitlines()[number - 1].strip()
        yield f"{path.as_posix()}:{number}: {issue['test_id']} {issue['issue_severity']} {source}"


if __name__ == "__main__":
    reviewed = Path("reports/reviewed-tests.txt").read_text(encoding="utf-8")
    actual = Counter(findings())
    for item in sorted(actual):
        print(item)
    new = actual - Counter(reviewed.splitlines())
    if new:
        raise SystemExit("Требуют разбора:\n" + "\n".join(sorted(new)))
    print("Все замечания tests/ разобраны в ANALYSIS.md.")
