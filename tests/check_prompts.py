#!/usr/bin/env python3
"""Checks that the Hungarian system prompt is the same everywhere.

The prompt that won the Hungarian tests (tests/hu/prompts/hu-v3.txt) ships
as the SYSTEM of ollama/brainharbor-hu.Modelfile. scripts/setup-webui.sh
reads it from there for Open WebUI, so open-webui/defaults.env must not
carry a copy of its own (Open WebUI ignores it there anyway).

Exit code 0 if the Modelfile matches and defaults.env has no prompt, 1
otherwise. Run from anywhere:
python3 tests/check_prompts.py
"""

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "tests/hu/prompts/hu-v3.txt"
MODELFILE = ROOT / "ollama/brainharbor-hu.Modelfile"
DEFAULTS_ENV = ROOT / "open-webui/defaults.env"


def from_modelfile(path: Path) -> str:
    match = re.search(
        r'^SYSTEM """(.*?)"""',
        path.read_text(encoding="utf-8"),
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise ValueError('no SYSTEM """...""" block')
    return match.group(1)


def defaults_env_system(path: Path) -> str | None:
    match = re.search(
        r"^DEFAULT_MODEL_PARAMS='(.*)'$", path.read_text(encoding="utf-8"), re.MULTILINE
    )
    if not match:
        raise ValueError("no DEFAULT_MODEL_PARAMS='...' line")
    return json.loads(match.group(1)).get("system")


def main() -> int:
    # The reference file ends with a newline; the copies don't.
    reference = REFERENCE.read_text(encoding="utf-8").removesuffix("\n")
    failed = False
    try:
        if defaults_env_system(DEFAULTS_ENV) is not None:
            print(f"FAIL  {DEFAULTS_ENV.relative_to(ROOT)}: DEFAULT_MODEL_PARAMS has a \"system\";"
                  " Open WebUI ignores it, scripts/setup-webui.sh sets the prompt")
            failed = True
        else:
            print(f"ok    {DEFAULTS_ENV.relative_to(ROOT)}")
    except (ValueError, json.JSONDecodeError) as error:
        print(f"FAIL  {DEFAULTS_ENV.relative_to(ROOT)}: {error}")
        failed = True
    for path, extract in ((MODELFILE, from_modelfile),):
        name = path.relative_to(ROOT)
        try:
            prompt = extract(path)
        except ValueError as error:
            print(f"FAIL  {name}: {error}")
            failed = True
            continue
        if prompt == reference:
            print(f"ok    {name}")
            continue
        failed = True
        print(f"FAIL  {name} differs from {REFERENCE.relative_to(ROOT)}:")
        diff = difflib.unified_diff(
            reference.splitlines(),
            prompt.splitlines(),
            str(REFERENCE.relative_to(ROOT)),
            str(name),
            lineterm="",
        )
        print("\n".join(diff))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
