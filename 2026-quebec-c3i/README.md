# Québec innovation and AI funding

Québec ends its C3i investment credit on December 31, 2027. On a C$100,000
machine in Montréal the credit pays C$13,125. The new full write-off adds nothing
for manufacturing equipment before 2030, because it is already fully deductible.

**[Read the memo](report.md)**

![For equipment that earned the credit, the write-off gives back little or nothing](charts/credit-and-write-off.png)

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

The figures were copied from documents of the Ministère des Finances du Québec.
The copy was not produced in affiliation with the Government of Québec or with
its endorsement. The C$100,000 purchase and the 8% discount rate are ours.
