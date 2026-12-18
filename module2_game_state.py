"""Store and update the current state of a RescueX game."""


class GameState:
    """Keep track of the board, players, targets, scores, and hazards."""

    def __init__(self, grid, teamA_pos, teamB_pos, target_positions, target_value=10):
        self.grid = [row[:] for row in grid]
        self.rows = len(grid)
        self.cols = len(grid[0])

        self.teamA_pos = teamA_pos
        self.teamB_pos = teamB_pos
        self.target_positions = dict(target_positions)
        self.target_status = {
            target_name: "Available" for target_name in target_positions
        }

        self.scoreA = 0
        self.scoreB = 0
        self.turn = 1
        self.target_value = target_value
        self.hazards = set()
        self.hazard_penalty = target_value / 2
        self.last_message = ""

    def position(self, team):
        """Return the current position of team A or team B."""
        if team == "A":
            return self.teamA_pos
        return self.teamB_pos

    def set_position(self, team, position):
        """Update the position of team A or team B."""
        if team == "A":
            self.teamA_pos = position
        else:
            self.teamB_pos = position

    def other(self, team):
        """Return the other team's letter."""
        if team == "A":
            return "B"
        return "A"

    def is_valid_cell(self, position):
        """Check that a position is inside the board and is not a wall."""
        row, column = position
        is_inside_board = 0 <= row < self.rows and 0 <= column < self.cols
        if not is_inside_board:
            return False
        return self.grid[row][column] != 1

    def get_available_targets(self):
        """Return the names of all targets that have not been collected."""
        available_targets = []
        for target_name, status in self.target_status.items():
            if status == "Available":
                available_targets.append(target_name)
        return available_targets

    def target_at(self, position):
        """Return the available target at a position, or None."""
        for target_name, target_position in self.target_positions.items():
            is_available = self.target_status[target_name] == "Available"
            if target_position == position and is_available:
                return target_name
        return None

    def secure_target(self, target_name, team):
        """Collect an available target and add its value to the team's score."""
        target_exists = target_name in self.target_status
        if not target_exists or self.target_status[target_name] != "Available":
            return False

        self.target_status[target_name] = f"Secured by Team {team}"
        if team == "A":
            self.scoreA += self.target_value
        else:
            self.scoreB += self.target_value

        self.last_message = (
            f"Team {team} secured {target_name} (+{self.target_value})."
        )
        return True

    def move_team(self, team, new_position):
        """Move one team by one open cell and handle targets or hazards there."""
        if not self.is_valid_cell(new_position):
            return False

        old_position = self.position(team)
        row_distance = abs(old_position[0] - new_position[0])
        column_distance = abs(old_position[1] - new_position[1])
        if row_distance + column_distance != 1:
            return False

        other_position = self.position(self.other(team))
        if new_position == other_position:
            return False

        self.set_position(team, new_position)

        if new_position in self.hazards:
            if team == "A":
                self.scoreA -= self.hazard_penalty
            else:
                self.scoreB -= self.hazard_penalty
            self.hazards.remove(new_position)
            self.last_message = (
                f"Penalty! Team {team} crossed a hazard "
                f"(-{self.hazard_penalty:g})."
            )

        target_name = self.target_at(new_position)
        if target_name:
            self.secure_target(target_name, team)
        return True

    def place_hazard(self, placing_team, position):
        """Place a one-use penalty on an empty cell for the other team."""
        occupied_positions = (self.teamA_pos, self.teamB_pos)
        if not self.is_valid_cell(position) or position in occupied_positions:
            return False
        if self.target_at(position) or position in self.hazards:
            return False

        opponent = self.other(placing_team)
        self.hazards.add(position)
        self.last_message = (
            f"Team {placing_team} placed a hazard for Team {opponent}."
        )
        return True

    def all_targets_secured(self):
        """Return True when no targets remain."""
        return not self.get_available_targets()

    def get_winner(self):
        """Return a message describing which team has the higher score."""
        if self.scoreA > self.scoreB:
            return "Team A (AI) Wins!"
        if self.scoreB > self.scoreA:
            return "Team B (Human) Wins!"
        return "It's a Draw!"

    def score_leader(self):
        """Return A, B, or DRAW, depending on the current scores."""
        if self.scoreA > self.scoreB:
            return "A"
        if self.scoreB > self.scoreA:
            return "B"
        return "DRAW"

    def next_turn(self):
        """Advance the turn counter by one."""
        self.turn += 1

    def get_state_snapshot(self):
        """Return a separate copy of the important game state values."""
        return {
            "TeamA_Position": self.teamA_pos,
            "TeamB_Position": self.teamB_pos,
            "TargetPositions": self.target_positions,
            "TargetStatus": self.target_status.copy(),
            "ScoreA": self.scoreA,
            "ScoreB": self.scoreB,
            "Turn": self.turn,
            "Hazards": set(self.hazards),
        }