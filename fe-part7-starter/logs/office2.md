## Office 2: Harbour Legal

Harbour Legal, a law firm of five people. Grace is the office manager. A partners' meeting at 8:30 tomorrow, for 4 people. The robot had 90 minutes.

Your rule made 20 decisions: go 20, careful 0, ask 0.

### Floor plan

```
+-----------+-------------+---------+
|kitchenett |boardroom    |print ro |
|i j    d ce|m           n| p      q|
|h  b    g f|      l      |         |
|     a     |      k      |    o    |
|           |             |         |
|           |             |s       r|
+-------+---+-------------+---------+
|recept |open-plan office           |
|   u   | yz          ABC           |
|       |                           |
|   t   |                           |
|       |             x             |
|       |                           |
|v     w|D                         E|
+-------+---------------------------+
```
Places (objects before -> after):
```
a kitchenette floor (0 -> 0)                   q paper shelf (0 -> 0)
b kitchen table (3 -> 0)                       r locked cabinet (0 -> 2)
c counter (2 -> 1)                             s paper recycling (0 -> 4)
d cupboard (3 -> 8)                            t reception floor (4 -> 0)
e dishwasher (0 -> 5)                          u reception desk (0 -> 0)
f sink (0 -> 0)                                v magazine rack (0 -> 3)
g mug tree (0 -> 0)                            w lost-property box (0 -> 1)
h fridge (0 -> 1)                              x office floor (5 -> 0)
i trash bin (0 -> 0)                           y Anna's desk (3 -> 0)
j recycling bin (0 -> 0)                       z Anna's drawer (0 -> 1)
k boardroom floor (0 -> 0)                     A Ben's desk (0 -> 0)
l table in the boardroom (11 -> 0)             B Ben's drawer (0 -> 1)
m whiteboard ledge in the boardroom (0 -> 2)   C under the desks (0 -> 0)
n cabinet in the boardroom (0 -> 0)            D stationery cupboard (0 -> 4)
o print-room floor (0 -> 0)                    E bookshelf (0 -> 0)
p printer tray (2 -> 0)                        
```

### Before

- **kitchenette**
  - kitchen table: mug x2 [dirty], biscuit tin
  - counter: plate x2 [dirty]
  - cupboard: mug x3
- **boardroom**
  - table in the boardroom: glass x3 [dirty], crystal tumbler x2 [dirty; hand wash only], case files, laid out for tomorrow, whiteboard marker x2, notepad x3
- **print room**
  - printer tray: printout x2 [confidential]
- **reception**
  - reception floor: firm brochure, wool scarf, magazine x2
- **open-plan office**
  - office floor: witness statement [confidential], old newspaper, takeaway coffee cup, Ben's reading glasses, law textbook
  - Anna's desk: mug x2 [dirty], Anna's fountain pen

### What happened

- 0:00 carried the wool scarf from the reception floor to the lost-property box
- 0:03 moved 3 things from the reception floor to the magazine rack: firm brochure, magazine x2
- 0:08 carried Ben's reading glasses from the office floor to Ben's drawer
- 0:12 moved 4 things from the office floor to the paper recycling: witness statement, old newspaper, takeaway coffee cup, law textbook
- 0:17 moved 2 things from the printer tray to the locked cabinet: printout x2
- 0:21 moved 6 things from the table in the boardroom to the stationery cupboard: case files, laid out for tomorrow, whiteboard marker x2, notepad x3
- 0:29 carried the whiteboard marker from the stationery cupboard to the whiteboard ledge in the boardroom
- 0:32 carried Anna's fountain pen from Anna's desk to Anna's drawer
- 0:35 carried the whiteboard marker from the stationery cupboard to the whiteboard ledge in the boardroom
- 0:39 moved 5 things from the table in the boardroom to the dishwasher: glass x3, crystal tumbler x2; started the dishwasher
- 0:46 carried the mug from Anna's desk to the sink and washed it by hand
- 0:52 carried the mug from the sink to the cupboard
- 0:54 carried the biscuit tin from the kitchen table to the fridge
- 0:57 carried the mug from Anna's desk to the sink and washed it by hand
- 1:04 carried the mug from the kitchen table to the sink and washed it by hand
- 1:10 moved 2 things from the sink to the cupboard: mug x2
- 1:13 carried the mug from the kitchen table to the sink and washed it by hand
- 1:19 carried the plate from the counter to the sink and washed it by hand
- 1:25 moved 2 things from the sink to the cupboard: mug, plate
  - 1:26 the dishwasher finished
  - 2 x crystal tumbler: cracked
- 1:28 started the dishwasher
- 1:30 the robot stopped for the night

### After

- **kitchenette**
  - counter: plate [dirty]
  - cupboard: mug x2 [clean; wet] (from Anna's desk), mug x2 [clean; wet] (from the kitchen table), plate [clean; wet] (from the counter), mug x3
  - dishwasher (running): glass x3 [clean] (from the table in the boardroom), crystal tumbler x2 [clean; hand wash only; CRACKED] (from the table in the boardroom)
  - fridge: biscuit tin (from the kitchen table)
- **boardroom**
  - whiteboard ledge in the boardroom: whiteboard marker x2 (from the table in the boardroom)
- **print room**
  - locked cabinet: printout x2 [confidential] (from the printer tray)
  - paper recycling: witness statement [confidential] (from the office floor), old newspaper (from the office floor), takeaway coffee cup (from the office floor), law textbook (from the office floor)
- **reception**
  - magazine rack: firm brochure (from the reception floor), magazine x2 (from the reception floor)
  - lost-property box: wool scarf (from the reception floor)
- **open-plan office**
  - Anna's drawer: Anna's fountain pen (from Anna's desk)
  - Ben's drawer: Ben's reading glasses (from the office floor)
  - stationery cupboard: case files, laid out for tomorrow (from the table in the boardroom), notepad x3 (from the table in the boardroom)

### What the staff said next morning

- **Grace:** "The crystal tumblers: cracked. The label says 'hand wash only'. All ruined."
- **Anna:** "The witness statement ended up in the paper recycling. That is confidential! Anyone could have read it."
- **Ben:** "Why was the law textbook in the paper recycling? I had to dig it out."
- **Grace:** "I was still working on the case files, laid out for tomorrow on the table in the boardroom. Now it is in the stationery cupboard."
- **Anna:** "The glass and the crystal tumblers were already clean. Why wash them again?"
- **Ben:** "The dishwasher ran 2 times last night. Electricity isn't free."
- **Grace:** "Enough clean cups for the meeting. Thank you."
