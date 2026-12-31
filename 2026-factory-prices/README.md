# Factory prices and inflation

Factory price inflation excluding energy fell from 9.8% in June to 5.0% in November 2026,
because metals did. Other costs still add about 5 points. The record since 2000 suggests
that this adds 0.1 to 0.5 points to consumer inflation by spring.

**[Read the memo](report.md)**

![The part of factory inflation that isn’t metals has held near 5 points since June](charts/metals-and-the-rest.png)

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
| [data/canada-monthly.csv](data/canada-monthly.csv) | Monthly producer and consumer price indexes for Canada |
| [data/producer-price-groups.csv](data/producer-price-groups.csv) | Producer prices by product group, for the weight estimate |
| [data/sources.json](data/sources.json) | Table numbers, release dates, download hashes and the weights used |
| [scripts/weights.py](scripts/weights.py) | The estimate of the weight of metals |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

Adapted from Statistics Canada:

- [Table 18-10-0265-01](https://www150.statcan.gc.ca/n1/tbl/csv/18100265-eng.zip), Industrial product price index, December 17, 2026
- [Table 18-10-0004-01](https://www150.statcan.gc.ca/n1/tbl/csv/18100004-eng.zip), Consumer Price Index, December 14, 2026
- [Table 18-10-0007-01](https://www150.statcan.gc.ca/n1/tbl/csv/18100007-eng.zip), Basket weights of the Consumer Price Index

This does not constitute an endorsement by Statistics Canada of this product. Used under
the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence).

The links download each full table as it stands today, so later revisions will differ.
`data/sources.json` has the hash of each file as we downloaded it. The weight of metals is
our estimate. `scripts/weights.py` makes it and needs numpy and scipy as well.
