# Interest and the federal deficit, 2025-26 to 2030-31

Budget 2026 forecasts that Ottawa's deficit, before actuarial gains and losses,
will rise from $25.6 billion in 2025-26 to $56.6 billion in 2030-31. Interest
rises by $32.0 billion over the same years, more than the whole increase.

**[Read the report](report.md)**

![Higher interest is the whole increase in Ottawa's underlying deficit](charts/deficit-bridge.png)

## Run it

The analysis and the tests need Python 3.11 or later and nothing else. The
charts need matplotlib. Run these from this directory.

```sh
python scripts/analyze.py                       # writes data/results.json
python -m unittest discover -s tests            # checks the inputs and every headline figure
python -m pip install -r requirements.txt       # only for the charts
python scripts/charts.py                        # writes charts/
```

The analysis stops with an error if a published table does not add up within
rounding. The charts use the Geist typeface if it is installed, and Helvetica,
Arial or DejaVu Sans if it is not.

## Files

| File | What it holds |
| --- | --- |
| [report.md](report.md) | The findings, the limits and the sources |
| [data/budget-2026.json](data/budget-2026.json) | The published figures, with the table each one comes from |
| [data/results.json](data/results.json) | Every number that the report calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from the Department of Finance's web pages for Budget
2026 (November 5, 2026) and the Fiscal Reference Tables (November 2026).
`page_sha256` is the hash of the saved page where we kept one. The department
may update a page without notice, so compare the values, not only the hash.

Source: Department of Finance Canada, *Budget 2026* and *Fiscal Reference Tables
2026*. The tables in `data/budget-2026.json` are a copy of figures in the
versions available at the addresses in that file. The copy was not produced in
affiliation with the Government of Canada or with its endorsement.
