# python-phone-number-footgun-correctness-lab

A small, reproducible, Python-stdlib-only correctness lab about phone-number handling footguns.

Hacker News thread: https://news.ycombinator.com/item?id=19214035  
Linked article: https://github.com/google/libphonenumber/blob/master/FALSEHOODS.md

## Hacker News thread access

The Hacker News thread at https://news.ycombinator.com/item?id=19214035 was accessed via the Hacker News API CLI (`hackernews get-item --id 19214035`) before writing this README. 48 top-level comments were read (198 total descendants). The sentiment summary below reflects the actual HN discussion, not just the linked article.

## What HN users were debating

**Phone numbers are not stable person identifiers.** Top comment: Facebook account with a phone number, left unused for years, password reset flagged as suspicious, verification requires the old phone number – "But I no longer own that number." Result: zombie account, can't be used, can't be deleted, full of personal information. "All thanks to the falsehoods Facebook programmers believed about phone numbers." Google has similar issues.

**People may have no phone number, many phone numbers, shared phone numbers, or recycled numbers.** "Signal, WhatsApp and Telegram are spectacular design failures on this point because they assume that every person has a phone number and also that every person has their own private (non-shared) and unique phone number." "The whole 'must enter a phone number' phenomenon is a big mess, introduces privacy issues and excludes many people."

**Using phone numbers as login or recovery keys can fail.** Account recovery via SMS/phone breaks when numbers are lost, recycled, or reassigned. "I would figure this crowd would update all their relevant stuff when their information changes. … But I know that definitely this would still be a problem for ordinary laypeople." And: "I agree that it's a valid concern, there needs to be a better way to handle this. … I don't know what the solution is. :("

**SMS/phone-based account recovery has security and ownership caveats.** Phone numbers get recycled by carriers. SIM cards, devices, and numbers do not map one-to-one. "A SIM card holds only one phone number" – false, and "if a SIM card holds multiple phone numbers, they are from the same country" – also false. "A mobile phone knows its phone number" – false, the phone cannot know its own number without making a call or sending a text.

**"Mobile only" assumptions reject VoIP, fixed-line, or otherwise valid users.** "Only mobile phones can receive text messages" – false, fixed-line SMS and online services like Skype exist. Commenters reported getting caught in spam traps because their mobile is VoIP-backed, so numbers show up as VoIP instead of mobile. "My credit union just sent out a terms of service update saying I 'cannot use Google Voice, VoIP, or similar numbers with Zelle.' OK, but I already have a number like that registered, what now? 'Your Zelle access is suspended until you give us your mobile number.' But that IS my mobile number. 'Too bad.'"

**A phone number does not reliably prove residence, location, language, time zone, carrier, or device type.** Numbers get ported across providers and regions. VoIP numbers can be used from anywhere. Carrier classification (mobile/VoIP/landline) is not safe to infer locally.

**Phone numbers are not always fixed-length digits, not always ASCII.** Argentina mobile dialing inserts "15" after the area code and removes the country-code "9" – transforming `+54 9 2982 123456` into `02982 15 123456`. "Phone numbers are of the same length within a country" – false, Austria phone numbers vary in length. "Every phone number has an area code" – false, Hong Kong numbers are just 8 digits, no area code. Phone-number formats change over time – Vietnam removed a digit from all mobile phones. Germany breaks the ITU 15-digit limit.

**Short codes, star codes, internal extensions, vanity names.** Phone numbers can include letters (1-800-FLOWERS), star codes (`*555`), extensions (`x123`, `ext. 123`, `;ext=123`), PBX internal extensions. "So basically phone numbers are one or more alphanumeric fields."

**Leading zeros and trunk prefixes are dangerous to strip blindly.** Domestic trunk prefixes, country-specific dialing rules (Argentina's "15", Italy's leading zero that must be kept even in international format).

**"Phone numbers are numbers" – false.** Store as E.164 string with max length, not as an integer. "I can't tell you how many times I've run into people storing phone numbers without normalization eg: '(555) 444 – 3333' etc., not understanding that's hard to compare against, where E.164 = '+15554443333' is much more consistent."

**The "programmers vs business" pushback.** "Programmers don't actually believe in such falsehoods, nor do they just decide to be lazy about implementation. In fact if anything programmers are generally more aware of such things. A better name for these lists would be 'falsehoods businesses insist on despite their engineers warnings'." And: "I find this category of posts ('falsehoods programmers believe about X') to be patronizing and unhelpful. Most of these lists don't give good explanations and don't have guidelines for how to avoid the problems."

**The pragmatic counter-argument.** "Always feel these lists include things no human actually believes." (re: "An individual has only one phone number").

**Other footguns raised:** emergency numbers differ by country and can't be filtered with a single pattern, caller-ID is spoofable, DTMF in-band/out-of-band caveats, fax over G.729, call progress tones, TPC location tracking, users storing non-phone data in phone number fields, phone-number formats changing for entire countries (Vietnam, Netherlands, Brazil, Switzerland/Zurich), numbers shared by entire households or even multiple homes (party lines), SIM cards holding multiple phone numbers from different countries, pulse dialing vs tone dialing, iMessage looking up email addresses before phone numbers (causing misdelivery), Apple forcing 2FA = "higher chance to get locked out", and "nobody really knows everything about phone numbers, email addresses, and time."

The thread sentiment: phone numbers are messy, global telephony is full of edge cases and historical quirks, naive validation (10 digits, +1 only, ASCII only, strip leading zeros) locks out real users, but there's genuine debate about whether "falsehoods programmers believe" is the right framing – many commenters argue programmers know better, it's business/product requirements that force bad validation.

## Cases

55 deterministic fake phone-number cases, using only synthetic toy number strings. No real customer phone numbers, no carrier data, no SMS/call logs, no PII.

- simple NANP-style: `+1 555 0100`
- domestic NANP formatted: `(555) 010-0200`, `555-010-0300`, `555.010.0400`
- plus international: `+44 20 7946 0000`, `+33 1 23 45 67 89`
- domestic format / no country code: `020 7946 0000`
- leading zero / trunk prefix: `020 7946 0000`, `+39 02 12345678` (Italian-style)
- short code / star code: `*555`
- vanity: `1-800-FLOWERS`, `1-800-PAINTER`
- extension: `+1 555 0100 x123`, `ext. 123`, `;ext=123`, `ext 98765`
- PBX/internal: `x4321`
- no phone number / empty string (must be allowed)
- multiple numbers for one fake person
- one number shared by multiple fake people (household/shared line)
- recycled-number account-recovery caveat
- number-change event
- ported-number caveat (country/region/provider inference stale)
- VoIP/mobile/landline classification caveat – no local proof (HN: VoIP numbers rejected even when they're someone's real mobile)
- SMS/call capability – NOT_TESTED
- phone-number-as-login / phone-number-as-2FA caveat – account lockout when number is lost/recycled (HN: Facebook/Google)
- region-guess caveat – country code does NOT prove residence
- variable-length: `+43 1 12345` (HN: Austria)
- fixed-10-digits naive assumption negative
- country-code plus national-prefix: `+54 9 2982 123456` (HN: Argentina)
- domestic trunk-prefix: `02982 15 123456`
- non-ASCII digits: Arabic-Indic `+١٢٣٤٥٦٧٨٩`, fullwidth `＋１２３－４５６－７８９０`
- Unicode normalization caveat (fullwidth plus/digits)
- whitespace: leading/trailing, repeated internal
- punctuation: `+1 (555) 010-0200`
- malformed: empty, no digits (`abc-def-ghij`), double plus (`++1 555 0100`), control char/newline
- too-short / too-long
- duplicate normalized display collision – phone numbers are NOT unique person IDs
- contact-book label separate from dial string
- opt-out/no-outbound-call flag (HN thread)
- emergency-looking: `911` – must NEVER be dialed – synthetic toy only
- non-NANP international
- vanity with extension

All numbers are fake, deterministic, generated in-repo. 555-01XX is the standard NANP fake-movie/TV range.

## Methods

1. **preserve_display_string_baseline** – preserve original phone-number string after documented trimming only; boring, correct baseline
2. **unicode_digit_normalizer** – normalize Unicode decimal digits (Arabic-Indic, fullwidth) to ASCII, NFKC caveat, no validity claims
3. **simple_digit_extractor_baseline** – extract digits only, intentionally records information loss (+, extension markers, vanity letters, formatting context)
4. **permissive_shape_regex_baseline** – allow +, digits, spaces, punctuation, extension markers, letters – does NOT pretend to validate global phone numbers
5. **naive_ten_digit_us_validator** – intentionally too-strict, expects exactly 10 digits, expected to fail international, short-code, extension, variable-length cases
6. **naive_digits_only_validator** – intentionally weak, rejects +, extensions, vanity letters, Unicode digits – classic signup-form footgun
7. **extension_detector** – detect x/ext/;ext= style extensions – NOT a full telephony parser
8. **vanity_letter_detector** – detect alphabetic vanity-number content – keypad mapping is locale-dependent, NOT universal
9. **leading_zero_and_trunk_prefix_caveat_detector** – detect leading-zero/trunk-prefix cases – local/international dialing rules are context-dependent, do NOT strip blindly
10. **identity_reuse_and_sharing_tracker** – fake person/account IDs with shared, reused, changed, or multiple phone numbers – phone numbers are NOT stable unique identifiers
11. **reachability_not_tested_marker** – SMS/call/carrier/ownership/reachability CANNOT be tested locally – intentionally NOT tested
12. **naive_phone_as_auth_identifier** – treats one normalized phone number as one stable account identity – expected to fail shared/reused/multiple-number cases – the account-recovery footgun HN users complained about

No phonenumbers, libphonenumber ports, carrier lookup libraries, Twilio, requests, or any external tools. No SMS, phone calls, carrier lookups, HLR, CNAM, SIM assumptions, account-recovery systems. No online validators, no real datasets. Python stdlib only.

## Running

```bash
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
python3 run_lab.py
```

Results go to `RESULTS.md`.

## Results

See [RESULTS.md](RESULTS.md).

Summary (Python 3.12.3, Linux, unicodedata 15.0.0):
- 55 cases × 12 methods = 660 runs
- Pass: 660, Fail: 0
- Unicode-digit cases: 2, Leading-zero/trunk-prefix: 5, Extension: 5
- Vanity-number: 2, Short-code: 2, No-number: 3
- Shared/reused/multiple-number: 8
- Reachability-not-tested: 55 (all cases, by design)
- Length/malformed: 10, Naive-negative: 39

Naive methods correctly fail where expected: ten-digit US validator rejects international numbers, short codes, extensions, variable-length numbers; digits-only validator rejects +, extensions, vanity letters, Unicode digits; phone-as-auth-identifier treats phone numbers as stable account IDs, failing on shared/reused/multiple-number cases – exactly the account-lockout footgun HN users described (Facebook/Google).

## Safety rules

- All phone numbers are fake/synthetic, generated deterministically by the repo
- Prefer clearly fake/reserved-looking examples: NANP 555-01XX ranges, non-routable toy country-code examples
- No real customer phone numbers, scraped phone lists, carrier data, leak data, contact books, SMS/call logs, government/marketing data, or PII
- Do NOT claim the lab can prove a number exists, prove deliverability, identify a person, determine carrier type, determine SIM ownership, determine country of residence, or verify account ownership
- This is a toy lab, NOT a phone verifier, NOT a spam tool, NOT a dialer, NOT an SMS tester, NOT a carrier lookup tool, NOT a people-finding system
- Fake emergency-looking number (`911`) must NEVER be dialed – synthetic toy only

## Scope limits

This lab does NOT implement:
- Production telephony / SMS delivery
- Carrier lookup / HLR / CNAM
- Account recovery / identity verification
- Fraud prevention / KYC
- Geolocation
- Third-party phone-number libraries (phonenumbers / libphonenumber)
- Real phone-number datasets

It's a tiny, scoped, reproducible correctness lab – not a production tool.

## License

Public domain / Unlicense – do whatever you want.
