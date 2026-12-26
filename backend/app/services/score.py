"""Parsing and checking tennis scores such as "6-4 3-6 7-6(5)"."""

import re

SETS_TO_WIN = {"one_set": 1, "best_of_3": 2, "best_of_5": 3}
MAX_SETS = {"one_set": 1, "best_of_3": 3, "best_of_5": 5}

_SET = re.compile(r"(\d{1,2})[-:](\d{1,2})(?:\((\d{1,2})\))?")


def parse_score(text: str) -> list[tuple[int, int, int | None]]:
    """Return (player games, opponent games, tie-break) for each set."""
    sets = []
    for part in text.replace(",", " ").split():
        found = _SET.fullmatch(part)
        if not found:
            raise ValueError(f'cannot read set "{part}"; use a format like 6-4 3-6 7-6(5)')
        own, other, tiebreak = found.groups()
        sets.append((int(own), int(other), int(tiebreak) if tiebreak else None))
    if not sets:
        raise ValueError("score is empty")
    return sets


def format_score(sets: list[tuple[int, int, int | None]]) -> str:
    return " ".join(
        f"{own}-{other}" + (f"({tiebreak})" if tiebreak is not None else "")
        for own, other, tiebreak in sets
    )


def check_score(score: str, match_format: str, result: str) -> None:
    """Reject scores that contradict the format or the result.

    Unfinished sets are allowed because a match can end by retirement. A set
    counts as finished only when one side has at least 6 games.
    """
    sets = parse_score(score)
    if match_format in MAX_SETS and len(sets) > MAX_SETS[match_format]:
        raise ValueError(f"too many sets for {match_format}")
    needed = SETS_TO_WIN.get(match_format)
    if needed is None:
        return
    finished = [(own, other) for own, other, _ in sets if max(own, other) >= 6]
    won = sum(own > other for own, other in finished)
    lost = sum(other > own for own, other in finished)
    if result == "win" and lost >= needed:
        raise ValueError("the score shows a loss, but the result is win")
    if result == "loss" and won >= needed:
        raise ValueError("the score shows a win, but the result is loss")
