# Findings (synthetic data)

Dataset: **60 fictional employees**, **3,600 cleaned records**,
weekdays **5 January – 27 March 2026**, six departments.
Raw input had 3,602 rows; cleaning removed **2 duplicates**, normalised
**2 department values** and **1 status value**, and flagged
**1 zero-length shift** (see `data/processed/quality_report.json`).

## Headline results
- **Attendance rate: 92.22%** of scheduled records.
- **Late rate: 16.33%** of attended records (542 late arrivals);
  average lateness **25.2 minutes** beyond the 5-minute grace period,
  median 25 minutes, maximum 50 minutes; 215 arrivals were over 30 minutes late.
- **Absence rate: 4.28%** (154 records); **leave rate: 3.50%** (126 records).
- **Remote share: 10.57%** of attended records (351 records).
- Average worked day: **8.50 hours**; total overtime **1,819.5 hours**
  (0.55 hours per attended record).

## By department
| Department | Attendance | Late (of attended) | Overtime hours |
|---|---:|---:|---:|
| Finance | 93.7% | 16.7% | 324.3 |
| Operations | 92.8% | 14.2% | 320.1 |
| HR | 92.0% | 15.9% | 272.0 |
| Customer Service | 91.8% | 17.2% | 306.0 |
| IT | 91.5% | 16.6% | 305.0 |
| Sales | 91.5% | 17.3% | 292.2 |

Finance has the highest attendance but also the most overtime; Operations is
the most punctual (14.2% late) while Sales and Customer Service are the least
(17.3% and 17.2%). The spread between best and worst attendance is only
2.2 percentage points, so department-level differences are modest.

## Employee-level patterns
- Most late arrivals: EMP039 and EMP047 (15 late days each), then EMP032 (14).
- Most absences: EMP035, EMP031 and EMP028 (6 absent days each).
- Only 2 of 60 employees were never absent in the period.

## Interpretation limits
These numbers describe generated data with fixed probabilities, not a real
workforce. They demonstrate the pipeline and KPI definitions; they should not
be quoted as findings about any actual organisation.
