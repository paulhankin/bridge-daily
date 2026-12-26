# Writing a report

The site reads like a good bridge journal: a reporter who was in the room, knows the game, and enjoys it.

## Whose story it is

**Our players are always the heroes.** Tell the match from the side of Rachel, Rafael, Ramona and Raj, win or lose. Follow their plans and problems, and give the reader their hand to look at first (`{hand 3 north}`). When they lose a board, it is a setback in their story: say what they were up against, and be fair about it.

Heroes, not saints. The facts stay exactly as they were:

- Scores, bids and cards are as in `match.json`. Never invent a trick, a remark that settles an argument, or a reason a contract failed.
- If ours went wrong, say so. If the other side did well, say so.
- What a player "thought" is the writer's reading of the cards. Keep it to what that player could see.
- Say "could have been beaten" or "was cold" only if `notes.py` bears it out (its double-dummy tables and the cards marked with a cost), or a line can be shown trick by trick. A cost seen with all four hands in view is not always a mistake at the table: say which it was.

## The people

Ours: Rachel (North) and Rafael (South) in the Open Room; Ramona (West) and Raj (East) in the Closed Room. The visitors, in the same order of seats, are in `tools/cards.py`. They are invented; never use a real player's name. Refer to a player by name rather than by pronoun.

## Shape

- `title`: specific to the match, such as a card, a contract or a turn of events. `deck`: one or two sentences with the result in them.
- An opening of two or three paragraphs that says what kind of match it was.
- The boards in order. The two or three that decided the match get most of the space, with a `{position}` where the play turns. Flat boards get a paragraph.
- The `{scorecard}`, then a short closing on what the match turned on.

## Style

British spelling. Tens are `10`. Suits are the symbols: `♠♥♦♣`, a card is `♠A`, a contract is `4♠` or `3NT`. Explain a convention in a few words the first time it comes up. Plain sentences and dry wit; no clichés, no padding, no exclamation marks.

The format of the file, and the marks for diagrams and tables, are in `FORMAT.md`.
