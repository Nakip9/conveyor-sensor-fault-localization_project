# PROJECT_STATE
Last updated: 2026-12-08   Current step: S1 (drafted, awaiting author approval)   Gate status: S0 passed and reproduced on the author's machine (6 fast + 1 slow tests pass); S1 not yet passed

## Done
- [x] Pre-S0: read plan and manuscript; critical review delivered; author answered the questions (see "Author answers")
- [x] S0: baseline tagged `v0.9-baseline` (= repository as received, commit e7d7ead)
- [x] S0: all existing numbers reproduced from code into `results/results.json` (deterministic: two runs are byte-identical)
- [x] S0: `simulate(..., scans=)` parameter; `methods.SCANS` hack removed from `false_alarm.py`
- [x] S0: `Makefile` (`make reproduce`, `make test`), `tests/test_baseline.py` (7 tests pass), `requirements-dev.txt`
- [x] S0: decisions D-REPRO-1/2/3 added to `docs/decisions_log.md`
- [x] S0 reproduced by the author on Windows (patch applied, 7/7 tests pass); branch `s0-reproducibility` and tag `v0.9-baseline` pushed to GitHub
- [x] S1: entries committed to `docs/decisions_log.md` section 12 with status PROPOSAL (+ D-S1-1 delegated parameters). Source draft: `S1_proposed_decisions.md` (Group A post hoc: D-B0-1..3, D-SWEEP-2/3, D-ORACLE-1; Group B pre-registered: D-NOISE-1..5, D-SCOPE-1). Nothing run.

## Gate S0 (what was checked)
- mirror vs recorded CODESYS snapshots: 63 field checks, 0 failures (12 snapshots)
- methods.py self-test: 8/8 verified first alarms
- reproduce_paper.py: 57/57 checks against the numbers printed in the manuscript
- Main grid (120): ON correct B1 22, B2 44, B3 10 of 60 (B3 issued 14, ambiguous 46); OFF 60/60 for all
- Every moment 2..500 (n=2994): ON correct B1 501, B2 1097, B3 201 of 1497; OFF 1497/1497
- Healthy 3000 and 50 000 scans: 0 alarms (B1, B2, B3)
- Old stored outputs vs re-run: identical except CSV line endings and one stale header (b2_check_output.txt, "revision 7" -> "8")

## Author answers (2026-12-08)
- English text was written by AI; GitHub repository = final version; author is a bachelor student; has CODESYS; full research done with AI help
- Supervisor did no work on the project; author put his name in (see risks)
- Passport name: Alnaqeeb Eissa Sadeq Ali Hael (Russian text uses "И. С. Альнакиб")

## Decisions pending (author)
- Approve each S1 entry (and answer 5 questions in the draft file: FA_max, sweep range, speed experiment, physical justification, fairer comparator)
- Approve D-REPRO-1 (merge branch `s0-reproducibility` into main)
- Which license for the code (not chosen by AI); journal content license is CC BY 4.0
- Article vs Brief communication for a bachelor student (ask the editors, Part I-5)
- Supervisor: remove from author list unless he contributed substantially (acknowledgments only, with his consent)
- Latin spelling of the author name for the paper (passport form vs Russian transliteration)

## [AUTHOR ACTION] list
- DELETE the GitHub token that was pasted into the chat (security); never paste tokens again
- Talk to the supervisor about authorship; check name spelling; e-mail the editors (Part I-5); CODESYS runs in S6; sign documents

## Open risks
- Retrospective B0 / all-phase analyses: must be labelled post hoc in the paper (D-REPRO-2)
- Plan says 501 phases / 1500 scenarios; manuscript sweep is 2..500 = 499 phases / 1497 per fault. To be settled in S1
- Whole research was done with AI: author must be able to explain every decision (teaching is part of each step)
- Journal rules in plan Part B not independently verified by the AI
- Manuscript currently ~31 pages (limit 25 / 10 for Brief communication)

## Next session: do exactly this
1. Author reads section 12 of docs/decisions_log.md and writes "approved" (or lists changes / vetoes of D-S1-1 values)
2. AI commits a status change PROPOSAL -> AGREED with the date (gate S1 passed)
3. Then S2: implement b0.py and the all-phase sweep exactly as registered (no code before step 2)
