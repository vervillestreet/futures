# Québec restaurant sales

Québec's restaurants, caterers and bars sold C$20.1 billion in the twelve months to
October 2026. After menu prices, that is no more per person than in 2001. Counter
service gained, and full-service restaurants and bars lost ground.

**[Read the memo](report.md)**

![Counter service is the only format that has grown much per person](charts/sales-per-person.png)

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
| [data/quebec-monthly.csv](data/quebec-monthly.csv) | Monthly sales by format, price indexes and population for Québec |
| [data/sources.json](data/sources.json) | Table numbers, release dates and download hashes |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

Adapted from Statistics Canada:

- [Table 21-10-0019-01](https://www150.statcan.gc.ca/n1/tbl/csv/21100019-eng.zip), Monthly survey of food services and drinking places, December 23, 2026
- [Table 18-10-0004-01](https://www150.statcan.gc.ca/n1/tbl/csv/18100004-eng.zip), Consumer Price Index, December 14, 2026
- [Table 17-10-0009-01](https://www150.statcan.gc.ca/n1/tbl/csv/17100009-eng.zip), Population estimates, December 16, 2026

This does not constitute an endorsement by Statistics Canada of this product. Used under
the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence).

The links download each full table as it stands today, so later revisions will differ.
`data/sources.json` has the hash of each file as we downloaded it. Sales exclude sales
taxes and aren't seasonally adjusted. The quarterly population applies to each month of
its quarter.
