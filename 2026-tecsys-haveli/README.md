# Tecsys and Haveli

Haveli Investments has agreed to buy Tecsys for C$897 million, or 32 times trailing
EBITDA. The analysis works out the EBITDA margin that a 15% or 20% annual return
would need in five years. Tecsys's trailing margin is 13%.

**[Read the memo](report.md)**

![Hardware added more revenue than SaaS in the October quarter](charts/change-by-line.png)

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
| [data/inputs.json](data/inputs.json) | The deal terms, reported results and our assumptions, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from company releases and results. Closing prices are
Investing.com's. The returns, growth rates and exit multiples are our
assumptions, not Haveli's plan.
