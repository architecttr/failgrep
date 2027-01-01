"""Run the composite action's Python step with local GitHub output files."""
import os
from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest


@pytest.mark.parametrize("summary", ["true", "false"])
def test_action_counts_all_failures_and_limits_summary(tmp_path, summary):
    action = Path(__file__).resolve().parents[1] / "action.yml"
    step = dedent(action.read_text(encoding="utf-8").split("run: |\n", 1)[1])
    log = tmp_path / "test.log"
    log.write_text("== test session starts ==\n" + "".join(
        f"FAILED t.py::test_{i} - boom\n" for i in range(25)
    ), encoding="utf-8")
    output = tmp_path / "output"
    report = tmp_path / "summary"
    env = dict(os.environ, FG_LOG=str(log), FG_SUMMARY=summary,
               GITHUB_OUTPUT=str(output), GITHUB_STEP_SUMMARY=str(report))
    subprocess.run([sys.executable, "-c", step], env=env, check=True)
    assert output.read_text(encoding="utf-8").strip() == "failure-count=25"
    if summary == "true":
        text = report.read_text(encoding="utf-8")
        assert "20 of 25" in text
        assert "test_19" in text and "test_20" not in text
    else:
        assert not report.exists()
