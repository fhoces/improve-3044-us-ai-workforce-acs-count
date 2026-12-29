# Improvement of "The U.S. AI Workforce: Understanding the Supply of AI Talent" (Gehlhaus and Mutis)

Center for Security and Emerging Technology, issue brief, January 2021, https://cset.georgetown.edu/publication/the-u-s-ai-workforce/

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project, that counts the workers in the brief's 54 AI occupations (typed from its Figure A3 and matched to the 2018 census
occupation codes) in the 2018 American Community Survey public use microdata, through the Census Bureau's API. It gives 14,024,751 workers
and 8.878 percent of the employed, against the brief's 14,024,750 and 8.9. Everything is in `improved/`. It holds no file of the authors.

## Where to get the original materials

- **The brief**: https://cset.georgetown.edu/publication/the-u-s-ai-workforce/.
- **The data**: the 2018 ACS 1-year public use microdata, through the Census Bureau's API (https://api.census.gov/data/2018/acs/acs1/pums),
  which needs a free key (https://api.census.gov/data/key_signup.html).

## Running

Python 3 (standard library). Put your key in a file (by default `~/.config/census/key`; it is read at run time and never written). From `improved/`:

    python3 code/fetch_api.py inputs
    python3 code/run_all.py inputs out
    python3 test/check.py out test inputs
    python3 test/planted_real.py inputs

The API can be slow: if a query times out, run `code/fetch_api.py` again.
