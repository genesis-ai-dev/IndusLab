# Contributing

Start with one comparison another person can repeat. Give catalogue IDs, source edition, reading direction, inclusion rules, comparison group, duplicate policy and at least one counterexample. Explain what observation would change your interpretation. Label hypotheses selected after inspecting records as exploratory.

For a link correction, give the source record and plate reference, the proposed change and a reason. Store the decision separately from the raw association. Please do not upload scans, datasets or generated local outputs.

Run `python3 -m unittest discover -s tests`. The optional `python3 tests/browser.py` needs Playwright and its Chromium browser. It checks both phone and desktop layouts, and additionally exercises import when the local catalogue exists. No account or AI credentials are needed.
