"""Local test cases for the GSTIN validator. Run: python test_gstin.py"""

from main import Input, main

CASES = [
    # (label, input, expect_valid, expect_state, expect_pan)
    ("Valid GSTIN",      "27AAPFU0939F1ZV",  True,  "27", "AAPFU0939F"),
    ("Wrong checksum",   "27AAPFU0939F1ZA",  False, "27", "AAPFU0939F"),
    ("Too short",        "27AAPFU0939F1Z",   False, "",   ""),
    ("Lowercase input",  "27aapfu0939f1zv",  True,  "27", "AAPFU0939F"),
    ("Bad format",       "2XAAPFU0939F1ZV",  False, "",   ""),
    ("Empty input",      "",                 False, "",   ""),
    ("Whitespace pad",   "  27AAPFU0939F1ZV  ", True, "27", "AAPFU0939F"),
    ("Invalid state 00", "00AAPFU0939F1ZN",  False, "00", "AAPFU0939F"),
]

passed = failed = 0
for label, value, exp_valid, exp_state, exp_pan in CASES:
    out = main(Input(gstin=value))
    ok = (out.is_valid == exp_valid
          and out.state_code == exp_state
          and out.pan == exp_pan)
    print(f"{'PASS' if ok else 'FAIL'} | {label:<16} | {value!r:<24} "
          f"| valid={out.is_valid} state={out.state_code or '-'} "
          f"pan={out.pan or '-'} | {out.reason or 'OK'}")
    passed += ok
    failed += not ok

print(f"\n{passed} passed, {failed} failed")
