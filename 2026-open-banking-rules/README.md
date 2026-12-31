# Open banking in Canada

Canada's draft open banking rules set an application fee of C$2,500. Ottawa's own
estimate of the yearly cost for a small firm is C$89,133. Its C$13.2 billion of benefits
falls to C$8.0 billion if Canadians sign up at the pace that Britons did.

**[Read the memo](report.md)**

![Ottawa’s estimate has nine million people using it from the first year](charts/benefits-by-pace.png)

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
| [data/inputs.json](data/inputs.json) | The figures published in the impact statement, with sources |
| [data/results.json](data/results.json) | The figures that the analysis calculates |
| [scripts/analyze.py](scripts/analyze.py) | The calculations |
| [scripts/charts.py](scripts/charts.py) | The charts |
| [tests/test_analyze.py](tests/test_analyze.py) | The tests |

## Data

The figures were copied from the Regulatory Impact Analysis Statement for the proposed
Consumer-Driven Banking Regulations in the [Canada Gazette, Part I, June 27,
2026](https://gazette.gc.ca/rp-pr/p1/2026/2026-06-27/html/reg3-eng.html). This is not an
official version. It was not produced in affiliation with the Government of Canada or
with its endorsement. The number of users in Britain is TechRepublic's.
