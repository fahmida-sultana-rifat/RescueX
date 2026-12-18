"""Draw the game board, status information, and controls with Pygame."""

import pygame


GRID_SIZE = 16
CELL_SIZE = 34
STATUS_HEIGHT = 170
WIDTH = GRID_SIZE * CELL_SIZE
HEIGHT = GRID_SIZE * CELL_SIZE + STATUS_HEIGHT

BACKGROUND_COLOR = (245, 245, 245)
GRID_COLOR = (190, 190, 190)
WALL_COLOR = (55, 55, 55)
AI_COLOR = (215, 65, 65)
HUMAN_COLOR = (55, 105, 220)
TARGET_COLOR = (40, 165, 85)
HAZARD_COLOR = (245, 165, 35)
TEXT_COLOR = (20, 20, 20)
PANEL_COLOR = (230, 230, 230)


def update_game_state(state, team, action, target_name=None, new_pos=None):
    """Run the requested game action and return whether it succeeded."""
    if action == "MOVE":
        return state.move_team(team, new_pos)
    if action == "SECURE_TARGET":
        return state.secure_target(target_name, team)
    if action == "PLACE_HAZARD":
        return state.place_hazard(team, new_pos)
    return False


def build_touch_buttons():
    """Create the clickable direction and action buttons."""
    button_labels = ["UP", "DOWN", "LEFT", "RIGHT", "SECURE", "HAZARD"]
    button_widths = [58, 68, 58, 68, 85, 85]
    button_y = GRID_SIZE * CELL_SIZE + 82
    button_x = 8
    buttons = {}

    for label, button_width in zip(button_labels, button_widths):
        buttons[label] = pygame.Rect(button_x, button_y, button_width, 36)
        button_x += button_width + 5

    return buttons


def draw_grid(screen, font, state):
    """Draw walls, open cells, targets, hazards, and both teams."""
    for row in range(state.rows):
        for column in range(state.cols):
            cell_rect = pygame.Rect(
                column * CELL_SIZE,
                row * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            if state.grid[row][column] == 1:
                cell_color = WALL_COLOR
            else:
                cell_color = BACKGROUND_COLOR

            pygame.draw.rect(screen, cell_color, cell_rect)
            pygame.draw.rect(screen, GRID_COLOR, cell_rect, 1)

    for target_name, target_position in state.target_positions.items():
        if state.target_status[target_name] != "Available":
            continue

        row, column = target_position
        target_center = (
            column * CELL_SIZE + CELL_SIZE // 2,
            row * CELL_SIZE + CELL_SIZE // 2,
        )
        pygame.draw.circle(
            screen,
            TARGET_COLOR,
            target_center,
            CELL_SIZE // 3,
        )
        target_label = font.render("X", True, (255, 255, 255))
        screen.blit(target_label, target_label.get_rect(center=target_center))

    for row, column in state.hazards:
        hazard_rect = pygame.Rect(
            column * CELL_SIZE + 5,
            row * CELL_SIZE + 5,
            CELL_SIZE - 10,
            CELL_SIZE - 10,
        )
        pygame.draw.rect(
            screen,
            HAZARD_COLOR,
            hazard_rect,
            border_radius=7,
        )
        hazard_label = font.render("!", True, TEXT_COLOR)
        screen.blit(hazard_label, hazard_label.get_rect(center=hazard_rect.center))

    team_positions = [
        ("A", state.teamA_pos, AI_COLOR),
        ("B", state.teamB_pos, HUMAN_COLOR),
    ]
    for team_name, position, team_color in team_positions:
        row, column = position
        team_rect = pygame.Rect(
            column * CELL_SIZE + 7,
            row * CELL_SIZE + 7,
            CELL_SIZE - 14,
            CELL_SIZE - 14,
        )
        pygame.draw.rect(screen, team_color, team_rect, border_radius=8)
        team_label = font.render(team_name, True, (255, 255, 255))
        screen.blit(team_label, team_label.get_rect(center=team_rect.center))


def draw_status(
    screen,
    font,
    state,
    message,
    buttons,
    mode,
    ai_hazards_used=0,
    human_hazards_used=0,
    obstacle_limit=5,
):
    """Draw scores, messages, keyboard help, and clickable controls."""
    status_top = GRID_SIZE * CELL_SIZE
    status_rect = pygame.Rect(0, status_top, WIDTH, STATUS_HEIGHT)
    pygame.draw.rect(screen, PANEL_COLOR, status_rect)

    message_lines = []
    current_line = ""
    for word in message.split():
        candidate_line = f"{current_line} {word}".strip()
        if current_line and font.size(candidate_line)[0] > WIDTH - 16:
            message_lines.append(current_line)
            current_line = word
        else:
            current_line = candidate_line
    if current_line:
        message_lines.append(current_line)

    status_lines = [
        f"Turn {state.turn} | AI: {state.scoreA:g} | Human: {state.scoreB:g}",
        f"Obstacles: AI {ai_hazards_used}/{obstacle_limit} | "
        f"Human {human_hazards_used}/{obstacle_limit}",
        "ARROWS: MOVE  |  SPACE: SECURE  |  H: OBSTACLE  |  T: CANCEL",
    ]
    status_y_positions = [5, 27, 126]

    if mode:
        obstacle_mode_text = "Obstacle mode: SELECT CELL - click an empty cell"
    else:
        obstacle_mode_text = "Obstacle mode: OFF"
    status_lines.append(obstacle_mode_text)
    status_y_positions.append(148)

    for line, line_y in zip(status_lines, status_y_positions):
        rendered_line = font.render(line, True, TEXT_COLOR)
        screen.blit(rendered_line, (8, status_top + line_y))

    for line_index, line in enumerate(message_lines):
        rendered_line = font.render(line, True, TEXT_COLOR)
        message_y = status_top + 49 + line_index * 18
        screen.blit(rendered_line, (8, message_y))

    for label, button_rect in buttons.items():
        pygame.draw.rect(screen, (255, 255, 255), button_rect, border_radius=5)
        pygame.draw.rect(
            screen,
            (100, 100, 100),
            button_rect,
            1,
            border_radius=5,
        )
        rendered_label = font.render(label, True, TEXT_COLOR)
        screen.blit(
            rendered_label,
            rendered_label.get_rect(center=button_rect.center),
        )


def display_output(
    screen,
    font,
    state,
    message,
    buttons,
    mode=False,
    ai_hazards_used=0,
    human_hazards_used=0,
    obstacle_limit=5,
):
    """Redraw the complete game window."""
    screen.fill(BACKGROUND_COLOR)
    draw_grid(screen, font, state)
    draw_status(
        screen,
        font,
        state,
        message,
        buttons,
        mode,
        ai_hazards_used,
        human_hazards_used,
        obstacle_limit,
    )
    pygame.display.flip()