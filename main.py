import sys
import time
from blessed import Terminal
from game import (build_game, flip_card, resolve_pair, add_to_leaderboard,
                  GRID_SIZES)
import ui


def play_game(term: Terminal, grid_label: str, rows: int, cols: int):
    state = build_game(rows, cols)
    ui.clear_screen(term)
    ui.draw_grid(term, state)
    ui.draw_status(term, state, "Arrows/hjkl move │ Enter/Space flip │ q quit")
    while not state.game_over:
        with term.cbreak():
            key = term.inkey(timeout=1.0)
        if not key:
            ui.draw_status(term, state, "Arrows/hjkl move │ Enter/Space flip │ q quit")
            continue
        # movement
        moved = False
        if key.code == term.KEY_UP or key == "k":
            state.cursor_row = (state.cursor_row - 1) % rows
            moved = True
        elif key.code == term.KEY_DOWN or key == "j":
            state.cursor_row = (state.cursor_row + 1) % rows
            moved = True
        elif key.code == term.KEY_LEFT or key == "h":
            state.cursor_col = (state.cursor_col - 1) % cols
            moved = True
        elif key.code == term.KEY_RIGHT or key == "l":
            state.cursor_col = (state.cursor_col + 1) % cols
            moved = True
        elif key.name == "KEY_ENTER" or key == "\n" or key == "\r" or key == " ":
            r, c = state.cursor_row, state.cursor_col
            card = state.grid[r][c]
            if card.is_matched or card.is_revealed:
                ui.draw_status(term, state, "Already flipped — choose another")
                continue
            # phase 1 animation
            ui.animate_flip(term, state, r, c, opening=True)
            move = flip_card(state, r, c)
            ui.draw_grid(term, state)
            ui.draw_status(term, state)
            if move is not None:
                # second flip - wait then resolve
                time.sleep(0.6)
                if move.matched:
                    resolve_pair(state, move)
                    ui.draw_grid(term, state)
                    ui.draw_status(term, state, f"✦ MATCH! ({state.matched_pairs}/{state.total_pairs})")
                else:
                    fr, fc = move.first_pos
                    sr, sc = move.second_pos
                    ui.animate_flip(term, state, fr, fc, opening=False)
                    ui.animate_flip(term, state, sr, sc, opening=False)
                    resolve_pair(state, move)
                    ui.draw_grid(term, state)
                    ui.draw_status(term, state, "No match — keep trying!")
        elif key.lower() == "q":
            return
        if moved:
            ui.draw_grid(term, state)
            ui.draw_status(term, state)
    # game over
    elapsed = int(time.time() - state.start_time)
    ui.draw_status(term, state,
                   f"✦ VICTORY ✦ {state.flips} flips in {elapsed}s — press any key")
    with term.cbreak():
        term.inkey()
    name = ui.prompt_name(term)
    add_to_leaderboard(grid_label, name, state.flips,
                       [m for m in state.moves])
    ui.clear_screen(term)
    print(term.move_xy(4, 4) + term.bold_green(
        f"Saved! {name} — {state.flips} flips on {grid_label}"))
    print(term.move_xy(4, 6) + term.white("Press any key to continue..."))
    with term.cbreak():
        term.inkey()


def main():
    term = Terminal()
    with term.fullscreen(), term.hidden_cursor():
        while True:
            action, payload = ui.main_menu(term)
            if action == "quit":
                ui.clear_screen(term)
                print(term.bold_magenta("Farewell, mnemonist."))
                time.sleep(0.6)
                return
            elif action == "play":
                label, r, c = payload
                play_game(term, label, r, c)
            elif action == "leaderboard":
                ui.show_leaderboard(term)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)