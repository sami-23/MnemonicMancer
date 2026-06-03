import time
from blessed import Terminal
from game import CARD_BACK

CELL_W = 9
CELL_H = 7


def card_face_lines(card, half_open=False):
    """Return 7 lines representing the card face."""
    if half_open:
        lines = ["╔═   ═╗"]
        for i in range(5):
            ch = card.glyph[i][3] if len(card.glyph[i]) > 3 else " "
            lines.append("║  " + ch + "  ║")
        lines.append("╚═   ═╝")
        return lines
    lines = ["╔═════╗"]
    for i in range(5):
        g = card.glyph[i][:5].ljust(5)
        lines.append("║" + g + "║")
    lines.append("╚═════╝")
    return lines


def card_back_lines(half_open=False):
    if half_open:
        return ["╔═   ═╗", "║░   ░║", "║▒   ▒║", "║░   ░║", "║▒   ▒║", "║░   ░║", "╚═   ═╝"]
    lines = ["╔═════╗", "║░▓▒▓░║", "║▒█▓█▒║", "║░▓▒▓░║", "║▒█▓█▒║", "║░▓▒▓░║", "╚═════╝"]
    return lines


def label_line(card):
    return card.label[:CELL_W].center(CELL_W)


def draw_grid(term: Terminal, state, origin_x=2, origin_y=3, override=None):
    """override: dict {(r,c): 'face'|'back'|'half'} to force a particular drawing."""
    override = override or {}
    for r in range(state.grid_rows):
        for c in range(state.grid_cols):
            card = state.grid[r][c]
            cx = origin_x + c * (CELL_W + 1)
            cy = origin_y + r * (CELL_H + 1)
            mode = override.get((r, c))
            if mode is None:
                if card.is_matched or card.is_revealed:
                    mode = "face"
                else:
                    mode = "back"
            if mode == "face":
                lines = card_face_lines(card)
                color = term.bold_green if card.is_matched else term.bold_cyan
            elif mode == "half":
                lines = card_back_lines(half_open=True)
                color = term.magenta
            else:
                lines = card_back_lines()
                color = term.blue
            for i, ln in enumerate(lines):
                print(term.move_xy(cx, cy + i) + color(ln))
            # label
            lbl = label_line(card) if mode == "face" else " " * CELL_W
            print(term.move_xy(cx - 1, cy + CELL_H) + (term.bold_white(lbl) if mode == "face" else " " * CELL_W))
            # cursor highlight
            if r == state.cursor_row and c == state.cursor_col:
                draw_cursor(term, cx, cy)


def draw_cursor(term: Terminal, cx, cy):
    border = term.bold_yellow
    top = "▼" * (CELL_W)
    bot = "▲" * (CELL_W)
    print(term.move_xy(cx, cy - 1) + border(top))
    print(term.move_xy(cx, cy + CELL_H) + border(bot))


def draw_status(term: Terminal, state, msg=""):
    elapsed = int(time.time() - state.start_time)
    bar_y = 1
    print(term.move_xy(0, bar_y) + term.clear_eol)
    s = (f" MnemonicMancer  │  Flips: {term.bold_yellow(str(state.flips))}  │  "
         f"Pairs: {term.bold_green(str(state.matched_pairs))}/{state.total_pairs}  │  "
         f"Time: {elapsed}s  │  Grid: {state.grid_rows}x{state.grid_cols}")
    print(term.move_xy(0, bar_y) + s)
    if msg:
        h = term.height
        print(term.move_xy(0, h - 1) + term.clear_eol + term.bold_white(msg))


def animate_flip(term, state, r, c, opening=True):
    """Animate single card flip. opening=True back->face. opening=False face->back."""
    frames_open = ["back", "half", "face"]
    frames_close = ["face", "half", "back"]
    frames = frames_open if opening else frames_close
    for f in frames:
        draw_grid(term, state, override={(r, c): f})
        draw_status(term, state)
        print("", end="", flush=True)
        time.sleep(0.04)


def clear_screen(term):
    print(term.home + term.clear)


def main_menu(term):
    from game import GRID_SIZES
    sel = 0
    options = [f"Play  {label}  ({r}x{c} = {r*c} cards)" for label, r, c in GRID_SIZES]
    options += ["Leaderboard", "Quit"]
    while True:
        clear_screen(term)
        title = "╔══════════════════════════════════╗\n" \
                "║       M N E M O N I C            ║\n" \
                "║         M A N C E R              ║\n" \
                "╚══════════════════════════════════╝"
        for i, line in enumerate(title.split("\n")):
            print(term.move_xy(4, 2 + i) + term.bold_magenta(line))
        print(term.move_xy(4, 8) + term.cyan("A terminal-based memory card game"))
        print(term.move_xy(4, 9) + term.dim("Use ↑/↓ to navigate, Enter to select"))
        for i, opt in enumerate(options):
            y = 11 + i
            if i == sel:
                print(term.move_xy(6, y) + term.bold_yellow("▶ " + opt))
            else:
                print(term.move_xy(6, y) + term.white("  " + opt))
        with term.cbreak():
            key = term.inkey()
        if key.code == term.KEY_UP:
            sel = (sel - 1) % len(options)
        elif key.code == term.KEY_DOWN:
            sel = (sel + 1) % len(options)
        elif key.name == "KEY_ENTER" or key == "\n" or key == "\r":
            if sel < len(GRID_SIZES):
                return ("play", GRID_SIZES[sel])
            elif sel == len(GRID_SIZES):
                return ("leaderboard", None)
            else:
                return ("quit", None)
        elif key.lower() == "q":
            return ("quit", None)


def prompt_name(term) -> str:
    clear_screen(term)
    print(term.move_xy(4, 4) + term.bold_green("✦ Victory! ✦"))
    print(term.move_xy(4, 6) + term.white("Enter your name (max 12 chars):"))
    name = ""
    while True:
        print(term.move_xy(4, 8) + term.clear_eol + term.bold_yellow("> " + name + "_"))
        with term.cbreak():
            k = term.inkey()
        if k.name == "KEY_ENTER" or k == "\n" or k == "\r":
            if name.strip():
                return name.strip()
        elif k.name == "KEY_BACKSPACE" or k.code == 263:
            name = name[:-1]
        elif k.is_sequence:
            continue
        else:
            if len(name) < 12 and k.isprintable():
                name += str(k)


def show_leaderboard(term):
    from game import load_leaderboard, GRID_SIZES
    tabs = [g[0] for g in GRID_SIZES]
    tab_idx = 0
    data = load_leaderboard()
    while True:
        clear_screen(term)
        print(term.move_xy(2, 1) + term.bold_magenta("═══ LEADERBOARD ═══"))
        print(term.move_xy(2, 2) + term.dim("←/→ tabs  │  Enter = replay top entry  │  q = back"))
        # tabs
        x = 2
        for i, t in enumerate(tabs):
            label = f" {t} "
            if i == tab_idx:
                print(term.move_xy(x, 4) + term.bold_yellow_on_blue(label))
            else:
                print(term.move_xy(x, 4) + term.white(label))
            x += len(label) + 1
        current = tabs[tab_idx]
        entries = data.get(current, [])
        print(term.move_xy(2, 6) + term.bold_cyan(f"{'Rank':<6}{'Player':<14}{'Flips':<8}{'Date':<12}"))
        print(term.move_xy(2, 7) + term.dim("─" * 44))
        if not entries:
            print(term.move_xy(2, 9) + term.dim("(no entries yet — play a game!)"))
        else:
            for i, e in enumerate(entries):
                line = f"{i+1:<6}{e['player_name']:<14}{e['best_flips']:<8}{e['date']:<12}"
                color = term.bold_green if i == 0 else term.white
                print(term.move_xy(2, 9 + i) + color(line))
        with term.cbreak():
            k = term.inkey()
        if k.code == term.KEY_LEFT:
            tab_idx = (tab_idx - 1) % len(tabs)
        elif k.code == term.KEY_RIGHT:
            tab_idx = (tab_idx + 1) % len(tabs)
        elif k.name == "KEY_ENTER" or k == "\n" or k == "\r":
            if entries:
                replay_entry(term, entries[0])
        elif k.lower() == "q" or k.code == term.KEY_ESCAPE:
            return


def replay_entry(term, entry):
    """Replay top entry using stored move positions."""
    from game import build_game, GRID_SIZES
    rows, cols = None, None
    for lbl, r, c in GRID_SIZES:
        if lbl == entry["grid_label"]:
            rows, cols = r, c
            break
    if rows is None:
        return
    state = build_game(rows, cols, seed=hash(entry["player_name"]) & 0xFFFF)
    clear_screen(term)
    print(term.move_xy(2, 1) + term.bold_magenta(
        f"▶ Replay: {entry['player_name']} — {entry['grid_label']} — {entry['best_flips']} flips"))
    print(term.move_xy(2, 2) + term.dim("Press any key to skip..."))
    draw_grid(term, state)
    draw_status(term, state)
    time.sleep(0.6)
    for mv in entry["moves"]:
        fr, fc = mv["first_pos"]
        sr, sc = mv["second_pos"]
        # Simulate by force-revealing those positions
        state.cursor_row, state.cursor_col = fr, fc
        state.grid[fr][fc].is_revealed = True
        state.flips += 1
        animate_flip(term, state, fr, fc, opening=True)
        state.cursor_row, state.cursor_col = sr, sc
        state.grid[sr][sc].is_revealed = True
        state.flips += 1
        animate_flip(term, state, sr, sc, opening=True)
        draw_status(term, state, f"Turn {mv['turn']} — {'MATCH' if mv['matched'] else 'miss'}")
        time.sleep(0.35)
        if mv["matched"]:
            state.grid[fr][fc].is_matched = True
            state.grid[sr][sc].is_matched = True
            state.matched_pairs += 1
        else:
            animate_flip(term, state, fr, fc, opening=False)
            animate_flip(term, state, sr, sc, opening=False)
            state.grid[fr][fc].is_revealed = False
            state.grid[sr][sc].is_revealed = False
        # check skip
        with term.cbreak():
            k = term.inkey(timeout=0.01)
        if k:
            break
    draw_status(term, state, "Replay complete — press any key")
    with term.cbreak():
        term.inkey()