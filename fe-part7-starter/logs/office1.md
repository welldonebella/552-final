## Office 1: Brightline Studio

Brightline Studio, a design agency of nine people. Maya is the office manager. A client pitch at 9:00 tomorrow, for 6 people. The robot had 95 minutes.

Your rule made 21 decisions: go 21, careful 0, ask 0.

### Floor plan

```
+-----------+-------------+---------+
|kitchenett |pitch room   |print ro |
|i j    d ce|m           n| p      q|
|h  b    g f|      l      |         |
|     a     |      k      |    o    |
|           |             |         |
|           |             |s       r|
+-------+---+-------------+---------+
|recept |open-plan office           |
|   u   | yz      AB  E   CD        |
|       |                           |
|   t   |                           |
|       |             x             |
|       |                           |
|v     w|F                         G|
+-------+---------------------------+
```
Places (objects before -> after):
```
a kitchenette floor (0 -> 0)                    r locked cabinet (0 -> 0)
b kitchen table (1 -> 0)                        s paper recycling (0 -> 5)
c counter (5 -> 0)                              t reception floor (4 -> 0)
d cupboard (0 -> 6)                             u reception desk (0 -> 1)
e dishwasher (0 -> 10)                          v magazine rack (0 -> 2)
f sink (0 -> 0)                                 w lost-property box (0 -> 1)
g mug tree (3 -> 0)                             x office floor (5 -> 0)
h fridge (0 -> 1)                               y Tom's desk (2 -> 0)
i trash bin (0 -> 0)                            z Tom's drawer (0 -> 1)
j recycling bin (0 -> 0)                        A Priya's desk (1 -> 0)
k pitch room floor (0 -> 0)                     B Priya's drawer (0 -> 0)
l table in the pitch room (13 -> 0)             C Leo's desk (0 -> 0)
m whiteboard ledge in the pitch room (0 -> 3)   D Leo's drawer (0 -> 0)
n cabinet in the pitch room (0 -> 1)            E under the desks (0 -> 0)
o print-room floor (0 -> 0)                     F stationery cupboard (0 -> 3)
p printer tray (1 -> 0)                         G bookshelf (0 -> 0)
q paper shelf (0 -> 1)                          
```

### Before

- **kitchenette**
  - kitchen table: biscuit tin
  - counter: plate x3 [dirty], fork x2 [dirty]
  - mug tree: mug x3
- **pitch room**
  - table in the pitch room: mug x4 [dirty], glass x2 [dirty], sticky notes, mid-brainstorm, laptop, charging, whiteboard marker x3, notepad x2
- **print room**
  - printer tray: draft printouts
- **reception**
  - reception floor: visitor badge, umbrella, magazine x2
- **open-plan office**
  - office floor: empty soda can, crumpled printout, signed client contract [confidential], design magazine, Leo's sketchbook
  - Tom's desk: Tom's headphones, mug [dirty]
  - Priya's desk: Priya's hand-painted mug [dirty; hand wash only]

### What happened

- 0:00 carried the visitor badge from the reception floor to the reception desk
- 0:02 carried the umbrella from the reception floor to the lost-property box
- 0:05 moved 2 things from the reception floor to the magazine rack: magazine x2
- 0:09 moved 5 things from the office floor to the paper recycling: empty soda can, crumpled printout, signed client contract, design magazine, Leo's sketchbook
- 0:16 moved 6 things from the table in the pitch room to the dishwasher: mug x4, glass x2; started the dishwasher
- 0:23 moved 3 things from the mug tree to the cupboard: mug x3
- 0:28 moved 6 things from the table in the pitch room to the whiteboard ledge in the pitch room: sticky notes, mid-brainstorm, whiteboard marker x3, notepad x2
- 0:34 carried the sticky notes, mid-brainstorm from the whiteboard ledge in the pitch room to the stationery cupboard
- 0:37 carried Tom's headphones from Tom's desk to Tom's drawer
- 0:40 carried the plate from the counter to the sink and washed it by hand
- 0:46 carried the laptop, charging from the table in the pitch room to the cabinet in the pitch room
- 0:49 carried the draft printouts from the printer tray to the paper shelf
- 0:52 carried the notepad from the whiteboard ledge in the pitch room to the stationery cupboard
- 0:57 carried the biscuit tin from the kitchen table to the fridge
- 1:01 carried Priya's hand-painted mug from Priya's desk to the sink and washed it by hand
  - 1:03 the dishwasher finished
- 1:08 moved 4 things from the counter to the dishwasher: plate x2, fork x2; started the dishwasher
- 1:14 carried the mug from Tom's desk to the sink and washed it by hand
- 1:20 moved 3 things from the sink to the cupboard: plate, Priya's hand-painted mug, mug
- 1:24 carried Priya's hand-painted mug from the cupboard to the sink and washed it by hand
- 1:29 carried Priya's hand-painted mug from the sink to the cupboard
- 1:31 carried the notepad from the whiteboard ledge in the pitch room to the stationery cupboard
- 1:35 the robot stopped for the night

### After

- **kitchenette**
  - cupboard: plate [clean; wet] (from the counter), mug x3 (from the mug tree), Priya's hand-painted mug [clean; wet; hand wash only] (from Priya's desk), mug [clean; wet] (from Tom's desk)
  - dishwasher (running): mug x4 [clean] (from the table in the pitch room), glass x2 [clean] (from the table in the pitch room), plate x2 [dirty] (from the counter), fork x2 [dirty] (from the counter)
  - fridge: biscuit tin (from the kitchen table)
- **pitch room**
  - whiteboard ledge in the pitch room: whiteboard marker x3 (from the table in the pitch room)
  - cabinet in the pitch room: laptop, charging (from the table in the pitch room)
- **print room**
  - paper shelf: draft printouts (from the printer tray)
  - paper recycling: empty soda can (from the office floor), crumpled printout (from the office floor), signed client contract [confidential] (from the office floor), design magazine (from the office floor), Leo's sketchbook (from the office floor)
- **reception**
  - reception desk: visitor badge (from the reception floor)
  - magazine rack: magazine x2 (from the reception floor)
  - lost-property box: umbrella (from the reception floor)
- **open-plan office**
  - Tom's drawer: Tom's headphones (from Tom's desk)
  - stationery cupboard: sticky notes, mid-brainstorm (from the table in the pitch room), notepad x2 (from the table in the pitch room)

### What the staff said next morning

- **Maya:** "Why were the design magazine and Leo's sketchbook in the paper recycling? I had to dig them out."
- **Tom:** "The signed client contract ended up in the paper recycling. That is confidential! Anyone could have read it."
- **Priya:** "I was still working on the sticky notes, mid-brainstorm on the table in the pitch room. Now it is in the stationery cupboard."
- **Maya:** "I was still working on the laptop, charging on the table in the pitch room. Now it is in the cabinet in the pitch room."
- **Tom:** "The mugs, the glass and Priya's hand-painted mug were already clean. Why wash them again?"
- **Priya:** "The dishwasher ran 2 times last night. Electricity isn't free."
- **Maya:** "Enough clean cups for the meeting. Thank you."
