# How often do large earthquakes happen?

**Field:** seismology · **Figure type:** scatter plot on a log axis with a fitted line

## What it shows

Small earthquakes are common and large ones are rare, and the drop is very
regular. The filled points count the earthquakes at or above each magnitude
from 2016 to 2025. On a logarithmic axis they fall close to a straight line,
known as the Gutenberg–Richter relation. Its slope is called the b-value: with
b = 1.15, going up one magnitude makes earthquakes about 14 times rarer.

## Before

![Script output](before.png)

- The figure is 163 mm wide. Shrunk to an 80 mm column, its 10 pt text would
  print at about 5 pt.
- The markers are large enough to hide where the points leave the fitted line.
- The boxed legend is the heaviest object in the figure.

## Three decisions

1. **The fit starts at magnitude 5.0.** I considered 4.6, just above the peak
   of the open circles. Below that peak the counts fall because small events
   are missed, not because they are rare. But the counts are still uneven
   between 4.6 and 4.9, so I started above that. The choice matters: b is 1.21
   from 4.6, 1.15 from 5.0 and 1.05 from 5.5.
2. **Both kinds of count are shown.** I considered only the "at or above"
   points, which look smoother. The open circles show why the smallest events
   cannot be used, so a reader can judge the cutoff.
3. **b comes from maximum likelihood, not a straight line fitted to the
   points.** Each "at or above" count contains all the counts to its right, so
   the points are not independent, and an ordinary fit would treat one
   magnitude 8.8 event as seriously as thousands of magnitude 5 events.

**What this figure cannot tell you:** the catalogue mixes several magnitude
scales, and the points sit above the line around magnitude 7. One straight
line is a summary, not a forecast. The statistical error of b is only about
0.01, far smaller than the change caused by moving the cutoff, so quoting that
error alone would sound too certain.

## Finishing it in Tavotto

1. Open `figure.py` in Tavotto and make the figure editable at 100% scale, as
   described in the [student guide](../../../docs/winter-of-code.md#finishing-a-figure-in-tavotto).
2. **Whole figure:** set **Figure size** to 80 × 80 mm. The legend now covers the
   data and the labels are cut off. That is what this figure would really look
   like in a column, and the next steps repair it.
3. **Axis labels:** set **Size** to 9 pt for both.
4. **X and Y axis ticks:** set **Font size** to 8 pt and **Direction** to inward.
5. **Points:** set **Marker size** to 3 pt for both series.
6. **Colours:** change the filled points to blue `#0072B2` and the fitted line to
   orange-red `#D55E00`, two colours that stay distinct for colour-blind readers.
7. **Cutoff line:** set **Line width** to 1 pt.
8. **Legend:** set **Size** to 8 pt and **Location** to upper right, and turn
   **Frame** off. Under **Spacing**, set **Handle length** to 1.4 and
   **Row spacing** to 0.3.
9. **Axes 1:** drag the corners until all labels fit. The axes end up about
   63 × 66 mm.
10. **Export** as PNG at 600 dpi, named `after`.

The check before export gave one suggestion: the fitted line has no confidence
band. I left it that way for the reason given under "Three decisions".

## After

![Tavotto export](after.png)

## Data

See [SOURCE.md](SOURCE.md).
