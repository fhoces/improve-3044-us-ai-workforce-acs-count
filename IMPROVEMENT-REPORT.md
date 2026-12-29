# Improvement report: The U.S. AI Workforce

| | |
|---|---|
| Study | The U.S. AI Workforce: Understanding the Supply of AI Talent |
| Authors | Diana Gehlhaus and Santiago Mutis, 2021 (Center for Security and Emerging Technology, issue brief) |
| Version used | CSET Issue Brief, January 2021, https://doi.org/10.51593/20200068 (the PDF linked from the publication page, dated 14 January 2021; the file was last changed on 22 January 2021) |
| Census score before | 3 of 7: the brief describes its method and lists its 54 occupations, but the authors published no code or data files |
| Census score after | 6 of 7: the headline count is rebuilt from the public Census Bureau microdata and matches; mark "inputs as printed" (the list of occupations is typed from the brief) |
| Date | 29 December 2026 |
| Done by | Claude Opus (build) and a second Claude Opus agent (second check), under the census project's improvement protocol |
| Cost | 5.19 dollars at API list prices: 2.91 for the searches, the code and its checks and 2.28 for the second check and this repository |

## 1. Summary
The brief counts 14,024,750 workers in 54 "AI occupations" in the United States in 2018, 8.9 percent of employment (Figure 5), but no code or data were published. This improvement counts the same occupations in the public 2018 American Community Survey microdata of the Census Bureau, with choices fixed before any value was seen. It finds 14,024,751 workers and 8.88 percent, and every one of the 52 occupation rows of the brief's Figure A3 agrees to the nearest ten.

## 2. What the authors published
The brief (PDF) and its publication page. It names the data (American Community Survey 2018 microdata, cited to IPUMS USA) and prints the final list of occupations with their 2018 employment (Figure A3, pages 28 to 30). No code, extract or crosswalk. Searched on 25 December 2026 (census intake: publication page, authors' staff pages, the CSET GitHub organisation, Zenodo, Crossref, Hugging Face, web searches; OSF and Harvard Dataverse refused the script, openICPSR gave an error) and again on 29 December 2026 (GitHub repository searches, the list of CSET repositories by date, DataCite). Nothing was found for this brief.

## 3. What was improved
A list of the 54 occupations as printed in Figure A3, with their categories, and their match to the 52 occupation codes of the public 2018 microdata (folder `inputs/`). 46 titles match a code of the same name. Two match under reworded titles. Six fall inside codes that the public file groups together: Mathematicians and Statisticians in "Other mathematical science occupations" (the brief says so), and Medical Scientists, Bioengineers and Biomedical Engineers, Electrical and Electronics Repairers (Industrial and Utility), and Engineers (All Other) in four grouped codes. The Census Bureau's public-use occupation code list confirms each of these.

Code that fetches five small weighted tables from the Census Bureau's microdata service (employment by occupation code), and code that adds up the listed occupations and the total employed (folder `code/`). Tests that compare the result with the brief's printed numbers, and five planted errors that the tests must catch (folder `test/`; the fifth added at the second check). The second check added a tighter test: each printed number, given to the ten, must lie within 5 workers of ours.

## 4. How it was checked
- Headline count: 14,024,751 against the printed 14,024,750. Within 4 percent and rounds to "14 million": match.
- Share: 8.878 percent against the printed 8.9. Rounds to 8.9: match.
- Four category totals (Figure 5): 4,759,087, 3,006,583, 4,350,737 and 1,908,344, against 4,759,090, 3,006,580, 4,350,740 and 1,908,340: all match.
- 52 occupation rows of Figure A3: all agree to the nearest ten. This includes the four grouped codes, so the authors counted each grouped code whole.
- Planted errors, each run on the real tables: counting records without weights, dropping the employment filter, dropping the smallest occupation (a completeness test was added for this one, because the 4 percent band alone would not catch it), and dividing by all persons 16 and over. All four were caught.
- A second run from a clean folder, with a fresh download, gave identical files.
- Diagnostic: civilians only (armed forces left out) gives 13,929,036 and 8.87 percent. That is also inside the band and rounds to 14 million and 8.9, but it is 0.7 percent below the printed count, the four category totals then miss the printed ones by 6,700 to 55,500 workers, and four occupation rows leave the 4 percent band. The choice fixed beforehand (employed including the armed forces) reproduces every printed number to the ten. The brief's words do not settle this choice (they say "employed" and never "civilian"); its printed numbers do.
- Second check, by another agent that had not built the improvement: it matched the 54 titles to codes on its own (the same 52 codes), made its own query to the Census Bureau's service, and found the same 14,024,751 and 8.878 percent. It reran the code from a clean copy (identical files) and planted three more errors. A household weight in place of the person weight and a civilians-only filter were caught. One occupation code swapped for another of almost the same size (0.1 percent apart) passed the 4 percent tests; the tighter test above was added and catches it.

## 5. What it does not do
It does not rebuild how the 54 occupations were chosen (a keyword scan of O*NET and the authors' review of each occupation). The list is taken as printed. It does not rebuild the demographic, education and industry figures of the brief (Figures 6 to 13). The counts come from the Census Bureau's own service, not from the IPUMS USA extract the authors cite. Both hold the same public microdata and weights.

## 6. Choices the paper does not state
- Universe: employed persons aged 16 and over, civilians and the armed forces (employment status codes 1, 2, 4 and 5). This is the "employed" group of IPUMS USA. The civilian-only variant is reported as a diagnostic.
- Weight: the person weight of the public file.
- Denominator of the share: all employed persons in the same universe.
- Occupation codes the public file groups together are counted whole.
Details: `out/choices.tsv` and the note of choices fixed before the run.

## 7. How to get the data
The 2018 American Community Survey 1-year Public Use Microdata Sample is public at the Census Bureau. The code asks the Census Bureau's data service (api.census.gov) for weighted counts by occupation code. The service needs a free key, obtained by a short form on the Census Bureau's site. The key is read from a file at run time and is not part of the repository. The answers are five small tables. The repository holds no data.

## 8. How to run it
Python 3 with its standard library only. Put a free Census API key in a file (by default `~/.config/census/key`). Then:
`python3 code/fetch_api.py inputs` (fetches the five tables to `inputs/raw/`), `python3 code/run_all.py inputs out`, `python3 test/check.py out test inputs` (prints each check, passed or failed), and `python3 test/planted_real.py inputs` (the planted errors).

## 9. Files
`original/`: none (the authors published no files). `improved/`: `code/` (match of titles to codes, fetch, count), `inputs/` (the list as printed, the code match, the source list), `test/` (printed targets, checks, planted errors), `out/` (results, checks, choices).
