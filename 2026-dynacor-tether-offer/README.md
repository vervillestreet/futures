# Dynacor and Tether

Tether's offer for Dynacor shares is sized to stop at 8,389,754, the last whole number
below 20% of the company. At the turnout of June's annual meeting, that would be 35% of
the votes.

**[Read the memo](report.md)**

![What just under 20% of the shares is worth in votes](charts/votes-by-turnout.png)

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
| [data/inputs.json](data/inputs.json) | The published share counts, prices and votes, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from releases of Tether International, TG Offtakes and Dynacor and
from MarketBeat, each named in the file. The voting figures assume that Tether votes every
share it holds. This memo makes no recommendation on the offer.
