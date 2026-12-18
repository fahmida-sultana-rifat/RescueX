from module3_pathfinding_bfs import bfs_shortest_path


def execute_step(state, team):
    current_position = state.position(team)
    target_name = state.target_at(current_position)
    if target_name:
        return state.secure_target(target_name, team)

    candidate_paths = []
    for target_name in state.get_available_targets():
        target_position = state.target_positions[target_name]
        path, distance = bfs_shortest_path(
            state.grid,
            current_position,
            target_position,
            state.hazards,
        )
        if path and len(path) > 1:
            candidate_paths.append((distance, path))

    if not candidate_paths:
        return False

    shortest_distance, shortest_path = min(
        candidate_paths,
        key=lambda candidate: candidate[0],
    )
    next_position = shortest_path[1]
    return state.move_team(team, next_position)


def execute_ai_turn(state, depth=2):
    from module4_minimax import choose_ai_target

    target_name = choose_ai_target(state, depth)
    if not target_name:
        return False

    target_position = state.target_positions[target_name]
    path, distance = bfs_shortest_path(
        state.grid,
        state.teamA_pos,
        target_position,
        state.hazards,
    )
    if not path:
        return False

    if len(path) == 1:
        return state.secure_target(target_name, "A")

    next_position = path[1]
    return state.move_team("A", next_position)