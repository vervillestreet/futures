# UniUni’s receivership

Royal Bank put the parcel carrier UniUni into receivership on December 18, 2026, and sold
its loan to a competitor, Gofo, four days later. Unsecured creditors get nothing until the
assets fetch about 31% of their book value.

**[Read the memo](report.md)**

![Ordinary creditors get nothing until assets fetch 31% of book](charts/recovery.png)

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
| [data/inputs.json](data/inputs.json) | The published figures and our assumption, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from the bank's petition to the Supreme Court of British Columbia,
the receiver's notice to creditors and news reports, each named in the file. The asset
values are the company's unaudited ones. The cost of the receivership is our assumption.
This is an illustration of how proceeds would be shared, not a forecast of recoveries.
