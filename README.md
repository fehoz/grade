# grade
Enter each course's score and its credit weight, and grade works out your weighted average and your GPA, term by term, remembering everything between sessions.


## Contents

- Overview
- Using it
- The GPA scale
- Keys
- Saved data
- Caveats
- FAQ
- Next steps
- License

## Overview

A plain average treats a one-credit seminar and a six-credit lab as equals. This calculator does not. Each course carries a weight (credits, hours, or any number that means "how much this counts"), and both numbers it reports are weighted by it:

- **Weighted average** in percent: the sum of score times weight, divided by total weight.
- **GPA** on a 4.0 scale: each score is turned into grade points using the table below, then weighted the same way.

Courses live inside **terms**. You can keep Fall, Spring and a summer course in separate terms and flip between them from a drop-down. Each term has its own result line.

## Using it

Run it with `python3 app.py` (Python 3.8+ and tkinter), or `python3 grade.pyz` from the release.

1. A first term called "Term 1" is created for you. Use New term to make more, or Delete term to drop the current one (you must always keep at least one).
2. Type a course name (optional; blank names become "Course N"), a percentage score and a weight, then press Enter.
3. The table shows the course with its letter grade and grade points, and the bottom line updates instantly: for example "Weighted average 86.40%   GPA 3.31   (14 credits)".
4. Select rows and press Delete, or use the Remove button, to drop courses.

Weights default to 3 for convenience. Fractions such as 1.5 are fine. Scores can go above 100 to allow extra credit, up to 1000, and are kept as typed in the average, but the letter scale tops out at A.

## The GPA scale

The scale is fixed in the program and follows the common US pattern:

| Score at or above | Letter | Points |
| --- | --- | --- |
| 93 | A | 4.0 |
| 90 | A- | 3.7 |
| 87 | B+ | 3.3 |
| 83 | B | 3.0 |
| 80 | B- | 2.7 |
| 77 | C+ | 2.3 |
| 73 | C | 2.0 |
| 70 | C- | 1.7 |
| 67 | D+ | 1.3 |
| 60 | D | 1.0 |
| below 60 | F | 0.0 |

If your school uses a different cut-off for A, say 90 for a full 4.0, then the GPA figure will differ slightly from your transcript while the weighted percentage remains exact. The scale is the SCALE list near the top of app.py and is easy to change.

## Keys

- Enter: add the course from the form
- Delete: remove highlighted rows (when the table has focus)
- Ctrl+N or Cmd+N: new term

## Saved data

All terms and courses are written to `~/.config/grade/terms.json` (`%APPDATA%\grade\terms.json` on Windows) after every change, together with which term was open. It is readable JSON, so you can copy it to another computer to carry your records. Damaged courses in the file are skipped and an unreadable file results in a fresh Term 1.

## Caveats

- No editing in place. To fix a score, remove the row and add it again.
- No cumulative GPA across terms; each term stands alone. Put everything in one term if you want a combined figure.
- No "what grade do I need on the final" planner yet.
- Pass/fail and withdrawn courses are not modelled; leave them out of the term.
- The letter and points are shown from the raw score without rounding, so 92.9 is an A-.

## FAQ

**What do I put as weight if my school has no credits?**
Use 1 for every course and you get a plain average.

**Can I use points instead of percentages?**
Convert to a percentage first. The app expects 0 to 100 (and a little over for extra credit).

**Why did my GPA look off by 0.1?**
Check the scale against your school's. Different schools set the cut-offs differently.

**Is anything uploaded?**
No. It is a local file.

## Example

Say a term has three courses: Calculus at 88 with 4 credits, Chemistry at 79 with 4 credits, and Writing at 95 with 2 credits.

The weighted average is (88x4 + 79x4 + 95x2) divided by 10, which is 85.8 percent. For the GPA, Calculus is a B+ (3.3), Chemistry is a C+ (2.3) and Writing is an A (4.0), so (3.3x4 + 2.3x4 + 4.0x2) divided by 10 gives 3.04. The window shows "Weighted average 85.80%   GPA 3.04   (10 credits)".

A plain unweighted mean of the three scores would be 87.3, which flatters you because the short course carries the best mark. That gap is the reason this tool exists.

## How it is organised

The calculation is in two small functions: one maps a percentage to points and a letter by walking the scale from the top down, and one computes the weighted average and GPA from a list of courses, returning nothing useful when the weights add up to zero. The window just feeds them the current term and displays the answer, which is why the result is always consistent with the table above it.

Terms are stored as a dictionary from term name to a list of courses, plus the name of the term that was open. Switching terms saves first, so a crash right after switching loses nothing. Deleting a term moves you to the first remaining term alphabetically.

## Tips

- Use the weight column for whatever your school uses: credits, units, or hours per week.
- Add upcoming courses with your expected score to see how the term would turn out, then remove them or keep them in a separate term called "Plan".
- Keep a backup copy of terms.json from time to time if the records matter to you.

## Next steps

Edit in place, a cumulative view across terms, a target calculator for final exams, and a choice of grading scales.

## License

MIT, see LICENSE.
