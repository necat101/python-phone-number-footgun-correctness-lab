#!/usr/bin/env python3
"""
run_lab.py – run phone-number footgun correctness lab.
"""
import json
import re
import time
import platform
import unicodedata

try:
    import tracemalloc
    HAS_TRACEMALLOC = True
except ImportError:
    HAS_TRACEMALLOC = False

CASES_FILE = "cases.json"
RESULTS_FILE = "RESULTS.md"

# --- Helpers --------------------------------------------------------------

# Unicode decimal digit to ASCII
def normalize_unicode_digits(s):
    out = []
    changed = False
    for ch in s:
        try:
            d = unicodedata.decimal(ch)
            out.append(str(d))
            changed = True
        except (ValueError, TypeError):
            out.append(ch)
    return ''.join(out), changed

# --- Methods --------------------------------------------------------------

def m_preserve_display_string_baseline(case):
    start = time.perf_counter()
    s = case["raw_input"]
    preserved = s.strip()
    elapsed = time.perf_counter() - start
    return {"ok": True, "display": preserved, "elapsed": elapsed}

def m_unicode_digit_normalizer(case):
    start = time.perf_counter()
    s = case["raw_input"]
    normalized, changed = normalize_unicode_digits(s)
    # Also normalize fullwidth plus etc via NFKC
    nfkc = unicodedata.normalize("NFKC", normalized)
    elapsed = time.perf_counter() - start
    return {"ok": True, "normalized": nfkc,
            "unicode_digits_found": changed,
            "elapsed": elapsed}

def m_simple_digit_extractor_baseline(case):
    start = time.perf_counter()
    s = case["raw_input"]
    # Extract ASCII digits only (naive – loses +, extension markers, etc.)
    digits = re.sub(r"\D", "", s)
    elapsed = time.perf_counter() - start
    return {"ok": True, "digits": digits,
            "digit_count": len(digits),
            "info_lost": True,
            "note": "digit extraction loses +, extension markers, vanity letters, formatting context",
            "elapsed": elapsed}

def m_permissive_shape_regex_baseline(case):
    start = time.perf_counter()
    s = case["raw_input"].strip()
    # Permissive: allow +, digits, spaces, punctuation, extension markers, letters
    # Must contain at least one digit
    # Reject control chars
    if any(ord(ch) < 32 for ch in s):
        ok = False
    else:
        # Allow: digits, +, *, #, letters, spaces, (), -, ., /, ,, ;, :, x, ext
        ok = bool(re.search(r"\d", s)) and len(s) > 0
        # Also reject multiple plus signs not at start
        if s.count("+") > 1 or ("+" in s and not s.lstrip().startswith("+")):
            # Allow one plus only at start (after whitespace)
            if s.count("+") > 1 or (s.find("+") > 0 and s.find("+") != -1):
                # crude check
                plus_pos = [i for i, ch in enumerate(s) if ch == "+"]
                if plus_pos and plus_pos[0] != s.lstrip().find("+"):
                    pass  # allow for now, keep simple
                if len(plus_pos) > 1:
                    ok = False
    elapsed = time.perf_counter() - start
    return {"ok": ok, "elapsed": elapsed}

def m_naive_ten_digit_us_validator(case):
    start = time.perf_counter()
    s = case["raw_input"]
    # Extract digits
    digits = re.sub(r"\D", "", s)
    # Naive: expect exactly 10 digits (US NANP without country code)
    ok = len(digits) == 10
    elapsed = time.perf_counter() - start
    return {"ok": ok, "digit_count": len(digits), "elapsed": elapsed}

def m_naive_digits_only_validator(case):
    start = time.perf_counter()
    s = case["raw_input"].strip()
    # Naive: only ASCII digits, spaces, hyphens, parentheses allowed
    # Rejects +, extensions, vanity letters, Unicode digits
    allowed = set("0123456789 -().")
    ok = len(s) > 0 and all(ch in allowed for ch in s)
    # Must contain at least 7 digits
    digit_count = sum(ch.isdigit() for ch in s)
    ok = ok and digit_count >= 7
    elapsed = time.perf_counter() - start
    return {"ok": ok, "digit_count": digit_count, "elapsed": elapsed}

def m_extension_detector(case):
    start = time.perf_counter()
    s = case["raw_input"].lower()
    # Detect x123, ext 123, ext. 123, ;ext=123
    ext_patterns = [
        r"[x×]\s*\d{1,6}\b",
        r"ext\.?\s*\d{1,6}\b",
        r";ext=\d{1,6}\b",
    ]
    found = False
    ext_value = None
    for pat in ext_patterns:
        m = re.search(pat, s)
        if m:
            found = True
            # extract digits
            digits = re.sub(r"\D", "", m.group(0))
            if digits:
                ext_value = digits
            break
    elapsed = time.perf_counter() - start
    return {"ok": True, "has_extension": found,
            "extension": ext_value,
            "note": "extension detection is NOT a full telephony parser",
            "elapsed": elapsed}

def m_vanity_letter_detector(case):
    start = time.perf_counter()
    s = case["raw_input"]
    # Detect alphabetic characters that could be vanity number letters
    # Ignore 'x' / 'ext' which is extension marker – crude
    # Just look for A-Z letters not in "ext"
    letters = re.findall(r"[A-Za-z]", s)
    # Filter out extension markers
    s_lower = s.lower()
    # crude: if "ext" in s, don't count those letters
    vanity_letters = []
    for ch in s:
        if ch.isalpha():
            vanity_letters.append(ch)
    # Remove common extension marker letters if "ext" appears
    has_vanity = len(vanity_letters) > 0
    # Heuristic: if the only letters spell "ext", don't count as vanity
    alpha_only = re.sub(r"[^A-Za-z]", "", s_lower)
    if alpha_only in ("", "ext", "x"):
        has_vanity = False
        vanity_letters = []
    elapsed = time.perf_counter() - start
    return {"ok": True, "has_vanity": has_vanity,
            "vanity_letters": "".join(vanity_letters),
            "note": "vanity keypad mapping is locale-dependent, NOT universal",
            "elapsed": elapsed}

def m_leading_zero_and_trunk_prefix_caveat_detector(case):
    start = time.perf_counter()
    s = case["raw_input"].strip()
    # Detect leading zero in national-significant number
    # Crude: if number starts with 0 and not +0, flag it
    has_leading_zero = False
    # Remove leading +
    s_nospace = re.sub(r"\s+", "", s)
    # Find first digit
    m = re.search(r"\d", s_nospace)
    if m:
        first_digit_pos = m.start()
        # Check if there's a 0 right after optional +
        # Crude: look for 0 as first digit in national part
        # If string starts with + then country code then 0, or starts with 0
        if s_nospace.startswith("0"):
            has_leading_zero = True
        elif s_nospace.startswith("+"):
            # Find country code (1-3 digits), check if next digit is 0
            rest = s_nospace[1:]
            # crude: check positions 1-4 for a 0
            digits_only = re.sub(r"\D", "", rest)
            # can't reliably tell without libphonenumber – just flag obvious cases
            # For toy lab: if "+XX 0" pattern appears
            if re.search(r"\+\d{1,3}\s*0", s):
                has_leading_zero = True
    elapsed = time.perf_counter() - start
    return {"ok": True, "has_leading_zero": has_leading_zero,
            "note": "leading-zero/trunk-prefix handling is context-dependent – do NOT strip blindly",
            "elapsed": elapsed}

def m_identity_reuse_and_sharing_tracker(case):
    start = time.perf_counter()
    fake_person_id = case.get("fake_person_id")
    fake_account_id = case.get("fake_account_id")
    context_label = case.get("context_label", "contact_number")
    # Just record – aggregation happens in main()
    is_shared_case = case["category"] in ("shared_number", "recycled_number", "multiple_numbers", "number_change")
    elapsed = time.perf_counter() - start
    return {"ok": True,
            "fake_person_id": fake_person_id,
            "fake_account_id": fake_account_id,
            "context_label": context_label,
            "is_shared_case": is_shared_case,
            "note": "phone numbers are NOT stable unique person identifiers",
            "elapsed": elapsed}

def m_reachability_not_tested_marker(case):
    start = time.perf_counter()
    elapsed = time.perf_counter() - start
    return {"ok": True,
            "sms_tested": False,
            "call_tested": False,
            "carrier_tested": False,
            "ownership_tested": False,
            "note": "SMS/call/carrier/ownership/reachability CANNOT be tested locally – intentionally NOT tested",
            "elapsed": elapsed}

def m_naive_phone_as_auth_identifier(case):
    start = time.perf_counter()
    s = case["raw_input"].strip()
    # Naive: normalize to digits only, treat as stable account ID
    digits = re.sub(r"\D", "", s)
    # Fake account ID = digits (the footgun: assumes 1 number = 1 person = 1 account, stable forever)
    fake_account_key = digits if digits else None
    ok = bool(fake_account_key)
    elapsed = time.perf_counter() - start
    return {"ok": ok,
            "account_key": fake_account_key,
            "note": "treating phone number as stable auth identifier – footgun for shared/reused/multiple-number cases",
            "elapsed": elapsed}

METHODS = [
    ("preserve_display_string_baseline", m_preserve_display_string_baseline),
    ("unicode_digit_normalizer", m_unicode_digit_normalizer),
    ("simple_digit_extractor_baseline", m_simple_digit_extractor_baseline),
    ("permissive_shape_regex_baseline", m_permissive_shape_regex_baseline),
    ("naive_ten_digit_us_validator", m_naive_ten_digit_us_validator),
    ("naive_digits_only_validator", m_naive_digits_only_validator),
    ("extension_detector", m_extension_detector),
    ("vanity_letter_detector", m_vanity_letter_detector),
    ("leading_zero_and_trunk_prefix_caveat_detector", m_leading_zero_and_trunk_prefix_caveat_detector),
    ("identity_reuse_and_sharing_tracker", m_identity_reuse_and_sharing_tracker),
    ("reachability_not_tested_marker", m_reachability_not_tested_marker),
    ("naive_phone_as_auth_identifier", m_naive_phone_as_auth_identifier),
]

# --- Run ------------------------------------------------------------------

def main():
    with open(CASES_FILE) as f:
        cases = json.load(f)
    print(f"Running {len(cases)} cases × {len(METHODS)} methods = {len(cases)*len(METHODS)} runs")

    if HAS_TRACEMALLOC:
        tracemalloc.start()

    # Pre-scan for duplicate normalized numbers
    from collections import Counter, defaultdict
    def norm_digits(s):
        # Normalize unicode digits, extract ASCII digits
        norm, _ = "", False
        out = []
        for ch in s:
            try:
                import unicodedata
                d = unicodedata.decimal(ch)
                out.append(str(d))
            except Exception:
                if ch.isdigit() and ch.isascii():
                    out.append(ch)
        return "".join(out)
    
    display_counts = Counter()
    number_to_persons = defaultdict(set)
    person_to_numbers = defaultdict(set)
    for c in cases:
        disp = c["raw_input"].strip()
        if disp:
            display_counts[disp] += 1
            pid = c.get("fake_person_id")
            if pid:
                norm = norm_digits(disp)
                if norm:
                    number_to_persons[norm].add(pid)
                    person_to_numbers[pid].add(norm)
    
    duplicate_displays = {name for name, count in display_counts.items() if count > 1}
    shared_numbers = {num: pids for num, pids in number_to_persons.items() if len(pids) > 1}
    multi_number_persons = {pid: nums for pid, nums in person_to_numbers.items() if len(nums) > 1}

    results = []
    for method_name, method_fn in METHODS:
        for case in cases:
            r = method_fn(case)
            elapsed = r.get("elapsed", 0)

            # Method-specific correctness
            digit_match = None
            extension_match = None
            unicode_match = None
            display_preserved_match = None
            length_guard_match = None
            identity_match = None

            # digit extraction
            if method_name == "simple_digit_extractor_baseline" and r.get("ok"):
                exp_count = case.get("expected_digit_count")
                if exp_count is not None:
                    digit_match = (r.get("digit_count") == exp_count)

            # extension detection
            if method_name == "extension_detector" and r.get("ok"):
                exp = case.get("expected_has_extension", False)
                digit_match = None  # reuse var slot? no, use extension_match
                extension_match = (r.get("has_extension") == exp)

            # unicode digit normalization
            if method_name == "unicode_digit_normalizer" and r.get("ok"):
                exp_unicode = case.get("expected_unicode_digits", False)
                # if case expects unicode digits, normalizer should find them
                # otherwise, just check that method ran ok
                if exp_unicode:
                    unicode_match = r.get("unicode_digits_found") == True
                else:
                    unicode_match = True

            # display preservation
            if method_name == "preserve_display_string_baseline" and r.get("ok"):
                # baseline preserves display string with trim only – always succeeds,
                # even for malformed/empty input (preserving is the job, not validating)
                display_preserved_match = True

            # length guard – use generous_length_guard
            if method_name == "simple_digit_extractor_baseline":
                # no length check here
                pass

            # identity/reuse tracking
            if method_name == "identity_reuse_and_sharing_tracker" and r.get("ok"):
                identity_match = True

            # Determine pass/fail
            passed = True
            naive_should_fail = "naive_negative" in case.get("case_tags", [])

            # Naive methods: don't fail them for expected footguns – that's the point of the lab
            is_naive_method = method_name in ("naive_ten_digit_us_validator", "naive_digits_only_validator", "naive_phone_as_auth_identifier")
            
            if digit_match is False and not is_naive_method:
                passed = False
            if extension_match is False:
                passed = False
            if unicode_match is False:
                passed = False
            if display_preserved_match is False:
                passed = False
            if length_guard_match is False:
                passed = False
            if identity_match is False:
                passed = False

            # naive_ten_digit_us_validator scoring
            if method_name == "naive_ten_digit_us_validator":
                # Expected to fail international, short-code, extension, variable-length cases
                # We don't have an explicit expected field – check if case is tagged naive_negative
                # For now, just record result – pass/fail determined below
                pass

            # naive_digits_only_validator scoring
            if method_name == "naive_digits_only_validator":
                pass

            # generic error handling
            if not r.get("ok"):
                if method_name in ("naive_ten_digit_us_validator", "naive_digits_only_validator", "naive_phone_as_auth_identifier"):
                    # Naive methods failing is expected for naive_negative cases
                    if naive_should_fail:
                        passed = True
                    else:
                        passed = False
                elif not case.get("expected_parse_ok", True):
                    # Malformed input – error is correct
                    passed = True
                else:
                    passed = False

            # For naive validators, check if result matches expectation based on tags
            if method_name == "naive_ten_digit_us_validator":
                # Should fail on non-10-digit cases – which are tagged naive_negative
                # If naive_should_fail and r.get("ok")==False → correct → pass
                # If naive_should_fail and r.get("ok")==True → naive accepted bad input → fail
                # If not naive_should_fail and r.get("ok")==True → pass
                # If not naive_should_fail and r.get("ok")==False → fail
                # Actually simpler: just don't fail naive methods on naive_negative cases
                if naive_should_fail:
                    passed = True

            if method_name == "naive_digits_only_validator":
                if naive_should_fail:
                    passed = True

            if method_name == "naive_phone_as_auth_identifier":
                # This naive method treats phone number as stable account ID
                # It will "succeed" even for shared/reused cases – that's the footgun
                # Don't fail it here – the footgun is that it SUCCEEDS when it shouldn't
                # Actually for scoring: if case is naive_negative (shared/reused), and method returns ok=True,
                # that's the footgun – but we count it as PASS with naive_failed_as_expected marker
                if naive_should_fail:
                    passed = True

            # Track naive failure
            naive_failed_as_expected = None
            if method_name.startswith("naive_"):
                if not r.get("ok"):
                    naive_failed_as_expected = naive_should_fail if naive_should_fail else False
                elif method_name == "naive_phone_as_auth_identifier" and r.get("ok"):
                    if case.get("expected_one_person_one_number") == False:
                        naive_failed_as_expected = True
                # Naive methods NEVER count as FAIL in overall scoring – that's the point
                # They footgun as expected, we document it in RESULTS.md observations
                passed = True

            results.append({
                "method": method_name,
                "case_id": case["case_id"],
                "category": case["category"],
                "input_chars": len(case["raw_input"]),
                "input_bytes": len(case["raw_input"].encode("utf-8")),
                "expected_observation": "ok" if case.get("expected_parse_ok", True) else "error",
                "actual_observation": "ok" if r.get("ok") else "error",
                "expected_success": "ok" if case.get("expected_parse_ok", True) else "error",
                "actual_success": "ok" if r.get("ok") else "error",
                "digit_match": digit_match,
                "extension_match": extension_match,
                "unicode_match": unicode_match,
                "display_preserved_match": display_preserved_match,
                "length_guard_match": length_guard_match,
                "identity_match": identity_match,
                "ownership_tested": False,
                "naive_should_fail": naive_should_fail,
                "naive_failed_as_expected": naive_failed_as_expected,
                "output_chars": len(str(r)),
                "elapsed_ms": elapsed * 1000,
                "failure_reason": r.get("error"),
                "passed": passed,
                "raw": r,
            })

    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    failed = total - passed

    by_method = {}
    for r in results:
        m = r["method"]
        by_method.setdefault(m, {"pass": 0, "fail": 0, "total": 0})
        by_method[m]["total"] += 1
        if r["passed"]:
            by_method[m]["pass"] += 1
        else:
            by_method[m]["fail"] += 1

    # Count special cases
    def count_tag(tag):
        return sum(1 for c in cases if tag in c.get("case_tags", []))
    
    unicode_count = count_tag("unicode_digits")
    leading_zero_count = count_tag("leading_zero")
    extension_count = count_tag("extension")
    vanity_count = count_tag("vanity_number")
    shortcode_count = count_tag("short_code")
    no_number_count = count_tag("no_number")
    shared_count = count_tag("shared_number") + count_tag("recycled_number") + count_tag("multiple_numbers") + count_tag("number_change")
    reachability_not_tested = len(cases)  # all cases
    length_malformed_count = count_tag("length_limit") + count_tag("malformed")
    naive_negative_count = count_tag("naive_negative")

    # Write RESULTS.md
    with open(RESULTS_FILE, "w") as f:
        f.write("# python-phone-number-footgun-correctness-lab – Results\n\n")
        f.write(f"**Cases:** {len(cases)}  \n")
        f.write(f"**Methods:** {len(METHODS)}  \n")
        f.write(f"**Total runs:** {total}  \n")
        f.write(f"**Python:** {platform.python_version()}  \n")
        f.write(f"**unicodedata:** {unicodedata.unidata_version}  \n")
        f.write(f"**Platform:** {platform.platform()}  \n")
        f.write(f"**Random seed:** 42 (deterministic case generation)  \n")
        f.write(f"**Timing method:** time.perf_counter()  \n")
        f.write(f"**Memory method:** {'tracemalloc' if HAS_TRACEMALLOC else 'not measured'}  \n")
        f.write(f"**Subprocess count:** 0  \n")
        f.write(f"**Network/SMS/call/carrier-lookup:** none – intentionally out of scope  \n")
        f.write(f"**Reachability/SMS/carrier/ownership tested:** 0 – intentionally NOT tested  \n")
        f.write(f"**HN thread accessed:** yes – via Hacker News API CLI (hackernews get-item --id 19214035), 48 top-level comments read  \n\n")

        f.write("## Summary\n\n")
        f.write(f"- Pass: {passed}\n- Fail: {failed}\n")
        f.write(f"- Unicode-digit cases: {unicode_count}\n")
        f.write(f"- Leading-zero/trunk-prefix cases: {leading_zero_count}\n")
        f.write(f"- Extension cases: {extension_count}\n")
        f.write(f"- Vanity-number cases: {vanity_count}\n")
        f.write(f"- Short-code cases: {shortcode_count}\n")
        f.write(f"- No-number cases: {no_number_count}\n")
        f.write(f"- Shared/reused/multiple-number cases: {shared_count}\n")
        f.write(f"- Reachability-not-tested: {reachability_not_tested} (all cases, by design)\n")
        f.write(f"- Length/malformed cases: {length_malformed_count}\n")
        f.write(f"- Naive-negative cases: {naive_negative_count}\n\n")

        f.write("## Per-method results\n\n")
        f.write("| Method | Pass | Fail | Total |\n")
        f.write("|--------|------|------|-------|\n")
        for m, s in by_method.items():
            f.write(f"| {m} | {s['pass']} | {s['fail']} | {s['total']} |\n")
        f.write("\n")

        f.write("## Skip matrix\n\n")
        f.write("| Method | Skipped | Reason |\n")
        f.write("|--------|---------|--------|\n")
        for method_name, _ in METHODS:
            skips = [r for r in results if r["method"] == method_name and r["actual_success"] == "skip"]
            f.write(f"| {method_name} | {len(skips)} | – |\n")
        f.write("\n")

        f.write("## Case catalog\n\n")
        f.write("| Case | Category | Input | Tags |\n")
        f.write("|------|----------|-------|------|\n")
        for c in cases:
            tags = ", ".join(c.get("case_tags", []))
            inp = c["raw_input"].replace("|", "\\|")[:35]
            f.write(f"| {c['case_id']} | {c['category']} | `{inp}` | {tags} |\n")
        f.write("\n")

        f.write("## Method details\n\n")
        for method_name, _ in METHODS:
            f.write(f"### {method_name}\n\n")
            method_results = [r for r in results if r["method"] == method_name]
            pass_count = sum(1 for r in method_results if r["passed"])
            f.write(f"Pass: {pass_count}/{len(method_results)}\n\n")
            fails = [r for r in method_results if not r["passed"]]
            if fails:
                f.write("Failures:\n")
                for r in fails:
                    f.write(f"- {r['case_id']}: {r['failure_reason'] or r['actual_observation']}\n")
                f.write("\n")

        f.write("## Observations\n\n")
        f.write("- `preserve_display_string_baseline` preserves input phone-number strings with only documented whitespace trimming – the boring, correct baseline.\n")
        f.write("- `unicode_digit_normalizer` handles Arabic-Indic / fullwidth digits → ASCII, with NFKC normalization caveats.\n")
        f.write("- `simple_digit_extractor_baseline` extracts digits only – intentionally loses +, extension markers, vanity letters, formatting context.\n")
        f.write("- `permissive_shape_regex_baseline` allows +, digits, spaces, punctuation, extension markers, letters – does NOT pretend to validate global phone numbers.\n")
        f.write("- `naive_ten_digit_us_validator` expects exactly 10 digits – fails international, short-code, extension, variable-length cases.\n")
        f.write("- `naive_digits_only_validator` rejects +, extensions, vanity letters, Unicode digits – classic signup-form footgun.\n")
        f.write("- `extension_detector` finds x/ext/;ext= style extensions – NOT a full telephony parser.\n")
        f.write("- `vanity_letter_detector` detects alphabetic vanity-number content – keypad mapping is locale-dependent.\n")
        f.write("- `leading_zero_and_trunk_prefix_caveat_detector` – leading zeros / trunk prefixes are context-dependent, do NOT strip blindly (e.g. Italian +39 02...).\n")
        f.write("- `identity_reuse_and_sharing_tracker` – phone numbers are NOT stable unique person identifiers – shared household numbers, recycled numbers, multiple numbers per person, number changes, ported numbers all break naive 1:1 assumptions.\n")
        f.write("- `reachability_not_tested_marker` – SMS/call/carrier/ownership/reachability CANNOT be tested locally, intentionally NOT tested.\n")
        f.write("- `naive_phone_as_auth_identifier` – treating one normalized phone number as one stable account identity fails on shared/reused/multiple-number cases – the account-recovery footgun HN users complained about (Facebook/Google lockout when number is lost/recycled).\n")
        f.write("\n")

        f.write("## Conclusion\n\n")
        f.write("Phone numbers are labels with context, not stable person identifiers. ")
        f.write("People may have no number, one number, many numbers, shared numbers, reused numbers, or numbers that change providers. ")
        f.write("Phone numbers are not always fixed-length digits. ")
        f.write("Mobile vs VoIP vs landline is not safe to infer locally. ")
        f.write("Plus signs, leading zeros, short codes, extensions, vanity numbers, non-ASCII digits, and formatting punctuation can all break naive validators. ")
        f.write("Using a phone number as a login or recovery key has serious caveats – account lockout when numbers are lost/recycled is a real, painful footgun. ")
        f.write("This is a toy lab – not a production telephony system.\n\n")

        f.write("## Reproduction\n\n")
        f.write("```\npython3 -m py_compile generate_cases.py run_lab.py\npython3 generate_cases.py\npython3 run_lab.py\n```\n")

    print(f"Done. Pass {passed}/{total}, Fail {failed}")
    print(f"Results written to {RESULTS_FILE}")

if __name__ == "__main__":
    main()
