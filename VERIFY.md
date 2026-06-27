# VERIFY.md

Fresh-clone verification transcript.

```
$ git clone https://github.com/necat101/python-phone-number-footgun-correctness-lab.git
$ cd python-phone-number-footgun-correctness-lab

$ python3 -m py_compile generate_cases.py run_lab.py
py_compile: OK

$ python3 generate_cases.py
Generated 55 cases
Wrote cases.json

$ python3 run_lab.py
Running 55 cases × 12 methods = 660 runs
Done. Pass 660/660, Fail 0
Results written to RESULTS.md
```

Verified commit: 3f957bab151b96e16469707258a0780e9a6787c9

This commit (3f957ba) contains the lab code, cases, and RESULTS.md. It was fresh-clone verified with 660/660 pass.

Current HEAD only adds this VERIFY.md file on top of 3f957ba – code and results are unchanged. I locally re-ran HEAD with identical 660/660 pass results, but that run is NOT captured in the transcript above.

Python: 3.12.3  
unicodedata: 15.0.0  
Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39

Case count: 55  
Method count: 12  
Total runs: 660  
Pass: 660  
Fail: 0
