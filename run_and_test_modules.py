import random

import pygame

from module2_game_state import GameState
from module3_pathfinding_bfs import bfs_shortest_path
from module4_minimax import choose_ai_target
from module6_state_update_display import (
    CELL_SIZE,
    GRID_SIZE,
    HEIGHT,
    WIDTH,
    build_touch_buttons,
    display_output,
)


AI_DELAY = 1000


def build_grid():
    grid = [
        [0 for _ in range(GRID_SIZE)]
        for _ in range(GRID_SIZE)
    ]
    wall_shapes = [
        ((0, 0), (0, 1), (0, 2), (1, 0), (2, 0)),
        ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2)),
        ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2)),
        ((0, 2), (1, 2), (2, 2), (2, 1), (2, 0)),
    ]

    block_starts = (1, 6, 11)
    for block_row, top_row in enumerate(block_starts):
        for block_column, left_column in enumerate(block_starts):
            shape_index = (block_row + block_column) % len(wall_shapes)
            wall_shape = wall_shapes[shape_index]

            for row_offset, column_offset in wall_shape:
                wall_row = top_row + row_offset
                wall_column = left_column + column_offset
                grid[wall_row][wall_column] = 1

    return grid


def main():
    """Start the game and handle input, turns, and drawing."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("RescueX: Human vs AI")
    font = pygame.font.SysFont("arial", 15)
    clock = pygame.time.Clock()

    grid = build_grid()
    starting_positions = {(0, 0), (15, 0)}
    open_cells = []
    for row in range(GRID_SIZE):
        for column in range(GRID_SIZE):
            is_open_cell = grid[row][column] == 0
            is_starting_position = (row, column) in starting_positions
            if is_open_cell and not is_starting_position:
                open_cells.append((row, column))

    target_count = random.randint(15, 30)
    target_cells = random.sample(open_cells, target_count)
    targets = {}
    for target_number, position in enumerate(target_cells, start=1):
        targets[f"Target{target_number}"] = position

    game_state = GameState(
        grid,
        (0, 0),
        (15, 0),
        targets,
        target_value=10,
    )
    obstacle_limit = random.randint(10, 30)
    buttons = build_touch_buttons()

    current_team = "B"
    message = "Human turn: move with arrows or click controls."
    hazard_mode = False
    ai_started_at = None
    game_over = False
    human_hazards_used = 0
    ai_hazards_used = 0
    ai_last_hazard_turn = -3

    directions = {
        "UP": (-1, 0),
        "DOWN": (1, 0),
        "LEFT": (0, -1),
        "RIGHT": (0, 1),
    }

    def place_hazard_for(team, position):
        """Place a hazard if the team has uses left and the cell is free."""
        nonlocal human_hazards_used, ai_hazards_used

        if team == "A" and ai_hazards_used >= obstacle_limit:
            return False
        if team == "B" and human_hazards_used >= obstacle_limit:
            return False

        occupied_positions = (game_state.teamA_pos, game_state.teamB_pos)
        if not game_state.is_valid_cell(position):
            return False
        if position in occupied_positions:
            return False
        if game_state.target_at(position) or position in game_state.hazards:
            return False

        if not game_state.place_hazard(team, position):
            return False

        if team == "A":
            ai_hazards_used += 1
        else:
            human_hazards_used += 1
        return True

    def handle_human_action(action):
        """Handle one keyboard or button action from the human player."""
        nonlocal current_team, message, ai_started_at, hazard_mode

        if action == "SKIP_HAZARD":
            if hazard_mode:
                hazard_mode = False
                message = "Obstacle cancelled. You may move now."
            else:
                message = "No obstacle placement is active."
            return

        if action == "HAZARD":
            if human_hazards_used >= obstacle_limit:
                message = f"Human reached the {obstacle_limit}-obstacle limit."
                return

            hazard_mode = True
            message = "Pick a free cell for your obstacle, or press T to cancel."
            return

        if action in directions:
            if hazard_mode:
                message = "Choose a cell for the obstacle or press T to cancel."
                return

            row_change, column_change = directions[action]
            current_row, current_column = game_state.teamB_pos
            destination = (
                current_row + row_change,
                current_column + column_change,
            )

            if not game_state.move_team("B", destination):
                message = "Invalid move."
                return

            message = game_state.last_message or "Human moved. AI is thinking."
            current_team = "A"
            ai_started_at = pygame.time.get_ticks()
            return

        if action == "SECURE":
            if hazard_mode:
                message = "Choose a cell for the obstacle or press T to cancel."
                return

            target_name = game_state.target_at(game_state.teamB_pos)
            if target_name and game_state.secure_target(target_name, "B"):
                message = "Human secured a target. AI is thinking."
                current_team = "A"
                ai_started_at = pygame.time.get_ticks()
            else:
                message = "No available target on your cell."

    def place_ai_hazard_if_useful():
        """Try to place a hazard on one of the human's likely routes."""
        nonlocal ai_last_hazard_turn, message

        can_place_hazard = ai_hazards_used < obstacle_limit
        enough_turns_passed = (
            game_state.turn - ai_last_hazard_turn >= 3
        )
        if not can_place_hazard or not enough_turns_passed:
            return

        hazard_scores = {}
        for target_name in game_state.get_available_targets():
            target_position = game_state.target_positions[target_name]
            route, distance = bfs_shortest_path(
                game_state.grid,
                game_state.teamB_pos,
                target_position,
                game_state.hazards,
            )
            if not route:
                continue

            route_value = 1 / (1 + distance / 8)
            for steps_from_start, hazard_cell in enumerate(route[1:-1], start=1):
                is_existing_hazard = hazard_cell in game_state.hazards
                is_target_cell = hazard_cell in game_state.target_positions.values()
                if is_existing_hazard or is_target_cell:
                    continue

                step_value = route_value / (1 + (steps_from_start - 1) / 4)
                hazard_scores[hazard_cell] = (
                    hazard_scores.get(hazard_cell, 0) + step_value
                )

        best_hazard = max(
            hazard_scores,
            key=hazard_scores.get,
            default=None,
        )
        is_worth_placing = (
            best_hazard is not None
            and hazard_scores[best_hazard] >= 1.1
        )

        if is_worth_placing and place_hazard_for("A", best_hazard):
            ai_last_hazard_turn = game_state.turn
            message = (
                f"AI placed a strategic obstacle "
                f"({ai_hazards_used}/{obstacle_limit})."
            )
        else:
            message = "AI saved its obstacle for a better opening."

    def take_ai_turn():
        """Place a hazard if useful, then move AI team A one step."""
        nonlocal current_team, message, ai_started_at

        place_ai_hazard_if_useful()
        current_target = game_state.target_at(game_state.teamA_pos)

        if current_target:
            game_state.secure_target(current_target, "A")
            message = game_state.last_message or f"AI secured {current_target}."
        else:
            target_name = choose_ai_target(game_state, depth=2)
            if not target_name:
                message = "AI has no reachable target."
            else:
                target_position = game_state.target_positions[target_name]
                path, _ = bfs_shortest_path(
                    game_state.grid,
                    game_state.teamA_pos,
                    target_position,
                    game_state.hazards,
                )

                if not path:
                    message = "AI cannot reach a target."
                elif len(path) == 1:
                    game_state.secure_target(target_name, "A")
                    message = game_state.last_message or f"AI secured {target_name}."
                else:
                    next_position = path[1]
                    if game_state.move_team("A", next_position):
                        message = game_state.last_message or f"AI moved toward {target_name}."
                    else:
                        message = "AI cannot advance to a valid cell."

        current_team = "B"
        ai_started_at = None
        game_state.next_turn()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif (
                event.type == pygame.KEYDOWN
                and current_team == "B"
                and not game_over
            ):
                key_actions = {
                    pygame.K_UP: "UP",
                    pygame.K_DOWN: "DOWN",
                    pygame.K_LEFT: "LEFT",
                    pygame.K_RIGHT: "RIGHT",
                    pygame.K_SPACE: "SECURE",
                    pygame.K_h: "HAZARD",
                    pygame.K_t: "SKIP_HAZARD",
                }
                if event.key in key_actions:
                    handle_human_action(key_actions[event.key])

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and current_team == "B"
                and not game_over
            ):
                button_was_clicked = False
                for action, button_rect in buttons.items():
                    if button_rect.collidepoint(event.pos):
                        handle_human_action(action)
                        button_was_clicked = True
                        break

                if not button_was_clicked and hazard_mode:
                    column = event.pos[0] // CELL_SIZE
                    row = event.pos[1] // CELL_SIZE
                    clicked_cell = (row, column)
                    clicked_inside_grid = (
                        row < game_state.rows and column < game_state.cols
                    )

                    if (
                        clicked_inside_grid
                        and place_hazard_for("B", clicked_cell)
                    ):
                        hazard_mode = False
                        message = (
                            f"Human obstacle placed "
                            f"({human_hazards_used}/{obstacle_limit}). "
                            "AI is thinking."
                        )
                        current_team = "A"
                        ai_started_at = pygame.time.get_ticks()
                    else:
                        message = "Choose an empty, non-target cell."

        ai_delay_finished = (
            ai_started_at is not None
            and pygame.time.get_ticks() - ai_started_at >= AI_DELAY
        )
        if current_team == "A" and not game_over and ai_delay_finished:
            take_ai_turn()

        if game_state.all_targets_secured():
            game_over = True
            message = "GAME OVER - " + game_state.get_winner()

        display_output(
            screen,
            font,
            game_state,
            message,
            buttons,
            hazard_mode,
            ai_hazards_used,
            human_hazards_used,
            obstacle_limit,
        )
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()