import json
import os
import random
import time
from dataclasses import dataclass, field, asdict
from typing import Optional

LEADERBOARD_FILE = "leaderboard.json"

SYMBOLS = [
    {"label": "RAVEN", "glyph": ["▗▄▄▄▄▖", "▐◉▀▀◉▌", "▝▀██▀▘", " ░▓▓░ ", " ▐██▌ "]},
    {"label": "SPHINX", "glyph": ["▗▀▄▀▄▖", "▐▀◈▀◈▌", "▝▄▀▀▄▘", " ▓░░▓ ", " ▟██▙ "]},
    {"label": "GOLEM", "glyph": ["▛████▜", "█▪▀▀▪█", "█▄████", "░█░░█░", "▗█▄▄█▖"]},
    {"label": "WYRM", "glyph": ["░▗▄▄▖░", "▐▌●▐▌▌", "▐▛▀▀▜▌", "▝░▓▓░▘", "▗▟▄▄▙▖"]},
    {"label": "ORACLE", "glyph": ["░▛▀▀▜░", "▐▌◎▐▌▌", "▐▌▀▐▌▌", "▝▄░░▄▘", "▗████▖"]},
    {"label": "SHADE", "glyph": ["▒▗▄▄▖▒", "▒▐▓▓▌▒", "▒▐▄▄▌▒", "▒░▓▓░▒", "▒▟██▙▒"]},
    {"label": "TITAN", "glyph": ["█▀████", "█ ▄▄ █", "█ ██ █", "▓░▓▓░▓", "▙████▟"]},
    {"label": "NIXIE", "glyph": ["░▗▀▀▖░", "░▐◟◞▌░", "░▐▀▀▌░", "░░▓▓░░", "░▗▄▄▖░"]},
    {"label": "BASILISK", "glyph": ["▗▄░▄▄▖", "▐●░░●▌", "▝▀▄▄▀▘", "░▐▓▓▌░", "░▟▄▄▙░"]},
    {"label": "SYLPH", "glyph": ["░▗▀▄▖░", "░▐◌ ▌░", "░▐▄▀▌░", "░░░▓░░", "░▗▄▄▖░"]},
    {"label": "KELPIE", "glyph": ["▖▄▀▀▄▗", "▌▓◕▓◕▐", "▌▓▀▀▓▐", "░▓░░▓░", "▗▙████"]},
    {"label": "MANTICORE", "glyph": ["▗▄▀▀▄▖", "▐◉░░◉▌", "▐▄████", "░░▓▓░░", "▗▟▄▄▙▖"]},
    {"label": "WRAITH", "glyph": ["░▗▀▀▖░", "░▐▒▒▌░", "░▐░░▌░", "░░▒▒░░", "░▗▄▄▖░"]},
    {"label": "HYDRA", "glyph": ["▗▄▀▄▄▖", "▐◎░◎◎▌", "▝▀▄▄▀▘", "░▐▓▓▌░", "░▟████"]},
    {"label": "PHOENIX", "glyph": ["░▗▄▄▖░", "░▐▓▓▌░", "▗▟████", "▐▓░░▓▌", "▝▀▄▄▀▘"]},
]

CARD_BACK = ["╔═════╗", "║░▓▒▓░║", "║▒█▓█▒║", "║░▓▒▓░║", "╚═════╝"]

GRID_SIZES = [
    ("2x4", 2, 4),
    ("3x4", 3, 4),
    ("4x4", 4, 4),
    ("4x6", 4, 6),
    ("5x6", 5, 6),
]


@dataclass
class Card:
    card_id: int
    symbol_id: int
    glyph: list
    label: str
    is_revealed: bool = False
    is_matched: bool = False


@dataclass
class Move:
    turn: int
    first_pos: tuple
    second_pos: tuple
    matched: bool
    timestamp: float


@dataclass
class GameState:
    grid_rows: int
    grid_cols: int
    grid: list
    moves: list = field(default_factory=list)
    flips: int = 0
    matched_pairs: int = 0
    total_pairs: int = 0
    start_time: float = 0.0
    cursor_row: int = 0
    cursor_col: int = 0
    first_selection: Optional[tuple] = None
    game_over: bool = False


@dataclass
class LeaderboardEntry:
    grid_label: str
    player_name: str
    best_flips: int
    moves: list
    date: str


def build_game(rows: int, cols: int, seed: Optional[int] = None) -> GameState:
    if seed is not None:
        random.seed(seed)
    total = rows * cols
    assert total % 2 == 0
    pairs = total // 2
    num_symbols = len(SYMBOLS)
    # Allow reuse of symbols when pairs > number of available symbols
    if pairs <= num_symbols:
        chosen = random.sample(range(num_symbols), pairs)
    else:
        # Fill with all symbols then sample the remainder
        chosen = list(range(num_symbols))
        remainder = pairs - num_symbols
        chosen += random.sample(range(num_symbols), remainder)
        random.shuffle(chosen)
    deck = []
    cid = 0
    for sid in chosen:
        for _ in range(2):
            s = SYMBOLS[sid]
            deck.append(Card(card_id=cid, symbol_id=sid, glyph=s["glyph"], label=s["label"]))
            cid += 1
    random.shuffle(deck)
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            row.append(deck[r * cols + c])
        grid.append(row)
    return GameState(
        grid_rows=rows,
        grid_cols=cols,
        grid=grid,
        total_pairs=pairs,
        start_time=time.time(),
    )


def flip_card(state: GameState, r: int, c: int) -> Optional[Move]:
    """Flip card at (r,c). Returns Move if this is the 2nd flip of turn."""
    card = state.grid[r][c]
    if card.is_matched or card.is_revealed:
        return None
    card.is_revealed = True
    state.flips += 1
    if state.first_selection is None:
        state.first_selection = (r, c)
        return None
    fr, fc = state.first_selection
    first = state.grid[fr][fc]
    matched = first.symbol_id == card.symbol_id
    turn = len(state.moves) + 1
    move = Move(turn=turn, first_pos=(fr, fc), second_pos=(r, c),
                matched=matched, timestamp=time.time())
    state.moves.append(move)
    return move


def resolve_pair(state: GameState, move: Move):
    fr, fc = move.first_pos
    sr, sc = move.second_pos
    first = state.grid[fr][fc]
    second = state.grid[sr][sc]
    if move.matched:
        first.is_matched = True
        second.is_matched = True
        state.matched_pairs += 1
    else:
        first.is_revealed = False
        second.is_revealed = False
    state.first_selection = None
    if state.matched_pairs == state.total_pairs:
        state.game_over = True


def load_leaderboard() -> dict:
    if not os.path.exists(LEADERBOARD_FILE):
        return {}
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def save_leaderboard(data: dict):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(data, f, indent=2)


def add_to_leaderboard(grid_label: str, player_name: str, flips: int, moves: list):
    data = load_leaderboard()
    entries = data.get(grid_label, [])
    move_dicts = [asdict_move(m) for m in moves]
    from datetime import date as _date
    entry = {
        "grid_label": grid_label,
        "player_name": player_name[:12],
        "best_flips": flips,
        "moves": move_dicts,
        "date": _date.today().isoformat(),
    }
    entries.append(entry)
    entries.sort(key=lambda e: e["best_flips"])
    data[grid_label] = entries[:5]
    save_leaderboard(data)


def asdict_move(m: Move) -> dict:
    return {
        "turn": m.turn,
        "first_pos": list(m.first_pos),
        "second_pos": list(m.second_pos),
        "matched": m.matched,
        "timestamp": m.timestamp,
    }