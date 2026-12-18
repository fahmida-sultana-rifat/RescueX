"""Find shortest routes across the game's four-direction grid."""

from collections import deque


DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def bfs_shortest_path(grid, start, goal, blocked=None):
    """Return the shortest path and its length, or (None, -1) if unreachable."""
    row_count = len(grid)
    column_count = len(grid[0])
    if start == goal:
        return [start], 0

    positions_to_visit = deque([start])
    parent_positions = {start: None}

    while positions_to_visit:
        current_row, current_column = positions_to_visit.popleft()

        for row_change, column_change in DIRECTIONS:
            next_position = (
                current_row + row_change,
                current_column + column_change,
            )
            next_row, next_column = next_position

            is_inside_grid = (
                0 <= next_row < row_count
                and 0 <= next_column < column_count
            )
            if not is_inside_grid:
                continue
            if grid[next_row][next_column] == 1:
                continue
            if next_position in parent_positions:
                continue

            # Hazards stay walkable; the game applies their penalty on entry.
            parent_positions[next_position] = (
                current_row,
                current_column,
            )

            if next_position == goal:
                path = [goal]
                while parent_positions[path[-1]] is not None:
                    previous_position = parent_positions[path[-1]]
                    path.append(previous_position)
                path.reverse()
                return path, len(path) - 1

            positions_to_visit.append(next_position)

    return None, -1


def find_reachable_targets_with_paths(
    grid, start, target_positions, target_status, blocked=None
):
    """Build a path and distance for each target that can still be collected."""
    reachable_targets = {}

    for target_name, target_position in target_positions.items():
        if target_status.get(target_name) != "Available":
            continue

        path, distance = bfs_shortest_path(
            grid, start, target_position, blocked
        )
        if path:
            reachable_targets[target_name] = {
                "path": path,
                "distance": distance,
            }

    return reachable_targets


def next_step_towards(path):
    """Return the next position in a path, or None if no step is available."""
    if path and len(path) > 1:
        return path[1]
    return None