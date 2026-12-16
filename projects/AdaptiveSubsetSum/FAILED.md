# Rejected shortcuts

- **One monotone threshold crossing.** With width 8 and cap 200, items
  33,30,24,4,31,32,2,1 have (runs, occupied words) after items 5–8 equal to
  (19,11), (12,14), (18,14), (6,16). The smaller size changes three times.
  The regression is in pilot.py.
- **Use XOR to combine both copies.** S = {0,1} and x = 1 lose the sum 1.
  Only the contributions within a single translated copy are disjoint.
- **Smaller state predicts lower elapsed time.** All five measured instances
  lost to the best fixed choice, even the designed switch case. The initial
  implementation also lost all five before removing unnecessary packed
  truncations. On the final dense case runs used fewer units than packed
  words and took much longer.
- **A finite set of item values suffices.** [2,2] reaches 4. Deduplicating
  values before DP loses the second occurrence.

- **Assume existing shift APIs charge compressed size throughout.**
  JavaEWAH's arithmetic processes fills in bulk, yet its output reservation
  also scales with the word offset. The [source review](REVIEW.md)
  gives an example and a separate fixed-counter obstruction.
