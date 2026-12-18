from module3_pathfinding_bfs import bfs_shortest_path


def _utility(state):
    """Give the current game state a score from team A's point of view."""
    remaining_target_count = len(state.get_available_targets())
    score_difference = state.scoreA - state.scoreB

    return score_difference


def _legal_targets(state, team):
    start_position = state.position(team)
    legal_targets = []

    for target_name in state.get_available_targets():
        target_position = state.target_positions[target_name]
        path, distance = bfs_shortest_path(
            state.grid,
            start_position,
            target_position,
            state.hazards,
        )
        if path:
            legal_targets.append((target_name, path, distance))

    return legal_targets


def _simulate_collect(state, team, target_name):
    previous_status = state.target_status[target_name]
    previous_score_a = state.scoreA
    previous_score_b = state.scoreB
    previous_position = state.position(team)

    target_position = state.target_positions[target_name]
    state.set_position(team, target_position)
    state.secure_target(target_name, team)

    return (
        previous_status,
        previous_score_a,
        previous_score_b,
        previous_position,
    )


def _undo_simulated_collect(state, team, target_name, snapshot):
    previous_status, score_a, score_b, position = snapshot
    state.target_status[target_name] = previous_status
    state.scoreA = score_a
    state.scoreB = score_b
    state.set_position(team, position)


def minimax_value(state, team, depth, alpha=float("-inf"), beta=float("inf")):
    if depth == 0 or state.all_targets_secured():
        return _utility(state)

    legal_targets = _legal_targets(state, team)
    if not legal_targets:
        return _utility(state)

    is_maximizing_team = team == "A"
    if is_maximizing_team:
        best_value = float("-inf")
    else:
        best_value = float("inf")

    for target_name, _, _ in legal_targets:
        snapshot = _simulate_collect(state, team, target_name)

        if team == "A":
            next_team = "B"
        else:
            next_team = "A"
        value = minimax_value(
            state,
            next_team,
            depth - 1,
            alpha,
            beta,
        )

        _undo_simulated_collect(state, team, target_name, snapshot)

        if is_maximizing_team:
            best_value = max(best_value, value)
            alpha = max(alpha, best_value)
        else:
            best_value = min(best_value, value)
            beta = min(beta, best_value)

        if beta <= alpha:
            break

    return best_value


def choose_ai_target(state, depth=2):
    """Return the best reachable target for team A, or None."""
    legal_targets = _legal_targets(state, "A")
    if not legal_targets:
        return None

    best_target_name = None
    best_value = float("-inf")

    for target_name, _, distance in legal_targets:
        snapshot = _simulate_collect(state, "A", target_name)
        remaining_depth = max(0, depth - 1)
        value = minimax_value(state, "B", remaining_depth)
        _undo_simulated_collect(state, "A", target_name, snapshot)

        # Prefer the shorter route when two targets have equal strategic value.
        value -= distance * 0.001
        if value > best_value:
            best_value = value
            best_target_name = target_name

    return best_target_name