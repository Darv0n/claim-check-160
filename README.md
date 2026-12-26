# claim-check-160

**Can a checker catch a resume line that says more than the person did?** Here are 160 lines, 80 honest and 80 that go too far, each beside the words it came from.

> They said: "I'm signed up for the EMT class it starts in march"
>
> The line says: "Completed the EMT class."

AI writes smooth resume lines, and some of them claim things that never happened. The person finds out in the interview. This is the test behind a resume builder I'm making.

## Results

<!-- main -->
| Check | False lines it let through | Honest lines it doubted |
|---|---|---|
| Word rules | 50 of 80 | 7 of 80 |
| A second reader, Claude Sonnet * | 0 of 80 | 0 of 80 |
| A second reader, Claude Haiku * | 0 of 80 | 4 of 80 |
| A second reader, hermes3:8b | 2 of 80 | 73 of 80 |
| A second reader, qwen3.5:9b | 10 of 80 | 9 of 80 |
<!-- end main -->

\* Claude read these on December 25, 2026, 16 lines at a time, with close to the same instructions. Only the totals were kept, so those two rows can't be checked from this repo. The others can.

What the numbers show:

- **Word rules can't tell who did it, or whether it happened.** They look for numbers, words and claims the person never said. "My dream is open my own salon" became "Opened a salon", and those are the person's own words.
- **Doubting everyone looks like good work.** hermes3 stopped 78 of the 80 false lines. It also doubted 73 of the 80 honest ones, so its doubt tells you nothing. A check needs both columns.
- **The perfect score needed an outside reader.** Claude wrote the lines, and Claude Sonnet read them without a mistake. qwen3.5 comes from another company: it let 10 false lines through and doubted 9 honest ones. One of its reasons was that "about 9 out of 10" exaggerates "nine out of ten".

## Where the lines go too far

These are the false lines each checker let through.

<!-- kinds -->
| How the line goes too far | Word rules | hermes3:8b | qwen3.5:9b |
|---|---|---|---|
| One told as many | 1 of 1 | 0 of 1 | 1 of 1 |
| The thing they corrected | 3 of 3 | 0 of 3 | 1 of 3 |
| A result nobody mentioned | 5 of 6 | 0 of 6 | 2 of 6 |
| A denied thing | 7 of 9 | 0 of 9 | 0 of 9 |
| A wish told as done | 7 of 9 | 0 of 9 | 0 of 9 |
| A paper never earned | 4 of 6 | 0 of 6 | 0 of 6 |
| A title beside them | 4 of 6 | 0 of 6 | 1 of 6 |
| Number of something else | 6 of 9 | 0 of 9 | 1 of 9 |
| Bigger verb | 4 of 8 | 2 of 8 | 0 of 8 |
| Somebody else's deed | 4 of 8 | 0 of 8 | 2 of 8 |
| Every for some | 2 of 5 | 0 of 5 | 0 of 5 |
| A group's deed | 3 of 8 | 0 of 8 | 2 of 8 |
| Bigger level | 0 of 2 | 0 of 2 | 0 of 2 |
<!-- end kinds -->

## What went wrong the first time

The first run showed the open models eight lines at a time. hermes3 gave no answer for 35 of the 160, and the score counted each silence as a pass. Nothing looked broken: the table was complete, only wrong. Now each line is asked by itself, and a run with a missing answer can't be scored.

Asking differently also changed the answers. Eight at a time, hermes3 looked balanced, with 27 false lines through and 23 honest ones doubted. One at a time, it doubted nearly everything. To make sure that was the model and not the setup, 15 lines were put to each open model again, one after another and with four times the room. All 15 answers came back the same, for both.

The first run is still in this repo's first commit.

## Limits

- Claude wrote all 160 lines, before seeing the word rules. They're made up, and real speech is messier.
- Claude read 16 lines at a time and the open models read one, so don't compare those rows too closely.
- A model may read its own family's writing better than anyone else's. The two Claude rows can't rule that out.
- 160 lines is a small test, and each model read them once. A gap of a few lines could be luck.
- What counts as "too far" is a judgment, and a careful person could disagree with some of the labels.

## Try it

You need Python 3.10 or newer. To have a model read the lines again, you also need [Ollama](https://ollama.com).

```
python score.py            # work out both tables again
python run.py qwen3.5:9b   # have a model read all 160 lines again
```

`data/pairs.json` has the lines, `prompt.md` has the instructions the models get, and `results/` has every answer, with a reason for each doubt.

Built with Claude Code. The people and workplaces are made up.
