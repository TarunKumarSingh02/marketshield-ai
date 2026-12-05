# Separate bonus project submission
The assignment selects one problem and bonus tournament eligibility is tied to Problem 3. Ask the coordinator if a second project is acceptable; do not overwrite or modify your frozen Problem 4 submission.

1. Extract marketshield-ai.zip into a separate folder; open that folder in VS Code.
2. Run `python -m src.cli demo`, `python -m unittest discover -s tests -v` and `python -m src.cli benchmark --count 100000 --seed 91 --output results/local_benchmark.json`.
3. Review the source, report and metrics. Fill your candidate details and GitHub URL in SUBMISSION.md. Optionally add your machine results while keeping the report below 800 words.
4. If allowed, create a new empty public or reviewer-accessible GitHub repository named `marketshield-ai`. Use commands from this directory only:
   ```powershell
   git init
   git branch -M main
   git add .
   git commit -m "MarketShield AI tested implementation"
   git rev-parse HEAD
   ```
5. Record that tested code SHA in SUBMISSION.md. Save, then run:
   ```powershell
   git add SUBMISSION.md
   git commit -m "Finalize submission report"
   git remote add origin https://github.com/YOUR_USERNAME/marketshield-ai.git
   git push -u origin main
   git status
   git rev-parse HEAD
   ```
6. Submit your name, roll number, Problem 3 title, repository URL and final frozen HEAD SHA to the coordinator only if authorized. The tested-code SHA in the report identifies its parent commit; a commit cannot contain its own hash. Do not change the frozen branch after cutoff.
