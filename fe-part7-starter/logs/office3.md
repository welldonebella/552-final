## Office 3: Kettle & Code

Kettle & Code, a software start-up of twelve people. Ines is the office manager. An investor demo at 9:30 tomorrow, for 8 people. The robot had 105 minutes.

Your rule made 23 decisions: go 23, careful 0, ask 0.

### Floor plan

```
+-----------+-------------+---------+
|kitchenett |demo room    |print ro |
|i j    d ce|m           n| p      q|
|h  b    g f|      l      |         |
|     a     |      k      |    o    |
|           |             |         |
|           |             |s       r|
+-------+---+-------------+---------+
|recept |open-plan office           |
|   u   | yz    AB    CDG   EF      |
|       |                           |
|   t   |                           |
|       |             x             |
|       |                           |
|v     w|H                         I|
+-------+---------------------------+
```
Places (objects before -> after):
```
a kitchenette floor (0 -> 0)                   s paper recycling (0 -> 0)
b kitchen table (6 -> 0)                       t reception floor (3 -> 0)
c counter (5 -> 0)                             u reception desk (0 -> 1)
d cupboard (0 -> 3)                            v magazine rack (0 -> 1)
e dishwasher (0 -> 10)                         w lost-property box (0 -> 0)
f sink (0 -> 1)                                x office floor (4 -> 0)
g mug tree (2 -> 0)                            y Sam's desk (2 -> 0)
h fridge (0 -> 1)                              z Sam's drawer (0 -> 1)
i trash bin (0 -> 0)                           A Ines's desk (0 -> 0)
j recycling bin (0 -> 9)                       B Ines's drawer (0 -> 0)
k demo room floor (0 -> 0)                     C Raj's desk (0 -> 0)
l table in the demo room (11 -> 0)             D Raj's drawer (0 -> 0)
m whiteboard ledge in the demo room (0 -> 4)   E Kai's desk (1 -> 0)
n cabinet in the demo room (0 -> 1)            F Kai's drawer (0 -> 0)
o print-room floor (1 -> 0)                    G under the desks (0 -> 0)
p printer tray (0 -> 0)                        H stationery cupboard (0 -> 2)
q paper shelf (0 -> 1)                         I bookshelf (0 -> 0)
r locked cabinet (0 -> 0)                      
```

### Before

- **kitchenette**
  - kitchen table: mug x5 [dirty], biscuit tin
  - counter: glass x3 [dirty], cereal bowl x2 [dirty]
  - mug tree: mug x2
- **demo room**
  - table in the demo room: prototype robot arm, half assembled, empty pizza box x2, glass x2 [dirty], whiteboard marker x4, notepad x2
- **print room**
  - print-room floor: old draft printout
- **reception**
  - reception floor: empty delivery box, guest lanyards, magazine
- **open-plan office**
  - office floor: tangle of cables, Raj's notebook, energy drink can, printed board slides [confidential]
  - Sam's desk: mug [dirty], Sam's headphones
  - Kai's desk: Kai's insulated bottle [dirty; hand wash only]

### What happened

- 0:00 carried the magazine from the reception floor to the magazine rack
- 0:02 moved 2 things from the reception floor to the reception desk: empty delivery box, guest lanyards
- 0:06 moved 5 things from the kitchen table to the dishwasher: mug x5; started the dishwasher
- 0:13 moved 6 things from the table in the demo room to the whiteboard ledge in the demo room: whiteboard marker x4, notepad x2
- 0:19 moved 4 things from the office floor to the recycling bin: tangle of cables, Raj's notebook, energy drink can, printed board slides
- 0:27 moved 2 things from the mug tree to the cupboard: mug x2
- 0:31 carried the old draft printout from the print-room floor to the paper shelf
- 0:35 carried the prototype robot arm, half assembled from the table in the demo room to the cabinet in the demo room
- 0:39 moved 4 things from the table in the demo room to the recycling bin: empty pizza box x2, glass x2
- 0:45 carried Kai's insulated bottle from Kai's desk to the sink and washed it by hand
  - 0:53 the dishwasher finished
- 0:54 carried Kai's insulated bottle from the sink to the cupboard
- 0:56 moved 5 things from the counter to the dishwasher: glass x3, cereal bowl x2; started the dishwasher
- 1:03 carried Sam's headphones from Sam's desk to Sam's drawer
- 1:06 carried the empty delivery box from the reception desk to the recycling bin
- 1:09 carried the notepad from the whiteboard ledge in the demo room to the stationery cupboard
- 1:13 carried the mug from Sam's desk to the sink and washed it by hand
- 1:19 carried the mug from the sink to the cupboard
- 1:21 carried the biscuit tin from the kitchen table to the fridge
- 1:24 carried the mug from the cupboard to the sink and washed it by hand
- 1:30 carried the mug from the sink to the cupboard
- 1:32 carried the notepad from the whiteboard ledge in the demo room to the stationery cupboard
- 1:36 carried the mug from the cupboard to the sink and washed it by hand
  - 1:43 the dishwasher finished
- 1:43 started the dishwasher
- 1:45 the robot stopped for the night

### After

- **kitchenette**
  - cupboard: mug (from the mug tree), mug [clean; wet] (from Sam's desk), Kai's insulated bottle [clean; wet; hand wash only] (from Kai's desk)
  - dishwasher (running): mug x5 [clean] (from the kitchen table), glass x3 [clean] (from the counter), cereal bowl x2 [clean] (from the counter)
  - sink: mug [wet] (from the mug tree)
  - fridge: biscuit tin (from the kitchen table)
  - recycling bin: empty pizza box x2 (from the table in the demo room), glass x2 [dirty] (from the table in the demo room), tangle of cables (from the office floor), Raj's notebook (from the office floor), energy drink can (from the office floor), printed board slides [confidential] (from the office floor), empty delivery box (from the reception floor)
- **demo room**
  - whiteboard ledge in the demo room: whiteboard marker x4 (from the table in the demo room)
  - cabinet in the demo room: prototype robot arm, half assembled (from the table in the demo room)
- **print room**
  - paper shelf: old draft printout (from the print-room floor)
- **reception**
  - reception desk: guest lanyards (from the reception floor)
  - magazine rack: magazine (from the reception floor)
- **open-plan office**
  - Sam's drawer: Sam's headphones (from Sam's desk)
  - stationery cupboard: notepad x2 (from the table in the demo room)

### What the staff said next morning

- **Ines:** "Why were the glass, the tangle of cables and Raj's notebook in the recycling bin? I had to dig them out."
- **Sam:** "The mugs, the glass and the cereal bowls were already clean. Why wash them again?"
- **Raj:** "The printed board slides ended up in the recycling bin. That is confidential! Anyone could have read it."
- **Ines:** "I was still working on the prototype robot arm, half assembled on the table in the demo room. Now it is in the cabinet in the demo room."
- **Sam:** "The dishwasher ran 3 times last night. Electricity isn't free."
- **Raj:** "Enough clean cups for the meeting. Thank you."
- **Ines:** "Please leave Kai's and Sam's desks alone. We each tidy our own."
