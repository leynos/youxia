"""Check that the release workflow takes its toolchain from rust-toolchain.toml."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from support import ROOT

RELEASE = ROOT / ".github/workflows/release.yml"
OUTPUT_REFERENCE = "steps.toolchain.outputs.channel"
DATED_NIGHTLY = re.compile(r"nightly-\d{4}-\d{2}-\d{2}")


def _active_lines(text: str) -> list[str]:
    """Return the workflow lines that are not comments."""
    return [line for line in text.splitlines() if not line.lstrip().startswith("#")]


def _derivation_script(text: str) -> str:
    """Return the body of the run block that belongs to the `toolchain` step."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "id: toolchain")
    run = next(
        i for i in range(start, len(lines)) if lines[i].strip().startswith("run:")
    )
    body: list[str] = []
    indent = len(lines[run]) - len(lines[run].lstrip())
    for line in lines[run + 1 :]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        body.append(line.strip())
    return "\n".join(body)


class ReleaseToolchainTests(unittest.TestCase):
    """The release build follows the manifest that Dependabot keeps current."""

    def test_the_derivation_step_reads_the_channel_from_the_manifest(self) -> None:
        """Run the step against two manifests and expect each channel back."""
        script = _derivation_script(RELEASE.read_text())
        for channel in ("nightly-2030-01-03", "nightly-2031-06-12"):
            with self.subTest(channel=channel), tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                (work / "rust-toolchain.toml").write_text(
                    f'[toolchain]\nchannel = "{channel}"\ncomponents = ["clippy"]\n'
                )
                output = work / "github-output"
                subprocess.run(
                    ["bash", "-c", script],
                    cwd=work,
                    env={"GITHUB_OUTPUT": str(output), "PATH": "/usr/bin:/bin"},
                    check=True,
                    capture_output=True,
                )
                self.assertEqual(
                    output.read_text().strip(),
                    f"channel={channel}",
                    "The step must publish the channel the manifest names",
                )

    def test_the_toolchain_consumers_use_the_derived_channel(self) -> None:
        """Feed both setup-rust and cross from the step output, with no dated pin."""
        active = _active_lines(RELEASE.read_text())
        setup = [line for line in active if line.strip().startswith("toolchain:")]
        cross = [line for line in active if "cross +" in line]
        self.assertTrue(setup, "The release job must set the setup-rust toolchain")
        self.assertTrue(cross, "The release job must build with cross")
        for line in setup + cross:
            self.assertIn(OUTPUT_REFERENCE, line, "A consumer restates the toolchain")
        self.assertEqual(
            [line for line in active if DATED_NIGHTLY.search(line)],
            [],
            "The release workflow must not name a dated nightly",
        )


if __name__ == "__main__":
    unittest.main()
