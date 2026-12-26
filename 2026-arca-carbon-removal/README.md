# Arca and the price of carbon removal

The Frontier buyers will pay Arca US$84 million for 170,771 tonnes of carbon removal
from 2031 to 2039. That is US$492 a tonne, 28% above the average of Frontier's 18
other priced contracts.

Disclosure: Claude, which helped prepare this memo, is made by Anthropic, one of the
buyers.

**[Read the memo](report.md)**

![Only direct air capture and one other mineral project cost Frontier more](charts/price-by-seller.png)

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
| [data/inputs.json](data/inputs.json) | The contracts, deliveries and other published figures, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from Frontier's announcements and its portfolio page, read
on December 26, 2026. Frontier updates that page, so later deliveries will differ.
