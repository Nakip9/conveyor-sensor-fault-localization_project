# Localization of stuck discrete sensors on a PLC-controlled conveyor

This repository contains the research material for a study of how a PLC program can identify
which discrete sensor is stuck on a three-sensor conveyor. Three simple diagnostic rules are
compared:

- **B1, sequence rule:** checks the order of signal edges against the expected product sequence.
- **B2, timer rule:** checks ON durations and the intervals between edges with timers.
- **B3, combined rule:** raises an alarm when B1 and B2 both have, and names a sensor only when they agree.

The study uses 120 injected fault scenarios (3 sensors × stuck-ON/stuck-OFF × 20 injection moments),
each run for 3000 scans. The model was built in CODESYS, and a Python mirror of it was checked
against recorded CODESYS runs.

## Status

| Item | Status |
|---|---|
| Python mirror of the plant | Verified: 63 of 63 field checks against 12 recorded CODESYS snapshots (`src/mirror.py`) |
| B1 and B2 first alarms on the 8 recorded runs | Verified in Python: `src/methods.py` self-test (B1 and B2, 8 runs) and `src/b1_check.py` (B1, 8 of 8). `src/b2_check.py` prints B2 results but does not compare them with expected values. |
| 120-scenario sweep (B1, B2, B3) and healthy false-alarm check | Run in Python; all results in the paper reproduced (`src/reproduce_paper.py`, 57 of 57) |
| B1, B2, B3 implemented and tested in CODESYS | **Not done** (decision D-IMPL-1, awaiting approval) |
| Speed, scan-time and timing-jitter experiments | **Not done** (decisions D-PLANT-2 to D-PLANT-7, open) |
| Physical test rig | **Not done** |

## Repository layout

```
paper/        Research paper: English and Russian (journal format) versions, DOCX and PDF
src/          Python code: plant mirror, diagnosis rules, sweeps and checks (standard library only)
plc/          Structured Text excerpts from the CODESYS project (FB_Plant, PLC_PRG, GVL)
results/      Outputs of the scripts, the experiment log, and the recorded logs of the author's runs
docs/         Diagnosis method specification and the decisions log (every design decision and its date)
```

### Source files

| File | Purpose |
|---|---|
| `src/mirror.py` | Python copy of `FB_Plant` and `PLC_PRG`. Contains the 12 snapshot checks against CODESYS. |
| `src/methods.py` | Diagnosis rules B1 and B2, a self-test against the verified first alarms, and the 120-scenario sweep. |
| `src/b1_check.py` | Checks the B1 first alarm of each recorded run against the predictions in the specification. |
| `src/b2_check.py` | Prints the first B2 alarms for each recorded run, with Rule-E and Rule-O suspects. Does not check them automatically; the check is in the `methods.py` self-test. |
| `src/b3_sweep.py` | Combined rule B3 on the same 120 scenarios. |
| `src/false_alarm.py` | Healthy run of 50,000 scans (about 100 products) for all three rules. |
| `src/reproduce_paper.py` | Recomputes every quantitative result in the paper and compares it with the paper's value. |
| `src/extra_snapshot_checks.py` | Checks the two extra CODESYS snapshots (run03 at scan 5104, run04 at scan 39499) on the fields that were recorded. |

## Requirements

Python 3. No third-party packages are needed. The code was tested only with Python 3.12.

## Reproducing the results

Clone the repository and run the commands from its root folder.

```bash
# 1. Check every number in the paper against the code (expects 57 of 57 PASS)
python src/reproduce_paper.py

# 2. Check the two extra CODESYS snapshots on their recorded fields (expects 4 of 4 PASS)
python src/extra_snapshot_checks.py

# 3. Regenerate the result files. Run them from results/ so the CSVs are written there.
cd results
python ../src/mirror.py        > mirror_check_output.txt
python ../src/methods.py       > methods_output.txt     # writes sweep_results.csv
python ../src/b1_check.py      > b1_check_output.txt
python ../src/b2_check.py      > b2_check_output.txt
python ../src/b3_sweep.py      > b3_output.txt         # writes b3_results.csv
python ../src/false_alarm.py   > false_alarm_output.txt
cd ..
```

`methods.py` runs a self-test before the sweep and stops if the self-test fails. The regenerated
`sweep_results.csv` and `b3_results.csv` are byte-identical to the files produced during the study.

## Model summary

- **Belt:** 1000 mm long, running at 200 mm/s. The scan time is 10 ms, so each scan moves the product 2 mm.
- **Product:** 100 mm long. One product cycle takes 501 scans.
- **Sensors:** S1, S2 and S3 at 100, 500 and 900 mm. A sensor is ON while the product covers its position.
- **Expected sequence per product:** R1 (50), F1 (100), R2 (250), F2 (300), R3 (450), F3 (500), in scans.
- **Fault:** one sensor is stuck ON or OFF from an injection scan onward. The observed signal is changed; the physical signal is not.
- **Scenarios:** injection at scans 25 to 500 in steps of 25, for each sensor and each fault type (120 in total).

The model counts logical scans, so it does not represent scan-time effects, sensor delay, or jitter.

## Main results (from the paper)

| Measure (120 scenarios) | B1 | B2 | B3 |
|---|---|---|---|
| Detected | 120 / 120 | 120 / 120 | 120 / 120 |
| Sensor named correctly (rule E), total | 82 | 104 | 70 of 74 answered |
| — stuck-ON | 22 / 60 | 44 / 60 | 10 of 14 answered |
| — stuck-OFF | 60 / 60 | 60 / 60 | 60 / 60 |

The stuck-OFF results for rule E follow from how the rule is built: when the other sensors are healthy, the first missing edge always belongs to the faulty sensor. Those 60/60 results are therefore not an independent measure of accuracy. The stuck-ON results are the informative ones.

No alarms were raised by any rule in the healthy runs (3000 and 50,000 scans).

## Recorded CODESYS runs

`results/experiment_log.csv` contains the log of the CODESYS runs (eight runs, plus one pilot
run whose file was not recorded). Values were taken from screenshots or from the author's direct
reading. Missing values are marked `not recorded`. The log was renamed from `expieriemnts_1.csv`
to match the name used in the decisions log.

## PLC code

The files in `plc/` are excerpts from the CODESYS project `Conveyor_Research_P2_Work_2.project`.
The project file itself is not included in this repository. The excerpts are the plant function
block, the fault injection and edge logic, and the global counter declaration. The closing lines
`END_PROGRAM` and `END_FUNCTION_BLOCK` were added to make the text complete; they were not in the
original excerpts. Compare the files with the project before compiling them.

## Known limitations

- The plant is an ideal model: no sensor noise, no timing jitter, timer tolerance of zero.
- Each CODESYS configuration was run with one injection moment. Repeated runs with the same settings are not independent replicates.
- The rules B1, B2 and B3 were checked in Python only. The PLC has not yet run them.
- Rules B1 to B3, and the rule for choosing the suspected sensor, were designed by the author. The results depend on those definitions.
- The eight recorded CODESYS runs were also used while developing the rules, so they are not an independent test.
- Some run logs are incomplete (see `docs/decisions_log.md`, section 10).

## Documentation

- `docs/diagnosis_methods_spec.md`: full specification of B1 and B2, including the predicted and verified outputs.
- `docs/decisions_log.md`: every design decision with its date and status (agreed, delegated, decided or open).

## Authors and citation

Alnaqeeb Eissa Sadeq Ali Hael, Student, Mechatronics program, South Ural State University (National Research University), Chelyabinsk, Russian Federation. e-mail: eissasadeq19@gmail.com

Citation details will be added once the paper is accepted.

## License

To be chosen by the author before publication.
