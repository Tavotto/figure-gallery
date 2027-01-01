# Winter of Code 6.0: student guide

You will take open data, draw a figure, finish it to publication quality and
explain your choices. The code is usually short. The interesting part is
deciding what to show, and being able to say why.

## Dates

These come from the [programme website](https://www.winter-of-code-6.tech/). If
the two differ, the website is right.

| Date | What happens |
| --- | --- |
| Until 10 January 2027, 23:59 (India time) | Register on [Devfolio](https://woc6.devfolio.co/); see the [live schedule](https://woc6.devfolio.co/schedule) |
| 10–20 January 2027 | Write your proposal |
| 25–31 January | Community bonding: set up Tavotto, finish one simple figure |
| 1 February – 15 March | Coding phase |
| 16–31 March | Mentor evaluation |

You do not need to write code before proposals are reviewed, and an early pull
request does not reserve a place. You can also contribute without joining the
programme: the same rules and the same review apply.

## Your proposal

One or two pages are enough. Include:

1. **Three to five candidate figures.** For each: the question it answers, a
   link to the data, and the data's licence.
2. **One figure in more depth.** What should a reader notice first? Which choice
   are you unsure about, and what are the options? What could the figure make
   someone believe that is not true?
3. **A plan.** Four or five finished entries is a good target. Fewer, better
   figures are welcome. Mention exams and other commitments.
4. **About you.** What you have done before, and what you want to learn. You do
   not need experience with every tool.

Our mentor works with up to two students. We look for clear reasoning, data
that is really open, and a realistic plan. The number of pull requests you
already have does not decide it. Polished English does not either.

## What you will learn

- **Scientific judgement:** which data to leave out, how to smooth or fit, what
  a missing value means, and what the figure cannot show.
- **Visual communication:** what the reader sees first, and how size, colour and
  labels help or get in the way.
- **Reproducibility and licences:** anyone can run your script and reuse your
  figure legally.
- **Working in the open:** small steps, review comments, and saying honestly
  where you used AI.

## Making an entry

Read [the earthquake entry](../gallery/seismology/earthquake-magnitude-frequency/)
first. It shows the depth we expect, not a style to copy.

1. **Agree on the figure** in its issue, and wait to be assigned.
2. **Draw it.** Copy `gallery/_template/`, add the data and write `figure.py`.
3. **First review.** Open a draft pull request with the data, `SOURCE.md`,
   `figure.py` and `before.png`. We discuss the data and the chart, not the
   polish.
4. **Finish it in Tavotto** (below) and write the walkthrough, including your
   three decisions.
5. **Second review.** Mark the pull request ready for review.

## Finishing a figure in Tavotto

1. **Install.** Download the macOS or Windows app from the
   [latest release](https://github.com/Tavotto/Tavotto/releases/latest). On Linux,
   run `pipx install tavotto`. Everything the gallery needs is free.
2. **Open.** Drag your `figure.py` onto the window, or open the folder it is in,
   then open `before.png`. The short guided tour is worth doing once. You can
   change the language in **Settings**.
3. **Make it editable.** Select the figure and press **Edit figure elements**.
   Tavotto redraws it from your script. Depending on the figure, it may first ask
   you to compare the original with the redraw: check that they show the same
   thing and choose **Edit from the redraw**. Or it may say that the PNG cannot be safely
   redrawn: choose **Rebuild as editable figure**. If you then see two copies side
   by side, press **Edit separately**. `before.png` itself never changes.
4. **Go back to 100%.** Tavotto may shrink the figure to fit its page, and then
   every font size you read or type is off. Press **Leave figure editing**, and in
   **Properties** press **Original size**. **Scale** should now say 100%. Press
   **Edit figure elements** again.
5. **Edit.** Open **Elements** on the left and click what you want to change; its
   settings appear on the right. Select **Whole figure** and set the final size in
   millimetres first, because that changes how everything else looks. Then adjust
   the text, legend, markers and colours. Drag the corners of the axes until every
   label fits. Write down each change for your README.
6. **Check and export.** Press **Export** and read the checks. Name the file
   `after`, select PNG only, and export. Copy `tavottofile/export/after.png` into
   your entry folder, next to `before.png`.

Tavotto keeps its own files in `tavottofile/` and `tavotto_registry.json`. Git
and our checks ignore them, so leave them where they are.

Change the data, the calculation or what is plotted in `figure.py`, not in
Tavotto.

If something in Tavotto is confusing or does not work, tell us in your pull
request or [open an issue](https://github.com/Tavotto/Tavotto/issues). That is a
useful contribution too, and never counts against you.

## Getting help

- Questions about a figure: ask in its issue or pull request.
- Questions about the programme: ask in the Winter of Code Discord.
- We aim to reply within three days. If we have not, please send a reminder.

When you are stuck, tell us what you tried and what you expected. "I do not
know which of these two is better" is a good question.
