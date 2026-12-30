# Two-qubit chip: how big should the pads be?

Bigger qubit pads live longer, so they are usually preferred. This study asks whether that still holds when junctions come out slightly different on every chip.

![Best pad size against junction spread](fig2_crossover.png)

**Finding (simulation only):** for two qubits spaced closer than their nonlinearity, the best pad shrinks as junction spread grows. At 1% spread, a pad with arms about 45% shorter lowers the error that 90% of chips beat by a factor of 4.3. For widely spaced qubits, big pads stay best.

| Junction spread | Best pad, 2 pulse shapes | Best pad, 18 pulse shapes |
|---|---|---|
| 0% | 150 MHz (232 µm arms) | 175 MHz (195 µm) |
| 0.5% | 200 MHz (167 µm) | 200 MHz (167 µm) |
| 1% | 250 MHz (128 µm) | 225 MHz (146 µm) |
| 2% | 300 MHz (102 µm) | 300 MHz (102 µm) |

Pads are labelled by charging energy, which rises as the pad shrinks. Best pads one step apart are close to ties.

## Run it

```bash
pip install -r requirements.txt
python -m pytest           # compares the model with published devices
python run_study.py        # full study, about 20 minutes on 4 cores
```

## Files

| File | What it does |
|---|---|
| `qchip.py` | Pad size to capacitance, transmon levels, two qubits plus coupler |
| `qgate.py` | Finds the idle point and calibrates a CZ gate for each chip |
| `ana.py` | Error budget, random chips and the best design |
| `runner.py` | Runs the 861 designs of the main study |
| `pulse_test.py` | Repeats 315 close-pair designs with 18 pulse shapes |
| `direct_mc.py` | Simulates 1,200 individual chips to check the shortcut |
| `test_devices.py` | Checks against published measurements |
| `results.csv`, `results_18_pulses.csv` | 90% error, average, median and yield for every pad and spread |

## Limits

- One pair of qubits. A real grid has more neighbours and more collisions.
- No sudden defects, and no hardware test yet.
- The pulses are slower than the best published ones: about 32 ns against 24 ns on one device.
- No earlier study of this exact question was found, but the search was not exhaustive.

## How this was made

An AI assistant (Claude) proposed the question, wrote and ran the code, and drafted the text. It has not been peer reviewed. The author's own changes will be recorded in [LOG.md](../LOG.md).
