# Quarterhill and Conduent’s tolling business

Quarterhill borrowed US$75.4 million to buy a tolling business for US$70 million. Its term
debt is now 7.1 times what it earned in the last four quarters, so the loan depends on
what the new unit earns.

**[Read the memo](report.md)**

![The debt needs earnings that Quarterhill doesn’t have on its own](charts/earnings-needed.png)

## Run it

The analysis and the tests need Python 3.11 or later and nothing else. The
charts need matplotlib. Run these from this directory.

```sh
python scripts/analyze.py                       # writes data/results.json
python -m unittest discover -s tests            # checks the headline figures
python -m pip install -r requirements.txt       # only for the charts
python scripts/charts.py                        # writes charts/
```

The charts use the Geist typeface if it is installed, and Helvetica, Arial or
DejaVu Sans if it is not.

## Files

| File | What it holds |
| --- | --- |
| [report.md](report.md) | The memo and its sources |
| [data/inputs.json](data/inputs.json) | The published figures and our assumptions, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from Quarterhill's and Conduent's public filings and releases, each
named in the file. The cash balance is our estimate and the 10% interest rate is our
assumption. The leverage limit is the one in force in June 2026.
