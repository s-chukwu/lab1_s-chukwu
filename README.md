# Lab 1: Grade Evaluator & Archiver

`grade-evaluator.py` reads a CSV of grades and calculates your final standing. Once you're done, `organizer.sh` moves that file to an archive folder and drops a fresh one in its place.

---

## Files

```
├── grade-evaluator.py   # The grade calculator
├── organizer.sh         # Archives grades.csv and resets the workspace
├── grades.csv           # Put your grade data here
└── README.md
```

---

## Setting up grades.csv

Four columns are required. The script accepts a few different names for each one, so you don't have to rename anything if your CSV already has headers:

| Column | Accepted names |
|---|---|
| Assignment name | `assignment`, `task` |
| Category | `group`, `category` |
| Score | `score`, `grade (%)`, `grade` |
| Weight | `weight` |

For the category column, use `FA` or `Formative` for formative work, and `SA` or `Summative` for summative. Casing doesn't matter.

```csv
assignment,group,score,weight
Group Coding Lab,FA,100,30
Discussion Forum,FA,45,15
General Quiz,FA,51,15
Pre-Summative,SA,55,10
Individual Lab,SA,90,30
```

The weights need to follow the 60/40 rule — formative assignments must add up to 60, summative to 40. If they don't, the script will tell you and stop before printing any results.

---

## grade-evaluator.py

Requires Python 3, nothing else to install.

```bash
python3 grade-evaluator.py
```

Type the filename when asked:

```
Enter the name of the CSV file to process: grades.csv
```

The script validates the weights first, then calculates everything — weighted scores per category, overall grade, and GPA using `(total_grade / 100) * 5.0`. To pass, you need at least 50% in both formative and summative separately. A strong summative won't cover a weak formative.

If you failed any formative assignments, the one with the highest weight gets flagged for resubmission. If two failed assignments are tied on weight, both get listed.

**Output looks like this:**

```
Assignment                | Category | Grade %  | Weight  | Final Weight
---------------------------------------------------------------------------
Group Coding Lab          | FA       | 100.0    | 30.0    | 30.00
Discussion Forum          | FA       | 45.0     | 15.0    | 6.75
General Quiz              | FA       | 51.0     | 15.0    | 7.65
Pre-Summative             | SA       | 55.0     | 10.0    | 5.50
Individual Lab            | SA       | 90.0     | 30.0    | 27.00
---------------------------------------------------------------------------
Formatives (60)                                          | 44.40
Summatives (40)                                          | 32.50
GPA                                                      | 3.845
---------------------------------------------------------------------------
Status: PASSED
Available for resubmission: Discussion Forum
```

**What happens when things go wrong:**

- File doesn't exist or is empty → error message and exits
- Headers don't match any of the accepted names → tells you what's missing and exits
- A row has a non-numeric score → that row gets skipped, the rest still process
- Weights don't add up to 60/40 → `Weight Integrity Error`, no results printed
- Running on the reset file before adding data → same weight error, nothing to calculate

---

## organizer.sh

```bash
bash organizer.sh
```

Or if you want to run it directly:

```bash
chmod +x organizer.sh
./organizer.sh
```

When you run it, the script:

1. Checks if `archive/` exists and creates it if not. If there's already a *file* called `archive` (not a folder), it stops — better to catch that than to overwrite something
2. Checks that `grades.csv` is actually there before trying to move it
3. Renames the file with a timestamp — e.g. `grades_20251105-170000.csv`
4. Moves it into `archive/`
5. Creates a new empty `grades.csv` with just the headers so the Python script doesn't break next time
6. Logs the whole operation to `organizer.log`

```
--- Starting Archival Process ---
Created archive directory.
SUCCESS: File archived as grades_20251105-170000.csv
A fresh grades.csv template has been created.
```

The log file keeps a record of every run:

```
[20251105-170000] SUCCESS: grades.csv moved to archive/grades_20251105-170000.csv
[20251106-091530] SUCCESS: grades.csv moved to archive/grades_20251106-091530.csv
```

Note: the reset `grades.csv` only has a header line. If you run the Python script on it before filling in any data, you'll get a weight error. That's fine — just add your grades first.

---

## Normal usage

```bash
# Add grades to grades.csv

python3 grade-evaluator.py

# When done, archive and reset
bash organizer.sh
```
