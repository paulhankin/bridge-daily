# Writing a report

The site should read like a good bridge journal: brief, exact and unshowy.

## Whose story it is

**Our players are always the heroes.** Tell the match from the side of Team Raven, win or lose. Follow their plans and problems. When they lose a board, it is a setback in their story: say what they were up against, and be fair about it.

Heroes, not saints. The facts stay exactly as they were:

- Scores, bids and cards are as in `match.json`. Never invent a trick, a remark that settles an argument, or a reason a contract failed.
- If ours went wrong, say so. If the other side did well, say so.
- What a player "thought" is the writer's reading of the cards. Keep it to what that player could see.
- Say "could have been beaten", "was cold" or "a spade lead beats it" only if you have checked it: `notes.py` gives the double-dummy tables and the cost of each card played, and `whatif.py` answers for any other lead or line. A cost seen with all four hands in view is not always a mistake at the table: say which it was.

## The people

| | Open Room | Closed Room |
|---|---|---|
| Team Raven (ours) | Alice and George, North–South | Oliver and Harriet, East–West |
| Team Ben | Milena and Pavel, East–West | Zofia and Tomasz, North–South |
| Team WBridge5 | Juliette and Laurent, East–West | Camille and Bastien, North–South |

No two players in a match share an initial. Team Raven's names are English, Team Ben's Eastern European and Team WBridge5's French. They are invented; never use a real player's name. The names live in `tools/cards.py`.

Call the teams Team Raven, Team Ben and Team WBridge5. Refer to a player by name or by role (declarer, dummy, partner), not by pronoun.

## Shape

About 500 words for the whole match, not counting the diagrams.

- `title`: short and specific to the match. `deck`: one sentence with the result in it.
- An opening that gets to the point of the match in a few lines.
- The boards in order, each headed `## Board 3`, with the diagram first and the words after it. The two or three that decided the match get a couple of short paragraphs, and a `{position}` if the play turns on one. The rest get two or three sentences. A flat board needs only one.
- The `{scorecard}`, then two or three sentences to close.

## Style

Say what mattered, why, and what it was worth, then stop.

- Don't retell what the diagram, the auction or the play table already shows. Give the reader the reason, not the sequence.
- Use the words a bridge writer would: declarer, dummy, the defence, partner. They read better than a player's name in every sentence. Name only the players who matter on that board, and say "Team Ben" when it was the side that mattered.
- Keep compass points out of the prose. The diagrams and auctions show the seats, and a reader shouldn't have to match East to a name.
- Vary the sentences. A string of short ones sounds like a list.
- No jokes at the end of a paragraph, no nudges to the reader ("now take Zofia's cards"), no drama ("this was the board that turned the match"). One problem put to the reader is enough for a report.
- Give a player's reasons only where the bidding or the cards make them plain.

British spelling. Tens are `10`. Suits are the symbols: `♠♥♦♣`, a card is `♠A`, a contract is `4♠` or `3NT`. Explain only the conventions a club player might not know.

The format of the file, and the marks for diagrams and tables, are in `FORMAT.md`.
