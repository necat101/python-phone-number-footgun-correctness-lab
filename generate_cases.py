#!/usr/bin/env python3
"""
generate_cases.py – build deterministic fake phone-number test cases.

All numbers are fake/synthetic. No real customer phone numbers, no scraped
lists, no carrier data, no SMS/call logs, no PII.
Use clearly fake/reserved-looking examples: NANP 555-0100 style,
non-routable toy country codes, etc. Do NOT include dialable real numbers.
"""
import json
import os

CASES_FILE = "cases.json"

cases = []

def add_case(case_id, category, raw_input,
             normalized_display=None,
             dial_string=None,
             fake_person_id=None,
             fake_account_id=None,
             context_label="contact_number",
             expected_digit_count=None,
             expected_has_extension=False,
             expected_unicode_digits=False,
             expected_length_ok=True,
             expected_parse_ok=True,
             expected_one_person_one_number=True,
             expected_reachability_tested=False,
             case_tags=None,
             notes=""):
    cases.append({
        "case_id": case_id,
        "category": category,
        "raw_input": raw_input,
        "normalized_display": normalized_display or raw_input,
        "dial_string": dial_string,
        "fake_person_id": fake_person_id,
        "fake_account_id": fake_account_id,
        "context_label": context_label,
        "expected_digit_count": expected_digit_count,
        "expected_has_extension": expected_has_extension,
        "expected_unicode_digits": expected_unicode_digits,
        "expected_length_ok": expected_length_ok,
        "expected_parse_ok": expected_parse_ok,
        "expected_one_person_one_number": expected_one_person_one_number,
        "expected_reachability_tested": expected_reachability_tested,
        "case_tags": case_tags or [category],
        "notes": notes,
    })

# Simple / formatted
add_case("p01_simple_nanp", "simple_nanp", "+1 555 0100",
         dial_string="+15550100",
         expected_digit_count=8,
         case_tags=['simple_nanp'])
add_case("p02_domestic_nanp", "formatted_nanp", "(555) 010-0200",
         dial_string="5550100200",
         expected_digit_count=10,
         case_tags=['formatted_nanp'])
add_case("p03_hyphens", "formatted_nanp", "555-010-0300",
         dial_string="5550100300",
         expected_digit_count=10,
         case_tags=['formatted_nanp', 'punctuation'])
add_case("p04_dots", "formatted_nanp", "555.010.0400",
         dial_string="5550100400",
         expected_digit_count=10,
         case_tags=['formatted_nanp', 'punctuation'])
add_case("p05_plus_intl", "plus_international", "+44 20 7946 0000",
         dial_string="+442079460000",
         expected_digit_count=12,
         case_tags=['plus_international'])
add_case("p06_no_plus", "domestic_format", "020 7946 0000",
         dial_string="02079460000",
         expected_digit_count=11,
         case_tags=['domestic_format'])

# Leading zero / trunk prefix
add_case("p07_leading_zero", "leading_zero", "020 7946 0000",
         dial_string="02079460000",
         expected_digit_count=11,
         case_tags=['leading_zero', 'trunk_prefix', 'naive_negative'],
         notes="leading zero must NOT be blindly stripped – trunk prefix caveat")
add_case("p08_italian_zero", "leading_zero", "+39 02 12345678",
         dial_string="+390212345678",
         expected_digit_count=12,
         case_tags=['leading_zero', 'trunk_prefix', 'naive_negative'],
         notes="Italian-style leading zero in national number")

# Short code / vanity / extension
add_case("p09_shortcode", "short_code", "*555",
         dial_string="*555",
         expected_digit_count=3,
         case_tags=['short_code', 'naive_negative'])
add_case("p10_vanity", "vanity_number", "1-800-FLOWERS",
         dial_string="18003569377",
         expected_digit_count=4,
         case_tags=['vanity_number', 'naive_negative'],
         notes="vanity letters – keypad mapping caveat")
add_case("p11_ext_x", "extension", "+1 555 0100 x123",
         dial_string="+15550100",
         expected_has_extension=True,
         expected_digit_count=11,
         case_tags=['extension'])
add_case("p12_ext_ext", "extension", "+1 555 0100 ext. 123",
         dial_string="+15550100",
         expected_has_extension=True,
         expected_digit_count=11,
         case_tags=['extension'])
add_case("p13_ext_rfc", "extension", "+1-555-0100;ext=123",
         dial_string="+15550100",
         expected_has_extension=True,
         expected_digit_count=11,
         case_tags=['extension'])
add_case("p14_pbx", "pbx_internal", "x4321",
         dial_string="4321",
         expected_has_extension=True,
         expected_digit_count=4,
         case_tags=['pbx_internal', 'extension', 'naive_negative'],
         notes="PBX/internal extension-only")

# No number / multiple / shared / recycled
add_case("p15_no_number", "no_number", "",
         expected_parse_ok=False,
         expected_length_ok=False,
         case_tags=['no_number', 'naive_negative'],
         notes="no phone number – must be allowed")
add_case("p16_multi_a", "multiple_numbers", "+1 555 0101",
         fake_person_id="person_16",
         context_label="contact_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['multiple_numbers'])
add_case("p17_multi_b", "multiple_numbers", "+1 555 0102",
         fake_person_id="person_16",
         context_label="contact_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['multiple_numbers'],
         notes="multiple numbers for one fake person")
add_case("p18_shared_a", "shared_number", "+1 555 0200",
         fake_person_id="person_18a",
         context_label="contact_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['shared_number', 'naive_negative'])
add_case("p19_shared_b", "shared_number", "+1 555 0200",
         fake_person_id="person_18b",
         context_label="contact_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['shared_number', 'naive_negative'],
         notes="one number shared by multiple fake people – household/shared line")
add_case("p20_recycled", "recycled_number", "+1 555 0300",
         fake_account_id="acct_old",
         context_label="recovery_number",
         expected_digit_count=8,
         case_tags=['recycled_number', 'login_caveat', 'naive_negative'],
         notes="recycled-number account-recovery caveat")
add_case("p21_number_change_old", "number_change", "+1 555 0400",
         fake_person_id="person_21",
         context_label="account_history",
         expected_digit_count=8,
         case_tags=['number_change'])
add_case("p22_number_change_new", "number_change", "+1 555 0401",
         fake_person_id="person_21",
         context_label="contact_number",
         expected_digit_count=8,
         case_tags=['number_change'],
         notes="number-change event")

# Ported / provider / SMS / call / login / 2FA
add_case("p23_ported", "ported_number", "+1 555 0500",
         expected_digit_count=8,
         case_tags=['ported_number', 'provider_type_caveat', 'region_guess_caveat'],
         notes="ported number – country/region/provider inference is stale")
add_case("p24_voip", "provider_type_caveat", "+1 555 0600",
         expected_digit_count=8,
         expected_reachability_tested=False,
         case_tags=['provider_type_caveat', 'sms_caveat', 'call_caveat', 'naive_negative'],
         notes="VoIP/mobile/landline classification – no local proof – HN: VoIP numbers rejected even when they're someone's real mobile")
add_case("p25_sms", "sms_caveat", "+1 555 0700",
         context_label="sms_target",
         expected_digit_count=8,
         expected_reachability_tested=False,
         case_tags=['sms_caveat'],
         notes="can receive SMS – NOT_TESTED")
add_case("p26_call", "call_caveat", "+1 555 0701",
         context_label="call_target",
         expected_digit_count=8,
         expected_reachability_tested=False,
         case_tags=['call_caveat'],
         notes="can receive calls – NOT_TESTED")
add_case("p27_login", "login_caveat", "+1 555 0800",
         context_label="login_identifier",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['login_caveat', 'naive_negative'],
         notes="phone-number-as-login caveat")
add_case("p28_2fa", "login_caveat", "+1 555 0801",
         context_label="recovery_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['login_caveat', 'naive_negative'],
         notes="phone-number-as-2FA caveat – HN: account lockout when number is lost/recycled")

# Region / length / trunk
add_case("p29_region", "region_guess_caveat", "+44 20 7946 0000",
         expected_digit_count=12,
         case_tags=['region_guess_caveat'],
         notes="country code does NOT prove residence")
add_case("p30_varlen", "variable_length", "+43 1 12345",
         expected_digit_count=8,
         case_tags=['variable_length', 'naive_negative'],
         notes="variable-length national number – HN: Austria")
add_case("p31_ten_digit", "variable_length", "5550101234",
         expected_digit_count=10,
         case_tags=['variable_length', 'naive_negative'],
         notes="fixed-10-digits naive assumption – fails international/variable-length")
add_case("p32_cc_prefix", "trunk_prefix", "+54 9 2982 123456",
         expected_digit_count=13,
         case_tags=['trunk_prefix', 'naive_negative'],
         notes="country-code plus national-prefix – HN: Argentina mobile dialing inserts 15, removes 9")
add_case("p33_trunk", "trunk_prefix", "02982 15 123456",
         expected_digit_count=13,
         case_tags=['trunk_prefix', 'naive_negative'],
         notes="domestic trunk-prefix caveat")

# Unicode digits
add_case("p34_arabic_indic", "unicode_digits", "+١٢٣٤٥٦٧٨٩",
         normalized_display="+123456789",
         dial_string="+123456789",
         expected_digit_count=9,
         expected_unicode_digits=True,
         case_tags=['unicode_digits', 'naive_negative'],
         notes="Arabic-Indic digits U+0661..U+0669")
add_case("p35_fullwidth", "unicode_digits", "＋１２３－４５６－７８９０",
         normalized_display="+123-456-7890",
         dial_string="+1234567890",
         expected_digit_count=10,
         expected_unicode_digits=True,
         case_tags=['unicode_digits', 'naive_negative'],
         notes="fullwidth plus/digits – Unicode normalization caveat")

# Whitespace / punctuation
add_case("p36_ws_trim", "whitespace", "  +1 555 0100  ",
         normalized_display="+1 555 0100",
         dial_string="+15550100",
         expected_digit_count=8,
         case_tags=['whitespace'])
add_case("p37_ws_multi", "whitespace", "+1   555   0100",
         dial_string="+15550100",
         expected_digit_count=8,
         case_tags=['whitespace'],
         notes="repeated internal whitespace")
add_case("p38_punct", "punctuation", "+1 (555) 010-0200",
         dial_string="+15550100200",
         expected_digit_count=11,
         case_tags=['punctuation'])

# Malformed
add_case("p39_empty", "malformed", "",
         expected_parse_ok=False,
         expected_length_ok=False,
         case_tags=['malformed', 'no_number', 'naive_negative'])
add_case("p40_no_digits", "malformed", "abc-def-ghij",
         expected_parse_ok=False,
         case_tags=['malformed', 'naive_negative'])
add_case("p41_double_plus", "malformed", "++1 555 0100",
         expected_parse_ok=False,
         case_tags=['malformed', 'naive_negative'],
         notes="multiple plus signs")
add_case("p42_control", "malformed", "+1 555\n0100",
         expected_parse_ok=False,
         expected_length_ok=False,
         case_tags=['malformed', 'naive_negative'],
         notes="control character / newline")
add_case("p43_too_short", "length_limit", "+1 55",
         expected_digit_count=3,
         expected_length_ok=False,
         case_tags=['length_limit', 'malformed', 'naive_negative'])
add_case("p44_too_long", "length_limit", "+1" + "5"*30,
         expected_length_ok=False,
         case_tags=['length_limit', 'malformed', 'naive_negative'])

# Duplicate / contact label / opt-out / emergency
add_case("p45_dup_a", "duplicate_collision", "+1 555 0900",
         fake_person_id="person_45a",
         context_label="contact_number",
         expected_digit_count=8,
         case_tags=['duplicate_collision'])
add_case("p46_dup_b", "duplicate_collision", "+1 555 0900",
         fake_person_id="person_45b",
         context_label="contact_number",
         expected_digit_count=8,
         case_tags=['duplicate_collision'],
         notes="duplicate normalized display – phone numbers are NOT unique person IDs")
add_case("p47_contact_label", "contact_label_caveat", "+1 555 1000",
         context_label="contact_number",
         expected_digit_count=8,
         case_tags=['contact_label_caveat'],
         notes="contact-book label separate from dial string")
add_case("p48_no_outbound", "contact_label_caveat", "+1 555 1001",
         context_label="contact_number",
         expected_digit_count=8,
         case_tags=['contact_label_caveat'],
         notes="opt-out/no-outbound-call flag caveat – HN thread")
add_case("p49_emergency", "emergency_caveat", "911",
         dial_string="911",
         expected_digit_count=3,
         expected_length_ok=True,
         case_tags=['emergency_caveat', 'short_code', 'safety_caveat'],
         notes="fake emergency-looking number – must NEVER be dialed – synthetic toy only")

# More edge cases
add_case("p50_nonnanp", "plus_international", "+33 1 23 45 67 89",
         dial_string="+33123456789",
         expected_digit_count=11,
         case_tags=['plus_international', 'naive_negative'],
         notes="non-NANP – naive 10-digit US validator fails")
add_case("p51_no_cc", "domestic_format", "020 7946 0000",
         dial_string="02079460000",
         expected_digit_count=11,
         case_tags=['domestic_format', 'leading_zero'])
add_case("p52_vanity2", "vanity_number", "1-800-PAINTER",
         expected_digit_count=4,
         case_tags=['vanity_number', 'naive_negative'])
add_case("p53_ext_long", "extension", "+1 555 0100 ext 98765",
         expected_has_extension=True,
         expected_digit_count=13,
         case_tags=['extension'])
add_case("p54_shared3", "shared_number", "+1 555 0200",
         fake_person_id="person_54",
         context_label="contact_number",
         expected_digit_count=8,
         expected_one_person_one_number=False,
         case_tags=['shared_number', 'duplicate_collision', 'naive_negative'],
         notes="third fake person sharing +1 555 0200")
add_case("p55_no_number2", "no_number", "",
         expected_parse_ok=False,
         expected_length_ok=False,
         case_tags=['no_number', 'naive_negative'],
         notes="no-phone-number case – must be allowed – HN: Signal/WhatsApp/Telegram criticized for requiring phone numbers")

print(f"Generated {len(cases)} cases")
os.makedirs("cases_out", exist_ok=True)
with open(CASES_FILE, "w") as f:
    json.dump(cases, f, indent=2)
print(f"Wrote {CASES_FILE}")
