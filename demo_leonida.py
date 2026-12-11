"""
Leonida checkpoint demo for the GSTIN Validator.
Runs the real validator and prints the verdict checkpoint-style.

Run: python demo_leonida.py
"""

from main import Input, main

DEMO_GSTINS = [
    "27AAPFU0939F1ZV",
    "33AAACT2727Q1Z3",
    "27AAPFU0939F1ZA",
    "2XAAPFU0939F1ZV",
]


def run(gstin: str) -> None:
    out = main(Input(gstin=gstin))
    print(f"  INPUT    {gstin}")
    if out.is_valid:
        print("  STATUS   CLEARED")
        print(f"  REGION   {out.state_name} [{out.state_code}]")
        print(f"  PAN      {out.pan}")
    else:
        print("  STATUS   WANTED")
        print(f"  REASON   {out.reason}")
    print()


if __name__ == "__main__":
    print()
    print("  LEONIDA ENTRY CONTROL - GSTIN CHECKPOINT")
    print("  " + "-" * 44)
    print()
    for g in DEMO_GSTINS:
        run(g)
