# Ottawa’s quantum program

Ottawa proposes up to C$200 million for the second phase of its quantum program, or C$50
million for each of four companies on average. The last stage of a U.S. defence program
pays up to US$300 million a company.

**[Read the memo](report.md)**

![The last U.S. stage pays far more than either Canadian phase](charts/support-per-company.png)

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
| [data/inputs.json](data/inputs.json) | The published figures, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from releases of the Government of Canada, DARPA and the companies,
each named in the file. The copy was not produced in affiliation with the Government of Canada or with its
endorsement.
Phase two is proposed. The average assumes that all four companies go on.
