# Beacon and the new bank approval process

Beacon, a Toronto fintech, has finished the first phase of the banking regulator's
new approval process. The published targets put its opening in April 2028 at the
earliest.

**[Read the memo](report.md)**

![Earlier applicants spent years before the stage Beacon has reached](charts/timeline.png)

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
| [data/inputs.json](data/inputs.json) | The published targets and dates, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The targets come from the regulator's web pages, which can change without notice.
The analysis assumes a complete application right after the last public notice and
no time at the Minister of Finance's step, so its dates are the earliest possible.
