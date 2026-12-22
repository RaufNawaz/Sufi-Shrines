# Phase 2 day 0

Events per shrine under the Auqaf-governs rule (the pre specified base rule). `unmatched` counts press start dates more than 3 days from every Auqaf date (inputs/p2_press_clusters.csv):

| shrine_id | events | press | pk_calendar | both | agree | cancelled | press_clusters | unmatched |
|---|---|---|---|---|---|---|---|---|
| PB-DGK-02 | 13 | 11 | 2 | 5 | 5 | 0 | 11.000 | 0.000 |
| PB-DGK-14 | 15 | 0 | 15 | 0 | 0 | 0 | 1.000 | 1.000 |
| PB-GUJ-14 | 15 | 0 | 15 | 0 | 0 | 0 | 0.000 | 0.000 |
| PB-LHR-49 | 15 | 2 | 13 | 2 | 1 | 0 | 2.000 | 0.000 |
| SD-03 | 15 | 14 | 1 | 7 | 7 | 2 | 15.000 | 0.000 |
| SD-21 | 15 | 0 | 15 | 0 | 0 | 0 | 6.000 | 6.000 |
| SD-27 | 15 | 15 | 0 | 15 | 14 | 2 | 15.000 | 0.000 |
| SD-28 | 15 | 0 | 15 | 0 | 0 | 0 | 0.000 | 0.000 |
| SD-34 | 15 | 6 | 9 | 6 | 4 | 0 | 6.000 | 0.000 |
| SD-37 | 15 | 0 | 15 | 0 | 0 | 0 | 1.000 | 1.000 |

Events per shrine under each mode (auqaf / press / drop; see the docstring):

| shrine_id | auqaf | drop | press |
|---|---|---|---|
| PB-DGK-02 | 13 | 13 | 13 |
| PB-DGK-14 | 15 | 0 | 1 |
| PB-GUJ-14 | 15 | 15 | 15 |
| PB-LHR-49 | 15 | 15 | 15 |
| SD-03 | 15 | 15 | 15 |
| SD-21 | 15 | 0 | 6 |
| SD-27 | 15 | 15 | 15 |
| SD-28 | 15 | 0 | 0 |
| SD-34 | 15 | 15 | 15 |
| SD-37 | 15 | 0 | 15 |

Press minus Auqaf-on-Pakistan's-calendar, days, where both exist:

| days | events |
|---|---|
| -1 | 2 |
| 0 | 31 |
| 1 | 2 |

PASS auqaf: no shrine dated twice within 30 days
PASS drop: no shrine dated twice within 30 days
PASS press: no shrine dated twice within 30 days
