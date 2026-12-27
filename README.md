# Limits of Label Voting for Robot Screwdriving Fault Diagnosis

**Riza Mohamed T** · Technical report · 27 December 2026

[Read the paper (PDF)](fault-audit.pdf) · [Article page](https://rizamohamedt.github.io/kinetic-fault-audit/) · [Results](results.json) · [Source predictions](https://github.com/rizamohamedt/kinetic/tree/5a5d8894067be5e667ab656997c3273d9aa8b311/diagnosis/aursad)

Can a new voting rule diagnose 92 of 106 faults while raising no more than three false alarms on 270 normal cycles? Five Kinetic classifiers give just 15 distinct combinations of answers. Even a rule chosen after seeing the true labels can diagnose at most **74 faults at three false alarms** using those combinations. Reaching 92 requires at least 14 false alarms on this split.

![Maximum exact diagnoses at each false-alarm budget](frontier.png)

The curve is a retrospective upper bound. It applies to deterministic decisions using only the five final labels on these cycles. A classifier using raw measurements or continuous scores can separate cycles that voting cannot.

## Reproduce the analysis

Run from this directory with Python 3.10 or newer. The audit uses only the standard library. It downloads six CSV files from the pinned public Kinetic revision, verifies SHA-256 hashes, checks episode identities and labels, and computes the bound by dynamic programming and independent enumeration for budgets 0 through 17.

```sh
python3 audit.py > replay.json
diff -u results.json replay.json
```

For an offline run, pass the path to the pinned Kinetic diagnosis/aursad directory as the first argument. To rebuild the figure, install ReportLab and run `python3 plot.py`. Build the report with `tectonic fault-audit.tex`.

## Data and attribution

Błażej Leporowski, Daniella Tola, Casper Hansen and Alexandros Iosifidis released [AURSAD v1.1](https://doi.org/10.5281/zenodo.4559556) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kinetic used the [FactoryNet conversion](https://huggingface.co/datasets/Forgis/FactoryNet/tree/3bea3cfc10545d898604f93170108576fd46d518/data). This analysis groups the evaluation labels with derived Kinetic predictions. It uses the existing evaluation split and does not train or test on a new robot.
