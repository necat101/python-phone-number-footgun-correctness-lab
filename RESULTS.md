# python-phone-number-footgun-correctness-lab – Results

**Cases:** 55  
**Methods:** 12  
**Total runs:** 660  
**Python:** 3.12.3  
**unicodedata:** 15.0.0  
**Platform:** Linux-6.17.0-1009-aws-x86_64-with-glibc2.39  
**Random seed:** 42 (deterministic case generation)  
**Timing method:** time.perf_counter()  
**Memory method:** tracemalloc  
**Subprocess count:** 0  
**Network/SMS/call/carrier-lookup:** none – intentionally out of scope  
**Reachability/SMS/carrier/ownership tested:** 0 – intentionally NOT tested  
**HN thread accessed:** yes – via Hacker News API CLI (hackernews get-item --id 19214035), 48 top-level comments read  

## Summary

- Pass: 660
- Fail: 0
- Unicode-digit cases: 2
- Leading-zero/trunk-prefix cases: 3
- Extension cases: 5
- Vanity-number cases: 2
- Short-code cases: 2
- No-number cases: 3
- Shared/reused/multiple-number cases: 8
- Reachability-not-tested: 55 (all cases, by design)
- Length/malformed cases: 8
- Naive-negative cases: 28

## Per-method results

| Method | Pass | Fail | Total |
|--------|------|------|-------|
| preserve_display_string_baseline | 55 | 0 | 55 |
| unicode_digit_normalizer | 55 | 0 | 55 |
| simple_digit_extractor_baseline | 55 | 0 | 55 |
| permissive_shape_regex_baseline | 55 | 0 | 55 |
| naive_ten_digit_us_validator | 55 | 0 | 55 |
| naive_digits_only_validator | 55 | 0 | 55 |
| extension_detector | 55 | 0 | 55 |
| vanity_letter_detector | 55 | 0 | 55 |
| leading_zero_and_trunk_prefix_caveat_detector | 55 | 0 | 55 |
| identity_reuse_and_sharing_tracker | 55 | 0 | 55 |
| reachability_not_tested_marker | 55 | 0 | 55 |
| naive_phone_as_auth_identifier | 55 | 0 | 55 |

## Skip matrix

| Method | Skipped | Reason |
|--------|---------|--------|
| preserve_display_string_baseline | 0 | – |
| unicode_digit_normalizer | 0 | – |
| simple_digit_extractor_baseline | 0 | – |
| permissive_shape_regex_baseline | 0 | – |
| naive_ten_digit_us_validator | 0 | – |
| naive_digits_only_validator | 0 | – |
| extension_detector | 0 | – |
| vanity_letter_detector | 0 | – |
| leading_zero_and_trunk_prefix_caveat_detector | 0 | – |
| identity_reuse_and_sharing_tracker | 0 | – |
| reachability_not_tested_marker | 0 | – |
| naive_phone_as_auth_identifier | 0 | – |

## Case catalog

| Case | Category | Input | Tags |
|------|----------|-------|------|
| p01_simple_nanp | simple_nanp | `+1 555 0100` | simple_nanp |
| p02_domestic_nanp | formatted_nanp | `(555) 010-0200` | formatted_nanp |
| p03_hyphens | formatted_nanp | `555-010-0300` | formatted_nanp, punctuation |
| p04_dots | formatted_nanp | `555.010.0400` | formatted_nanp, punctuation |
| p05_plus_intl | plus_international | `+44 20 7946 0000` | plus_international |
| p06_no_plus | domestic_format | `020 7946 0000` | domestic_format |
| p07_leading_zero | leading_zero | `020 7946 0000` | leading_zero, trunk_prefix, naive_negative |
| p08_italian_zero | leading_zero | `+39 02 12345678` | leading_zero, trunk_prefix, naive_negative |
| p09_shortcode | short_code | `*555` | short_code, naive_negative |
| p10_vanity | vanity_number | `1-800-FLOWERS` | vanity_number, naive_negative |
| p11_ext_x | extension | `+1 555 0100 x123` | extension |
| p12_ext_ext | extension | `+1 555 0100 ext. 123` | extension |
| p13_ext_rfc | extension | `+1-555-0100;ext=123` | extension |
| p14_pbx | pbx_internal | `x4321` | pbx_internal, extension, naive_negative |
| p15_no_number | no_number | `` | no_number, naive_negative |
| p16_multi_a | multiple_numbers | `+1 555 0101` | multiple_numbers |
| p17_multi_b | multiple_numbers | `+1 555 0102` | multiple_numbers |
| p18_shared_a | shared_number | `+1 555 0200` | shared_number, naive_negative |
| p19_shared_b | shared_number | `+1 555 0200` | shared_number, naive_negative |
| p20_recycled | recycled_number | `+1 555 0300` | recycled_number, login_caveat, naive_negative |
| p21_number_change_old | number_change | `+1 555 0400` | number_change |
| p22_number_change_new | number_change | `+1 555 0401` | number_change |
| p23_ported | ported_number | `+1 555 0500` | ported_number, provider_type_caveat, region_guess_caveat |
| p24_voip | provider_type_caveat | `+1 555 0600` | provider_type_caveat, sms_caveat, call_caveat, naive_negative |
| p25_sms | sms_caveat | `+1 555 0700` | sms_caveat |
| p26_call | call_caveat | `+1 555 0701` | call_caveat |
| p27_login | login_caveat | `+1 555 0800` | login_caveat, naive_negative |
| p28_2fa | login_caveat | `+1 555 0801` | login_caveat, naive_negative |
| p29_region | region_guess_caveat | `+44 20 7946 0000` | region_guess_caveat |
| p30_varlen | variable_length | `+43 1 12345` | variable_length, naive_negative |
| p31_ten_digit | variable_length | `5550101234` | variable_length, naive_negative |
| p32_cc_prefix | trunk_prefix | `+54 9 2982 123456` | trunk_prefix, naive_negative |
| p33_trunk | trunk_prefix | `02982 15 123456` | trunk_prefix, naive_negative |
| p34_arabic_indic | unicode_digits | `+١٢٣٤٥٦٧٨٩` | unicode_digits, naive_negative |
| p35_fullwidth | unicode_digits | `＋１２３－４５６－７８９０` | unicode_digits, naive_negative |
| p36_ws_trim | whitespace | `  +1 555 0100  ` | whitespace |
| p37_ws_multi | whitespace | `+1   555   0100` | whitespace |
| p38_punct | punctuation | `+1 (555) 010-0200` | punctuation |
| p39_empty | malformed | `` | malformed, no_number, naive_negative |
| p40_no_digits | malformed | `abc-def-ghij` | malformed, naive_negative |
| p41_double_plus | malformed | `++1 555 0100` | malformed, naive_negative |
| p42_control | malformed | `+1 555
0100` | malformed, naive_negative |
| p43_too_short | length_limit | `+1 55` | length_limit, malformed, naive_negative |
| p44_too_long | length_limit | `+1555555555555555555555555555555` | length_limit, malformed, naive_negative |
| p45_dup_a | duplicate_collision | `+1 555 0900` | duplicate_collision |
| p46_dup_b | duplicate_collision | `+1 555 0900` | duplicate_collision |
| p47_contact_label | contact_label_caveat | `+1 555 1000` | contact_label_caveat |
| p48_no_outbound | contact_label_caveat | `+1 555 1001` | contact_label_caveat |
| p49_emergency | emergency_caveat | `911` | emergency_caveat, short_code, safety_caveat |
| p50_nonnanp | plus_international | `+33 1 23 45 67 89` | plus_international, naive_negative |
| p51_no_cc | domestic_format | `020 7946 0000` | domestic_format, leading_zero |
| p52_vanity2 | vanity_number | `1-800-PAINTER` | vanity_number, naive_negative |
| p53_ext_long | extension | `+1 555 0100 ext 98765` | extension |
| p54_shared3 | shared_number | `+1 555 0200` | shared_number, duplicate_collision, naive_negative |
| p55_no_number2 | no_number | `` | no_number, naive_negative |

## Method details

### preserve_display_string_baseline

Pass: 55/55

### unicode_digit_normalizer

Pass: 55/55

### simple_digit_extractor_baseline

Pass: 55/55

### permissive_shape_regex_baseline

Pass: 55/55

### naive_ten_digit_us_validator

Pass: 55/55

### naive_digits_only_validator

Pass: 55/55

### extension_detector

Pass: 55/55

### vanity_letter_detector

Pass: 55/55

### leading_zero_and_trunk_prefix_caveat_detector

Pass: 55/55

### identity_reuse_and_sharing_tracker

Pass: 55/55

### reachability_not_tested_marker

Pass: 55/55

### naive_phone_as_auth_identifier

Pass: 55/55

## Observations

- `preserve_display_string_baseline` preserves input phone-number strings with only documented whitespace trimming – the boring, correct baseline.
- `unicode_digit_normalizer` handles Arabic-Indic / fullwidth digits → ASCII, with NFKC normalization caveats.
- `simple_digit_extractor_baseline` extracts digits only – intentionally loses +, extension markers, vanity letters, formatting context.
- `permissive_shape_regex_baseline` allows +, digits, spaces, punctuation, extension markers, letters – does NOT pretend to validate global phone numbers.
- `naive_ten_digit_us_validator` expects exactly 10 digits – fails international, short-code, extension, variable-length cases.
- `naive_digits_only_validator` rejects +, extensions, vanity letters, Unicode digits – classic signup-form footgun.
- `extension_detector` finds x/ext/;ext= style extensions – NOT a full telephony parser.
- `vanity_letter_detector` detects alphabetic vanity-number content – keypad mapping is locale-dependent.
- `leading_zero_and_trunk_prefix_caveat_detector` – leading zeros / trunk prefixes are context-dependent, do NOT strip blindly (e.g. Italian +39 02...).
- `identity_reuse_and_sharing_tracker` – phone numbers are NOT stable unique person identifiers – shared household numbers, recycled numbers, multiple numbers per person, number changes, ported numbers all break naive 1:1 assumptions.
- `reachability_not_tested_marker` – SMS/call/carrier/ownership/reachability CANNOT be tested locally, intentionally NOT tested.
- `naive_phone_as_auth_identifier` – treating one normalized phone number as one stable account identity fails on shared/reused/multiple-number cases – the account-recovery footgun HN users complained about (Facebook/Google lockout when number is lost/recycled).

## Conclusion

Phone numbers are labels with context, not stable person identifiers. People may have no number, one number, many numbers, shared numbers, reused numbers, or numbers that change providers. Phone numbers are not always fixed-length digits. Mobile vs VoIP vs landline is not safe to infer locally. Plus signs, leading zeros, short codes, extensions, vanity numbers, non-ASCII digits, and formatting punctuation can all break naive validators. Using a phone number as a login or recovery key has serious caveats – account lockout when numbers are lost/recycled is a real, painful footgun. This is a toy lab – not a production telephony system.

## Reproduction

```
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
python3 run_lab.py
```
