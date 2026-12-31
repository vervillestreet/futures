# Deep Sky and National Bank

National Bank of Canada is lending Deep Sky money against a federal tax credit that
refunds up to 60% of the cost of carbon capture equipment. A loan for the whole credit
would cut the company's own cash from C$100 to C$40 for each C$100 of equipment.

**[Read the memo](report.md)**

![A loan against the credit can halve the cash a company needs](charts/own-cash.png)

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

The figures were copied from company and government releases, the Income Tax Act and
news reports, each named in the file. The copy was not produced in affiliation with the
Government of Canada or with its endorsement. The 18-month wait and the share of the
credit that is lent are our assumptions, because the loan's terms aren't public.
