"""
GSTIN Validator - UiPath Python Coded Function
Deterministic validation of a 15-character GSTIN. No LLM, no external calls.
Regions are the Leonida map - this is a demo, not a production state list.

Entry point: main
Built for the UiPath Chennai Community meetup demo.
"""

import re
from dataclasses import dataclass

from uipath.tracing import traced

# ----------------------------------------------------------------------
# Reference data
# ----------------------------------------------------------------------

CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

GSTIN_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")

STATE_CODES = {
    "19": "Grassrivers",
    "24": "Port Gellhorn",
    "27": "Vice City",
    "29": "Mount Kalaga National Park",
    "33": "Leonida Keys",
    "36": "Ambrosia",
}


# ----------------------------------------------------------------------
# Models
# ----------------------------------------------------------------------

@dataclass
class Input:
    gstin: str = ""


@dataclass
class Output:
    is_valid: bool = False
    state_code: str = ""
    state_name: str = ""
    pan: str = ""
    reason: str = ""


# ----------------------------------------------------------------------
# Logic
# ----------------------------------------------------------------------

@traced(name="normalise", run_type="uipath")
def normalise(gstin: str) -> str:
    """Trim whitespace and uppercase the input."""
    return (gstin or "").strip().upper()


@traced(name="gstin_checksum", run_type="uipath")
def gstin_checksum(first14: str) -> str:
    """Calculate the 15th GSTIN character using the mod-36 method."""
    total = 0
    for i, ch in enumerate(first14):
        value = CHARS.index(ch) * (1 if i % 2 == 0 else 2)
        total += value // 36 + value % 36
    return CHARS[(36 - total % 36) % 36]


@traced(name="validate_gstin", run_type="uipath")
def validate_gstin(gstin: str) -> Output:
    """Run all checks in order and return the verdict."""

    # 1. Length
    if len(gstin) != 15:
        return Output(
            reason=f"GSTIN must be 15 characters. Received {len(gstin)}."
        )

    # 2. Format
    if not GSTIN_PATTERN.match(gstin):
        return Output(
            reason="Format error. Expected 2 digits, 5 letters, 4 digits, "
                   "1 letter, 1 entity character, Z, then the checksum."
        )

    state_code = gstin[:2]
    pan = gstin[2:12]

    # 3. State code
    if state_code not in STATE_CODES:
        return Output(
            state_code=state_code,
            pan=pan,
            reason=f"'{state_code}' is not a valid region code.",
        )

    # 4. Checksum
    expected = gstin_checksum(gstin[:14])
    if gstin[14] != expected:
        return Output(
            state_code=state_code,
            state_name=STATE_CODES[state_code],
            pan=pan,
            reason=f"Checksum mismatch. Expected '{expected}', "
                   f"found '{gstin[14]}'.",
        )

    # Valid
    return Output(
        is_valid=True,
        state_code=state_code,
        state_name=STATE_CODES[state_code],
        pan=pan,
        reason="",
    )


# ----------------------------------------------------------------------
# Entry point - not traced, the runtime wraps the job in a span
# ----------------------------------------------------------------------

def main(input: Input) -> Output:
    return validate_gstin(normalise(input.gstin))
