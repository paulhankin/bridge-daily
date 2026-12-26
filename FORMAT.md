# The report format

A report is a plain text file, `matches/DATE/report.md`. It holds words and marks, and nothing about how they look: `tools/build.py` turns every report into HTML, and `site/style.css` styles them all. To change how all the reports look, change one of those two and run `python3 tools/build.py`.

Hands, auctions, results and scores are never typed in. A mark names a board, and the build takes the facts from `match.json` beside the report.

    title: The Ten of Diamonds
    deck: One or two sentences under the title, with the result in them.
    ---
    The opening paragraph. Lines may be broken anywhere;
    a blank line ends the paragraph.

    ## Board 3: A heading

    What would you bid as Rachel?

    {hand 3 north}

    Rachel tried 4♠, and the ♦10 was led.

    {board 3}

    {position 3 open 7}

    {scorecard}

## The heading

`title` and `deck`, one to a line, then a line `---`. Both are needed.

## Words

| Write | For |
|---|---|
| `*word*` | italics |
| `**word**` | bold |
| `"word"`, `'word'`, `it's` | curly quotes and apostrophes |
| `♠ ♥ ♦ ♣`, or `!S !H !D !C` | the suits, in their colours: `4♠` is a contract, `♠4` a card. Tens are `10` |
| `## words` | a heading |
| `> words` | an aside, set apart |

HTML is not passed through: `<` is just a character.

## Marks

Each stands alone, as a paragraph of its own.

| Mark | Shows |
|---|---|
| `{board 3}` | board 3: the diagram, both auctions, both results, the swing, and the play to unfold. Each board must appear exactly once |
| `{hand 3 north}` | one hand on a line, for a problem put to the reader |
| `{auction 3 open}` | one auction by itself (`open` or `closed`) |
| `{position 3 open 7}` | the cards left in that room after seven tricks |
| `{scorecard}` | the whole match in a table. Must appear exactly once |

A mistake in a report stops the build and names the line.
