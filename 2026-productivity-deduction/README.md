# What the Productivity Mega Deduction is worth to a firm

Bill C-43 would let firms deduct the full cost of most equipment in its first
year of use. On $1 million of general equipment that cuts first-year federal
tax by $105,000 and is worth $27,778 in today's money. Some buyers gain nothing.

**[Read the report](report.md)**

![The deduction moves tax to later years; it does not cancel it](charts/tax-by-year.png)

## Run it

The analysis and the tests need Python 3.11 or later and nothing else. The
charts need matplotlib. Run these from this directory.

```sh
python scripts/analyze.py                       # writes data/results.json
python scripts/analyze.py --tax 0.09            # prints the results at another tax rate
python scripts/analyze.py --discount 0.12       # or at another discount rate
python -m unittest discover -s tests            # checks the inputs and every headline figure
python -m pip install -r requirements.txt       # only for the charts
python scripts/charts.py                        # writes charts/
```

The charts use the Geist typeface if it is installed, and Helvetica, Arial or
DejaVu Sans if it is not.

## Method

Each purchase is followed for 200 years, long enough for a declining balance to
run out. The firm always claims the largest deduction it can. The gain is the
difference in tax between the bill and current law, year by year, discounted to
the day of purchase with each year's tax saving counted at the end of the year.

For a firm with enough income there is a formula that gives the same answer:
the present value of the deductions on a purchase of cost `C`, first-year share
`f`, later rate `r` and discount rate `d` is
`C * (f + (1 - f) * r / (r + d)) / (1 + d)`. The tests compare the two.

## Files

| File | What it holds |
| --- | --- |
| [report.md](report.md) | The findings, the limits and the sources |
| [data/tax-rules.json](data/tax-rules.json) | First-year deductions under current law and the bill |
| [data/budget-cost.json](data/budget-cost.json) | The government's cost estimate |
| [data/sector-tax-rates.json](data/sector-tax-rates.json) | The government's tax rates on new investment |
| [data/machinery-2024.json](data/machinery-2024.json) | Machinery spending in three industries, with Statistics Canada vector numbers |
| [data/results.json](data/results.json) | Every number that the report calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

Adapted from Statistics Canada, Table 34-10-0039-01, February 25, 2026. This
does not constitute an endorsement by Statistics Canada of this product. Used
under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence).

Source: Department of Finance Canada, *Budget 2026*. The cost and tax-rate
figures are a copy of figures in the version available at the address in each
file. The copy was not produced in affiliation with the Government of Canada or
with its endorsement.
