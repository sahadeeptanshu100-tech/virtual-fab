# Log

Write a short entry each time you work: what you tried, what surprised you, what you changed.

| Date | What I did | What I learned or changed |
|---|---|---|
| 2026-12-30 | Changed one input in `quantum/`: qubit lifetime, from 100 to 300 microseconds. My guess, made before running it: the best pad gets smaller. My reason: longer life should help small pads most, since they lose energy fastest. Claude set up and ran the test (`quantum/lifetime_experiment.py`). | Guess was wrong. At 1% junction variation the best arm stayed at 128 µm. The error 90% of chips beat fell from 0.27% to 0.12%. The 232 µm pad barely improved (1.16% to 1.05%), so it went from 4.3 to 8.8 times worse than the best pad. |
