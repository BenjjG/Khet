from enum import Enum
import argparse
from pathlib import Path
from typing import List
import re


class PieceType(Enum):

    """
    Enumeration of all possible piece types in the Khet 3D game.
    This enum defines all the different types of game pieces that can exist on the board,
    each having their own string representation.
    """
    PHARAOH = "pharaoh"                # most important piece that must be protected from laser
    SPHINX = "sphinx"                  # Piece that fires lasers and cannot be moved
    ANUBIS = "anubis"                  # can be destroyed by laser hits from certain directions only
    PYRAMID = "pyramid"                # a mirror piece that reflects laser beams at a 90 degree angle
    SCARAB = "scarab"                  # A special mirror piece that can swap positions with other mirror pieces
    VERTICAL_MIRROR_UP = "vertical_mirror_up"       # reflects beams between horizontal and upward vertical directions
    VERTICAL_MIRROR_DOWN = "vertical_mirror_down"   # reflects beams between horizontal and downward vertical directions
    EMPTY = "empty"                                 # represents an unoccupied position on the game board


class Player(Enum):
    """
    Enumeration representing the players and neutral state of the game
    This enum defines the possible player states, including whether both players are active
    and a neutral state for unowned pieces or empty cells
    """

    PLAYER1 = "A"           # Player 1, represented by "A" in the config files and game state
    PLAYER2 = "B"           # Player 2, represented by "B" in the config files and game state
    NEITHER = "N"           # neutral state which is used for emtpy cells or unowned pieces

    @classmethod
    def from_str(cls, value: str):
        """
        This converts a string representation to the corresponding Player enum value.
        This class method provides a safe way to connvert string identifiers from the config files
        or user input into the Player enum.
        Args:
            value(str) - representation of the player
        Returns:
            Player with the corresponding enum value
            and raises  a valueError if the input string does not match any valid player identifiers
        """

        if value == "A":
            return cls.PLAYER1
        elif value == "B":
            return cls.PLAYER2
        elif value == "N":
            return cls.NEITHER
        else:
            raise ValueError(f"Invalid player value: {value}")


class Direction(Enum):
    """
    Enumeration representing all possible movement and laser directions in the game
    It defines the six fundamental directions in three-dimensionall space,
    used for piece movement,laser beam propagation, and orientation calculations.
    """
    NORTH = "north"     # Positive Y-direction - toward the top of the game board
    SOUTH = "south"     # Negative Y-direction - toward the bottom of the game board
    EAST = "east"        # Positive X-direction - toward the right side of the game board
    WEST = "west"       # Negative X-direction - toward the left side of the game board
    UP = "up"           # Positive Z-direction - moving upward through 3D board layers
    DOWN = "down"       # Negative Z-direction - moving downard through the 3D board layers


class Piece:
    """
    Represents a game piece of the 3D board
    Each piece has a visual symbol, an owner(player), and a specific piece type
    that determines its behaviour and capabilities in the game.
    """

    def __init__(self, symbol: str, owner: Player):
        "Initialises a new game piece"
        self.symbol = symbol
        self.owner = owner
        # The PieceType enum value classifies this pieces behaviour
        self.piece_type = self.determining_piece_type(symbol)

    def determining_piece_type(self, symbol: str) -> PieceType:
        """
        Determines the piece type based on its symbol character.
        It maps each possible symbol to its corresponding PieceType by checking
        against predefined sets of symbols for each piece type.
        Returns:
            the classified piece type or empty if no match is found
        """
        if symbol == '.':
            return PieceType.EMPTY
        elif symbol in ['♚', '♔']:
            return PieceType.PHARAOH
        elif symbol in ['▲', '▼', '◀', '▶']:
            return PieceType.SPHINX
        elif symbol in ['△', '▽', '◁', '▷']:
            return PieceType.ANUBIS
        elif symbol in ['┌', '┐', '└', '┘']:
            return PieceType.PYRAMID
        elif symbol in ['╃', '╄', '╅', '╆']:
            return PieceType.SCARAB
        elif symbol in ['⬅', '➡', '⬆', '⬇']:
            return PieceType.VERTICAL_MIRROR_UP
        elif symbol in ['⇦', '⇧', '⇨', '⇩']:
            return PieceType.VERTICAL_MIRROR_DOWN
        else:
            return PieceType.EMPTY

    def is_empty(self) -> bool:
        return self.piece_type == PieceType.EMPTY

    def is_sphinx(self) -> bool:
        return self.piece_type == PieceType.SPHINX

    def is_pharaoh(self) -> bool:
        return self.piece_type == PieceType.PHARAOH

    def is_mirror_piece(self) -> bool:
        return self.piece_type in [
            PieceType.PYRAMID, PieceType.SCARAB,
            PieceType.VERTICAL_MIRROR_UP, PieceType.VERTICAL_MIRROR_DOWN
        ]

    def is_scarab(self) -> bool:
        return self.piece_type == PieceType.SCARAB

    def is_anubis(self) -> bool:
        return self.piece_type == PieceType.ANUBIS

    def rotate_clockwise(self):
        """
        Rotates the piece 90 degrees clockwise by updating its symbol.
        Each piece type has a specific set of symbols representing its four possible orientations.
        This method cycles to the next orientation in the clockwise direction.
        """

        rotation_map = {
            '▲': '▶', '▶': '▼', '▼': '◀', '◀': '▲',     # Sphinx rotations
            '△': '▷', '▷': '▽', '▽': '◁', '◁': '△',     # Anubis rotations
            '┌': '┐', '┐': '┘', '┘': '└', '└': '┌',     # Pyramid rotations
            '╃': '╄', '╄': '╆', '╆': '╅', '╅': '╃',     # Scarab rotations
            '⬅': '⬆', '⬆': '➡', '➡': '⬇', '⬇': '⬅',     # Vertical mirror up rotations
            '⇦': '⇧', '⇧': '⇨', '⇨': '⇩', '⇩': '⇦'      # Vertical mirror down rotations
        }
        if self.symbol in rotation_map:
            self.symbol = rotation_map[self.symbol]
        return

    def rotate_anti_clockwise(self):
        """
        Rotates the piece 90 degrees counter-clockwise by updating its symbol.
        This performs the inverse operation of rotate_clockwise, cycling through orientations
        in the opposite direction.
        """

        rotation_map = {
            '▲': '◀', '◀': '▼', '▼': '▶', '▶': '▲',
            '△': '◁', '◁': '▽', '▽': '▷', '▷': '△',
            '┌': '└', '└': '┘', '┘': '┐', '┐': '┌',
            '╃': '╅', '╅': '╆', '╆': '╄', '╄': '╃',
            '⬅': '⬇', '⬇': '➡', '➡': '⬆', '⬆': '⬅',
            '⇦': '⇩', '⇩': '⇨', '⇨': '⇧', '⇧': '⇦'
        }
        if self.symbol in rotation_map:
            self.symbol = rotation_map[self.symbol]
        return

    def __str__(self):
        """
        Return a string representation of the piece for serialisation
        Returns:
            str: Format "(symbol,owner)" where owner is "A" , "B" ,or "N"
        """
        return "(" + self.symbol + "," + str(self.owner.value) + ")"


class GameCube:
    """
    Represents the 3D game board.
    The board is organised as a 3D grid with dimensions n (width) x m (height) x k(depth),
    where each position can contain a game piece or be empty.
    """

    def __init__(self, n: int, m: int, k: int):
        """
        Initialises a new 3D game board with the specified dimensions
        """
        self.n = n          # width of the board(x-axis, number of colums)
        self.m = m          # height of the board(y-axis , number of rows)
        self.k = k          # depth of the board (z-axis , number of layers)
        self.layers: List[List[List[Piece]]] = []        # 3D list storing all the pieces
        for i in range(k):
            layer = []
            for j in range(m):
                row = []
                for x in range(n):
                    row.append(Piece('.', Player.NEITHER))
                layer.append(row)
            self.layers.append(layer)

    def set_piece(self, x: int, y: int, z: int, piece: Piece):
        """
        Places a piece at the specified 3D coordinates.
        If the coordinates are within bounds, the piece is palced at that position.
        Out-of-bounds coordinates are silently ignored.

        """
        if (0 <= x < self.n) and (0 <= y < self.m) and (0 <= z < self.k):
            self.layers[z][y][x] = piece

    def get_piece(self, x: int, y: int, z: int) -> Piece:
        """
        Retrievs the piece at the specified 3D coordinates
        Returns:
            this returns the piece at the specified position and or none if the coordinates are out of bounds
        """
        if (0 <= x < self.n) and (0 <= y < self.m) and (0 <= z < self.k):
            return self.layers[z][y][x]
        return None

    def is_valid_position(self, x: int, y: int, z: int) -> bool:
        """
        Checks if the given coordinates are within the bounds of the game board
        """
        return (0 <= x < self.n) and (0 <= y < self.m) and (0 <= z < self.k)

    def is_adjacent(self, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int) -> bool:
        """
        This checks if two positions are adjacent within the 3D grid.
        Two positions are considered adjacent if they differ by at most 1 in each coordinate and
        the total 3D distance is exactly 1(they share a face).
        For positions in the same layer (dz=0), they must be orthogonally or diagonally adjacent
        to the 2D grid but not in the same position.
        For positions in adjacent layers (dz=1), they must be directly above/below or diagonally adjacent in 3D space.
        returns True if positions are adjacent , False otherwise
        """
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        dz = abs(z2 - z1)
        if dz == 0:
            return dx <= 1 and dy <= 1 and (dx + dy > 0)
        if dz == 1:
            return dx <= 1 and dy <= 1
        else:
            return False


class LaserSimulator:
    """
    This class simulates laser beam propagatiton through the 3D game board.
    It handles the logic of firing lasers from sphinx pieces, tracking beam paths through
    the 3D space, and resolving interactions with various piece types.
    """
    def __init__(self, cube: GameCube):
        """
        Initialises the laser simulator with a game board reference.
        """
        self.cube = cube   # Reference to the GameCube instance for board state access.

    def fire_laser(self, player: Player) -> bool:
        """
        Fires a laser from the specified player's sphinx and simulates its path.
        This is the main entry point for laser simulation. It finds the player's sphinx,
        determines its firing direction, and simulates the beam until it terminates/
        Returns:
            bool:True if the laser hits the opponent's Pharaoh and false otherwise
        """
        # Finds the player's sphinx piece on the board and returns false if no sphinx is found for this player
        sphinx_pos = self.find_sphinx(player)
        if not sphinx_pos:
            return False

        # Extracts coordinates and gets the sphinx piece
        x, y, z = sphinx_pos
        sphinx = self.cube.get_piece(x, y, z)

        # Determines the firing direction based on the Sphinxs orientation
        direction = self.get_sphinx_direction(sphinx.symbol)
        if not direction:
            return False  # Invalid sphinx orientation

        # Simulates the beam propagationn and returns whether the pharaoh was hit
        return self.simulate_beam(x, y, z, direction)

    def find_sphinx(self, player: Player):
        """
        Locates the sphinx piecec belonging to the specified player.
        Also searches tthrough all positions in the 3D board to find the sphinx owned by
        the give player. Sphinnx pieces are typically located at layer 0.
        Returns:
            tuple: (x,y,z) coordinates of the sphinx , or NOne if not found
        """
        # Iterates through all positions in the 3D board
        for z in range(self.cube.k):
            for y in range(self.cube.m):
                for x in range(self.cube.n):
                    piece = self.cube.get_piece(x, y, z)
                    # Checks if this piece is a sphinnx owned by the target player
                    if piece.is_sphinx() and piece.owner == player:
                        return (x, y, z)
        return None  # sphinx not found

    def get_sphinx_direction(self, symbol: str):
        """
        Determines the firing direction based on sphinx symbol orientation, the arrows below
        indicate their firing directions
        Returns:
            Direction: The corresponding Direction enum value, or None if invalid
        """
        direction_map = {
            '▲': Direction.NORTH,
            '▼': Direction.SOUTH,
            '◀': Direction.WEST,
            '▶': Direction.EAST
            }
        return direction_map.get(symbol)

    def simulate_beam(self, x: int, y: int, z: int, direction: Direction) -> bool:
        """
        Simulates the propagation of a laser beam through the 3D game board.
        The beam moves step by step through the board, interating with pieces according to their type and orientation.
        The simulation continues until the beam exits the board, gets destroyed, or hits a Pharaoh.
        Returns:
            bool: True if the beam hits the opponent's Pharaoh and False otherwise
        """
        current_x, current_y, current_z = x, y, z
        current_direction = direction

        visited = set()         # Tracks visited positions and directions to detect infinite loops

        while True:
            # Calculates the next position based on the current direction
            next_x, next_y, next_z = self.get_next_position(current_x, current_y, current_z, direction)

            # Check if the next position is within board boundaries
            if not self.cube.is_valid_position(next_x, next_y, next_z):
                return False  # Beam exited the board

            # Move to the next position
            current_x, current_y, current_z = next_x, next_y, next_z

            # Creates a unique key for this position and directionn combination
            position_key = (current_x, current_y, current_z, current_direction)

            # Checks for infinite loops(beam cycling through the same path)
            if position_key in visited:
                return False            # Infinite loop detected
            visited.add(position_key)

            # Get the piece at the current position
            piece = self.cube.get_piece(current_x, current_y, current_z)

            if piece.is_empty():
                continue  # Empty space - beam continues unchanged

            if piece.is_sphinx():
                return False  # Beam hit a sphinx - destroyed

            if piece.is_pharaoh():
                # Pharaoh is only vulnerable to horizontal/vertical hits, not from below
                if current_direction == Direction.DOWN:
                    return False  # Hit from below and doesnt destroy the pharaoh
                else:
                    return True  # Pharaoh hit - game winning condition

            if piece.is_anubis():
                # Anubis is only destroyed i hit from the front
                if self.is_hit_from_front(piece.symbol, direction):
                    return False  # Hit from front - beam destoyed
                else:
                    # Hit from side/back - destroy the Anubis piece
                    self.destroy_piece(current_x, current_y, current_z)
                    return False  # Beam continues but simulation stops

            if piece.is_mirror_piece():
                # Mirror pieces reflect the beam in new directions
                new_direction = self.reflect_beam(piece.symbol, direction)
                if new_direction:
                    # Succesfuul reflection- continue with new direction
                    direction = new_direction
                    continue
                else:
                    # Failed reflection - destroy the mirror piece
                    self.destroy_piece(current_x, current_y, current_z)
                    return False        # Beam destroyed

            # Default case for any other piece type
            self.destroy_piece(current_x, current_y, current_z)
            return False        # Beam destroyed by unknownn piece type

    def get_next_position(self, x: int, y: int, z: int, direction: Direction):
        """
        Calculate the next position based on current position and direction.
        Returns:
            tuple:(next_x,  next_y,next_z) coordinates after moving one step
        """
        if direction == Direction.NORTH:
            return x, y - 1, z
        elif direction == Direction.SOUTH:
            return x, y + 1, z
        elif direction == Direction.EAST:
            return x + 1, y, z
        elif direction == Direction.WEST:
            return x - 1, y, z
        elif direction == Direction.UP:
            return x, y, z + 1
        elif direction == Direction.DOWN:
            return x, y, z - 1
        return x, y, z          # Unknown direction - stay in place

    def is_hit_from_front(self, symbol: str, direction: Direction) -> bool:
        """
        Determines if an Anubiis piece is hit from its vulnerable front side.
        Anubis pieces have a specific front direction based on their orientation. THey are only destroyed
        when hit from the sides or back, not from the front.
        Returns:
            bool: True if hit fromm the front(beam destroyed), False if hit from side/back
        """
        # Map of Anubis symbols to their front-facing directions
        front_directions = {
            '△': Direction.NORTH,
            '▽': Direction.SOUTH,
            '◁': Direction.WEST,
            '▷': Direction.EAST,
        }

        # Get the direction this Anubis is facing
        front_dir = front_directions.get(symbol)
        if not front_dir:
            return False  # Invalid symbol -treat as not hit from front

        # Map beam directions to the opposite direction(where bbeam is coming from)
        opposite_directions = {
            Direction.NORTH: Direction.SOUTH,
            Direction.SOUTH: Direction.NORTH,
            Direction.EAST: Direction.WEST,
            Direction.WEST: Direction.EAST
        }
        # Determine where the beam is coming from
        beam_from = opposite_directions.get(direction)

        # Check if beam is coming from Anubbis's front direction
        return beam_from == front_dir

    def reflect_beam(self, symbol: str, direction: Direction):
        """
        Calculates the new direction when a laser beam hits a mirror piece.
        Different mirror piece types have specific reflection patterns based on their
        orientation and the incoming beam direction. This method implements
        the reflection rules for Pyramids , scarabs and vertical mirrors.
        Returns:
            Direction:The new direction after reflection or None if reflection fails

        """
        # Pyramid reflections - 90-degree corner mirrors
        pyramid_reflections = {
            # Top - left corner
            '┌': {Direction.SOUTH: Direction.EAST, Direction.WEST: Direction.NORTH},
            # Top - right corner
            '┐': {Direction.SOUTH: Direction.WEST, Direction.EAST: Direction.NORTH},
            # Bottom- left corner
            '└': {Direction.NORTH: Direction.EAST, Direction.WEST: Direction.SOUTH},
            # Bottom-right corner
            '┘': {Direction.NORTH: Direction.WEST, Direction.EAST: Direction.SOUTH}
        }
        # Scarab reflections - complex mirror patterns with specific behaviours
        scarab_reflections = {
            '╃': {
                # Anti-clockwise diagonal reflections
                Direction.NORTH: Direction.WEST, Direction.SOUTH: Direction.EAST,
                Direction.EAST: Direction.SOUTH, Direction.WEST: Direction.NORTH
                },

            '╄': {
                # Clockwise diagonal reflections
                Direction.NORTH: Direction.EAST, Direction.SOUTH: Direction.WEST,
                Direction.EAST: Direction.NORTH, Direction.WEST: Direction.SOUTH
                },

            '╅': {
                # Clockwise diagonnal reflections (alternative orientation)
                Direction.NORTH: Direction.EAST, Direction.SOUTH: Direction.WEST,
                Direction.EAST: Direction.NORTH, Direction.WEST: Direction.SOUTH
                },

            '╆': {
                # Anti-clockwiwse diagonal reflections
                Direction.NORTH: Direction.WEST, Direction.SOUTH: Direction.EAST,
                Direction.EAST: Direction.SOUTH, Direction.WEST: Direction.NORTH
                }
        }
        # Vertical Mirror up reflections - redireection horizontal beams upward
        vertical_up_reflections = {

            '⬅': {Direction.EAST: Direction.UP,
                  Direction.DOWN: Direction.WEST
                  },

            '➡': {Direction.WEST: Direction.UP,
                  Direction.DOWN: Direction.EAST},

            '⬆': {Direction.SOUTH: Direction.UP,
                  Direction.DOWN: Direction.NORTH},

            '⬇': {Direction.NORTH: Direction.UP,
                  Direction.DOWN: Direction.SOUTH},

            }
        # Vertical Mirror Down reflections
        vertical_down_reflections = {
            '⇦': {Direction.EAST: Direction.DOWN,
                  Direction.UP: Direction.WEST},

            '⇧': {Direction.SOUTH: Direction.DOWN,
                  Direction.UP: Direction.NORTH},

            '⇨': {Direction.WEST: Direction.DOWN,
                  Direction.UP: Direction.EAST},

            '⇩': {Direction.NORTH: Direction.DOWN,
                  Direction.UP: Direction.SOUTH},
            }
        # Check each mirror type in order of precedence
        if symbol in pyramid_reflections:
            return pyramid_reflections[symbol].get(direction)

        if symbol in scarab_reflections:
            return scarab_reflections[symbol].get(direction)

        if symbol in vertical_up_reflections:
            return vertical_up_reflections[symbol].get(direction)

        if symbol in vertical_down_reflections:
            return vertical_down_reflections[symbol].get(direction)

        return None     # No valid reflection for this symbol/direction combination

    def destroy_piece(self, x: int, y: int, z: int):
        """
        Removes a piece from the board by replacing it with an empty piece.
        This method is called when a laser beam destroys a piece
        """
        self.cube.set_piece(x, y, z, Piece('.', Player.NEITHER))


class MoveValidator:
    """
    Validates and parses player move commands for the game.
    This class handles interpreting user input strings and converting them into structured
    move commands that can be executed by the game engine
    """
    def __init__(self, cube: GameCube):
        """
        Initialises the move validator with a referencce to the game board.
        """

        self.cube = cube

    def parse_coordinates(self, coord_str: str) -> tuple[int, int, int] | None:
        """
        Parse a coordinate string in the format "(x,y,z)" into a tuple
        The coordinate string must follow the exact format with brackets and commas. Coordinates
        are validated to be within reasonable boudsn to prevent extreme values
        Returns:
            tuple:(x, y, z) coordinates as integers, or None if invalid format
        """
        coord_str = coord_str.strip()
        # checks for proper parentheses formatting
        if not coord_str.startswith('(') or not coord_str.endswith(")"):
            return None

        # Extract the inner content between parentheses
        inner = coord_str[1:-1]
        parts = inner.split(",")

        # Must have exactly three coordinate components
        if len(parts) != 3:
            return None
        try:
            # Parse each coordinate component
            x = int(parts[0].strip())
            y = int(parts[1].strip())
            z = int(parts[2].strip())

            # Validate coordinate bounds
            if not (0 <= x < 99 and 0 <= y < 99 and 0 <= z < 99):
                return None
            return (x, y, z)
        except ValueError:
            return None

    def command_move_parse(self, move_str: str) -> dict | None:
        """
        Parse a complete move command string into a structureed dictionary.
        Any move can be suffixed with "F" to fire laser after move
        Returns:
            dict:Structure move information, or None if invalid format
        """
        # Handles quit command
        move_str = move_str.strip()
        if move_str == "q":
            return {"type": "quit"}

        # Finds the end of the source coordinate section
        paren_count = 0
        coord_end = -1

        for i, char in enumerate(move_str):
            if char == "(":
                paren_count += 1
            elif char == ")":
                paren_count -= 1
                if paren_count == 0:
                    coord_end = i
                    break

        # If no valid coordinate section found, command is invalid
        if coord_end == -1:
            return None

        # Extract andn parse source coordinates
        src_str_coord = move_str[:coord_end + 1]
        src_coords = self.parse_coordinates(src_str_coord)
        if src_coords is None:
            return None
        # Extract the command portion after coordinates
        rest = move_str[coord_end + 1:]

        # Check for laser fire flag (suffix "F")
        has_f_flag = rest.endswith("F")
        if has_f_flag:
            rest = rest[:-1]  # Remove the "F" suffix

        # Handle clockwise rotation command
        if rest == "C":
            return {"type": "rotate_clockwise",
                    "src_x": src_coords[0],
                    "src_y": src_coords[1],
                    "src_z": src_coords[2],
                    "move_type": "C",
                    "has_f_flag": has_f_flag
                    }

        # Handles anti-clockwise rotation command
        elif rest == "A":
            return {"type": "move",
                    "src_x": src_coords[0],
                    "src_y": src_coords[1],
                    "src_z": src_coords[2],
                    "move_type": "A",
                    "has_f_flag": has_f_flag
                    }

        # Handles movementn command with destination coordinates
        elif rest.startswith("M"):
            if not rest.startswith("M("):
                return None

            # Extract and parse desitination coordinantes
            dst_str_coord = rest[1:]
            dst_coords = self.parse_coordinates(dst_str_coord)
            if dst_coords is None:
                return None

            return {"type": "move",
                    "src_x": src_coords[0],
                    "src_y": src_coords[1],
                    "src_z": src_coords[2],
                    "dst_x": dst_coords[0],
                    "dst_y": dst_coords[1],
                    "dst_z": dst_coords[2],
                    "move_type": f"M({dst_coords[0]},{dst_coords[1]},{dst_coords[2]})",
                    "has_f_flag": has_f_flag
                    }
        else:
            return None

    def validate_move(self, move_str: str, current_player: Player):
        """
        Validate whether a move command is legal according to game rules.
        This method specfically performs comprehensive validation like:
        -Syntax parsing and format checking
        -Board boundary validation
        -Piece ownership verifiction
        -Piece-specific movement rules
        -Destination cell availability
        -Special rules for Pharaoh and Scarab pieces
        Returns:
            tuple: (is__valid:bool , error_message:str | None)
                -If valid: (True , None)
                -If invalid: (False, error_message_string)
        """

        # First, parse the move strinng into structured data
        parsed_move = self.command_move_parse(move_str)
        if parsed_move is None:
            return False, "MOve does not conform to expected pattern"

        # Handle quit command
        if move_str.strip() == "q":
            return True, None

        try:
            # Extract source coordinates and move type from parsed data
            src_x, src_y, src_z = parsed_move["src_x"], parsed_move["src_y"], parsed_move["src_z"]
            move_type = parsed_move["move_type"]

            # Validate source position is within board boundaries
            if not self.cube.is_valid_position(src_x, src_y, src_z):
                return False, f"The move {move_str} source is out of bounds"

            # Get the piece at the source position
            piece = self.cube.get_piece(src_x, src_y, src_z)

            # Check if source cell actually contains a piece
            if piece.is_empty():
                return False, f"The cell ({src_x}, {src_y}, {src_z}) is empty"

            # Verify the piece belongs to the current player
            if piece.owner != current_player:
                player_num = "1" if current_player == Player.PLAYER1 else "2"
                return False, f"Player {player_num} does not control piece ({src_x}, {src_y}, {src_z})"

            if piece.is_sphinx():
                return False, f"Piece ({src_x}, {src_y}, {src_z}) cannont be moved"

            # Handle rotation commands(clockwise "C" and anti-clockwise "A")
            if move_type in ["C", "A"]:
                has_f_flag = parsed_move["has_f_flag"]
                # Rotation commands are always valid if the above checks pass
                return True, None

            # Handle movement commands (format "M(x,y,z)")
            if move_type.startswith("M"):
                dst_x, dst_y, dst_z = parsed_move["dst_x"], parsed_move["dst_y"], parsed_move["dst_z"]
                has_f_flag = parsed_move["has_f_flag"]

                # Validate destination position is within board boundaries
                if not self.cube.is_valid_position(dst_x, dst_y, dst_z):
                    return False, f"The move {move_str} destination is out of bounds"

                # Pharaoh movement restrictions:
                # Cannot move to lower layers
                if piece.is_pharaoh() and dst_z < src_z:
                    return False, "Pharaoh cannot be moved to lower layer"

                # In single layer games, cannot move to higher layers
                if piece.is_pharaoh() and dst_z > src_z and self.cube.k == 1:
                    return False, "Pharaoh cannot be moved to a higher layer when K=1"

                # Source verification on whether the destinations are adjacent in 3D space
                if not self.cube.is_adjacent(src_x, src_y, src_z, dst_x, dst_y, dst_z):
                    return False,
                f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to ({dst_x}, {dst_y}, {dst_z}), not adjacent"

                # Get the piece at the destination position(if any)
                dst_piece = self.cube.get_piece(dst_x, dst_y, dst_z)

                # Special handling for Scarab pieces - can swap with certain pieces
                if piece.is_scarab():
                    if not dst_piece.is_empty():
                        # Scarabs can only swap with mirror pieces or Anubis
                        if dst_piece.is_mirror_piece() or dst_piece.is_anubis():
                            return True, None
                        else:
                            return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to,"
                                           f"({dst_x}, {dst_y}, {dst_z}, invalid scarab swap)"
                                           )
                    else:
                        # Moving to empty space is always valid for Scarabs
                        return True, None
                else:
                    # For non-Scarab pieces, destinatiton must be empty
                    if dst_piece.is_empty():
                        return True, None
                    else:
                        return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to "
                                       f"({dst_x}, {dst_y}, {dst_z}), destination is already occupied"
                                       )
        except (ValueError, IndexError, KeyError):
            # Handle any parsing or data access errors
            return False, "Move does not conform to expected pattern"

        # Fallback for any unhandled cases
        return False, "Move does not conform to expected pattern"


class ConfigParsing:
    """
    Handles parsing and validation of game config files
    This class reads configuration files that define the initial game board state,
    including board dimensions and piece placemenets across multiple 3D layers
    """
    def __init__(self, config_path: str):
        """
        Initialises the configuration parser with file path.
        """
        # Path object representin the configurationn file location.
        self.config_path = Path(config_path)

        # GameCube instance that wiwll be created from the configuration
        self.cube = None

        # List to accumulate error messaages during parsing
        self.errors = []

    def parse_config(self):
        """
        Parse the entire configuration file and creates a GameCube instance.
        This is the main entry pointt that orchestrates the complete parsing process:
        1.File existence and readability checks
        2.Dimension parsing and validation
        3.File structure validation
        4.Layer-by-layer piece parsing
        5.Final piece validation rules
        Returns:
            tuple: (GameCube instance, list of error messages)
                -If succesesful: (cube, [])
                -If failed: (None, [error_messages])
        """

        # Check if the configuration file exists
        if not self.config_path.exists():
            error_msg = f"Config file '{str(self.config_path)}' not found"
            return None, [error_msg]

        try:
            # Read the entire configuration file with UTF-8 encoding
            with open(self.config_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except IOError:
            return None, ["Erorr reading configuration file"]

        # Clean up lines by removing newline characters
        lines = [line.rstrip('\n\r') for line in lines]

        # Check for empty file
        if len(lines) == 0:
            return None, ["Invalid dimensions format in the configuration file "]

        # Parse board dimensions from first line
        n, m, k = self.parse_dimensions(lines[0])
        if n is None:
            return None, ["Invalid dimensions format in the configuration file"]

        # Validate empty line after dimensions
        if len(lines) < 2 or lines[1] != "":
            return None, ["Expected an empty line after dimensions in the configuration file"]

        # Validates the overall file structure and that it matches the expected format
        error = self.validate_file_structure(lines, n, m, k)
        if error:
            return None, [error]

        # Creates the GameCUbe with the parsed dimensions
        self.cube = GameCube(n, m, k)

        # Parse all layers and their pieces
        error = self.parse_layer(lines, n, m, k)
        if error:
            return None, [error]

        # Validates piece placement rules
        error = self.validate_pieces()
        if error:
            return None, [error]

        # Success- return the configure GameCube and empty error list
        return self.cube, []

    def parse_dimensions(self, line: str):
        """
        Parses the board dimensions from the first line of the configuration.
        Expected format: "n,m,k" where:
        - n:width of board (3-30)
        - m:height of board(3-30)
        - k:number of layers (1-30)
        Returns:
            tuple: (n,m,k) as integers, or (None,None,None) if invalid
        """
        try:
            # Splits the line by commas and strips the whitespace
            parts = line.strip().split(',')
            if len(parts) != 3:
                return None, None, None

            # Parses each dimension as an integer
            n = int(parts[0].strip())
            m = int(parts[1].strip())
            k = int(parts[2].strip())

            # Validates dimension constraints
            # Minimum 3x3 board, maximum 30x30x30 for performance reasons
            if n < 3 or n > 30 or m < 3 or m > 30 or k < 1 or k > 30:
                return None, None, None

            return n, m, k
        except (ValueError, Exception):
            # Handle any parsing errors (non-intteger values, etc.)
            return None, None, None

    def validate_file_structure(self, lines, n, m, k):
        """
        Validates that the file structure matches the expected format.
        The expected file structuure is:
        Line 0: "n,m,k" (dimensions)
        Line 1: ""(empty line)
        Then for each layer:
            -Layer header: "Layer i:"
            -m rows of piece data
            -Empty line between layers(except after last layer)
        Returns:
            str: Error message if strurcture is invalid,None if valid

        """
        # Checks for empty line after dimensions
        if len(lines) < 2 or lines[1] != "":
            return "Expected an emtpy line after dimensions in the configuration file"

        # Calculates expected number of lines based on dimensions
        expected_lines = 2  # Dimensions line + empty line
        for layer in range(k):
            expected_lines += 1     # Layer header line
            expected_lines += m     # m rows of piece data
            if layer < k - 1:
                expected_lines += 1  # Empty line between layers (except last)

        # Compare expected vs actualy line count
        if len(lines) != expected_lines:
            return (f"Expected {expected_lines} lines according to give dimensions in the configuration file,"
                    f"got {len(lines)}")
        return None

    def parse_piece(self, piece_str):
        """
        Parse an individual piece string into a Piece object.
        Expected format: "(symbol,owner)" where:
        -symbol: Single character representind piece type and orientation
        -owner: "A" (Player), "B" (Player2), or "N" (Neither)
        Returns:
        Piece:The parsed Piece object, or NOne if format is invalid
        """
        try:
            # Validate basic string structure: must have parentheses and minimu length
            if len(piece_str) < 5 or piece_str[0] != '(' or piece_str[-1] != ')':
                return None

            # Extract content between parentheses and split by comma
            content = piece_str[1:-1].split(',')
            if len(content) != 2:
                return None

            # Extract and clean symbol and owner components
            symbol = content[0].strip()
            owner_str = content[1].strip()

            # Validate symbol is single character and owner is valid
            if len(symbol) != 1 or owner_str not in ["A",  'B', 'N']:
                return None

            # Convert owner string to Player enum and create Piece object
            owner = Player.from_str(owner_str)
            return Piece(symbol, owner)
        except Exception:
            return None

    def parse_row(self, line, layer, row, n):
        """
        Parse a single row of piece data from the configuration file.
        Each row should contain exactly n piece strings separated by whitespace
        Returns:
            str:Error message if parsing fails,None if successful
        """
        try:
            # Split the line into individual place strings by whitespace
            pieces_str = line.split()

            # Validate correct number of pieces for this now
            if len(pieces_str) != n:
                return f"Invalid row format as layer {layer}, row {row}"

            # Parse each piece in the row
            for col, piece_str in enumerate(pieces_str):
                piece = self.parse_piece(piece_str)
                if piece is None:
                    return f"Invalid piece format at layer {layer}, row {row}, column {col}"

                # Places the parsed piece on the board at the correct position
                self.cube.set_piece(col, row, layer, piece)
            return None

        except Exception:
            return f"Invalid row format at layer {layer}, row {row}"

    def parse_layer(self, lines, n, m, k):
        """
        Parse all layers from the configuratiton file lines.
        Iterates through the file structure, parsing each layer's header and rows.
        Returns:
            str: Error message if parsing fails, None if successful
        """
        line_index = 2      # Start after dimensions line and empty line

        for layer in range(k):
            # Validate layer header format
            expected_header = f"Layer {layer}:"
            if line_index >= len(lines) or lines[line_index] != expected_header:
                return (f"Invalid layer header format and/or layer index at line"
                        f"{line_index + 1}, expected '{expected_header}'")

            line_index += 1

            # Parse all rows for this layer
            for row in range(m):
                if line_index >= len(lines):
                    return f"Invalid row format at layer {layer}, row {row}"

                # Parse the current row
                error = self.parse_row(lines[line_index], layer, row, n)
                if error:
                    return error
                line_index += 1

            # Check for empty line between layers(except after the last layer)
            if layer < k - 1:
                if line_index >= len(lines) or lines[line_index] != "":
                    return f"Expected empty line after layer {layer}"
                line_index += 1

        return None

    def validate_pieces(self):
        """
        Validate piece placement rules after parsing the entire configuration
        This function also enforces critical game rules such as:
        -Sphinx pieces must be on layer 0 only
        -Pharaoh pieces must be on the highest layer only
        -Exactly one Sphinx per player
        -Exactly one Pharaoh per player
        Returns:
            str:Error message if validation fails, None if all rules are satisfied
        """
        player1_sphinxes = 0
        player2_sphinxes = 0
        player1_pharaohs = 0
        player2_pharaohs = 0

        # Scans entire board to count and validate critical pieces
        for z in range(self.cube.k):
            for y in range(self.cube.m):
                for x in range(self.cube.n):
                    piece = self.cube.get_piece(x, y, z)

                    # Validate Sphinx placement and count
                    if piece.piece_type == PieceType.SPHINX:
                        # Sphinx must be on the bottom layer (layer 0)
                        if z != 0:
                            return f"Invalid sphinxes:sphinx found on layer {z}, only allowed on layer 0"

                        # Count Sphhinxes by owner
                        if piece.owner == Player.PLAYER1:
                            player1_sphinxes += 1
                        elif piece.owner == Player.PLAYER2:
                            player2_sphinxes += 1

                    # Validate Pharaoh placement and count
                    elif piece.piece_type == PieceType.PHARAOH:
                        # Pharaoh must be on the top layer
                        if z != self.cube.k - 1:
                            return (f"Invalid pharaohs: pharaoh found on layer {z},"
                                    f"only allowed on layer {self.cube.k - 1}")

                        # Count pharaohs by owner
                        if piece.owner == Player.PLAYER1:
                            player1_pharaohs += 1
                        elif piece.owner == Player.PLAYER2:
                            player2_pharaohs += 1

        # Validate exactly one Sphinx per player
        if player1_sphinxes != 1:
            return "Invalid sphinxes: expected exactly 1 sphinx per player"
        if player2_sphinxes != 1:
            return "Invalid sphinxes: expected exactly 1 sphinx for player"

        # Validate exactly one Pharaoh per player
        if player1_pharaohs != 1:
            return "Invalid pharaohs: expected exactly 1 pharaoh for player"
        if player2_pharaohs != 1:
            return "Invalid pharaohs: expected exactly 1 pharaoh per player"
        return None


class KhetGame:
    """
    This is the main game controller for Khet 3D
    This class orchestrates the entire game flow including:
    -Game state management and persistence
    -Player turn management
    -Move validation and execution
    -Output genneration and file handling
    -Draw detection and game termination
    """

    def __init__(self):
        """
        Initialisese a new Khet 3D game with default state
        this also sets up initial game conditions and prepares for game execution.
        """
        # The 3D game board (GameCube instance)
        self.cube = None

        # The player who currently has the turn(starts with player1)
        self.current_player = Player.PLAYER1

        # sequential counter tracking the number of mooves made in the game
        self.game_state_index = 0

        # File that handles the writing game output and results
        self.output_file = None

        # The movevalidator instance for checking move legality
        self.validate_move = None

        # Path to the configuration file used to initialise the game
        self.config_path = None

        # Path where game output will be written
        self.output_path = None

        # Dict that tracts game state history specifically for draw detection.
        self.game_states = {}

        # Flag indicating whether to check for draw by repetition.
        self.draw_detection_enabled = False

    def get_game_state_hash(self):
        """
        Generates a unique string representation of the current game state.
        Creates a deterministic hash by concatenating all piece information from the
        entire 3D board. Which allows for efficient state comparision and repetition detection
        Returns:
            str: A unique string representting the complete board state
        """
        state_str = ""
        # Iterates through all posititons in the 3D board
        for z in range(self.cube.k):
            for y in range(self.cube.m):
                for x in range(self.cube.n):
                    piece = self.cube.get_piece(x, y, z)
                    # Appends piece symbol and owner in consistent format
                    state_str += f"({piece.symbol}, {piece.owner.value})"
        return state_str

    def check_draw_by_repetition(self):
        """
        This checks if the current game state constitues a draw by repetition
        A draw occurs when the same board state repeats three times.
        This prevents infinite games where palyers cycle through the same positions

        """
        if not self.draw_detection_enabled:
            return False, None

        # Generates hash of current board state
        state_hash = self.get_game_state_hash()

        if state_hash in self.game_states:
            # State has been seen before - record current occurrence
            self.game_states[state_hash].append(self.game_state_index)
            occurrences = self.game_states[state_hash]

            # Check if this state has occured 3 times (draw condition)
            if len(occurrences) >= 3:
                return True, sorted(occurrences[-3:])
        else:
            # First time seeing this state - initialise tracking
            self.game_states[state_hash] = [self.game_state_index]
        return False, None

    def setup_output_file(self, config_path: str):
        """
        Set up the output file for writing game results and moves.
        Creates an output directory and file based on the configuration filename.
        If the configuration file exists, uses its stem: otherwise uses its default
        Returns:
            Path: The full path to the created output file
        """
        config_path_obj = Path(config_path)

        # Create output directory if it doesn't exist
        out_dir = Path('out')
        out_dir.mkdir(exist_ok=True)

        # Determines output filename based on config file
        if config_path_obj.exists():
            # Use config filename without .out extentsion
            output_filename = config_path_obj.stem + ".out"
        else:
            # Fallback for missing config files
            output_filename = "noConfig.out"

        # Construct full output path and store it
        output_path = out_dir / output_filename
        self.output_path = output_path

        # Attempt to open the output file for writing
        try:
            self.output_file = open(output_path, 'w', encoding='utf-8')
        except IOError:
            print(f"Erorr: Could not create output file {output_path}")
            self.output_file = None

        return output_path

    def write_to_output(self, text: str):
        """
        This function either writes text to the output file or falls back on the console output.
        This method ensures all game output is consistently written to the designated output destination.

        """
        if self.output_file:
            # Writes to file with newline and flush to ensure immediate writing
            self.output_file.write(text + '\n')
            self.output_file.flush()
        else:
            # Fallback to console output if file writing fails
            print(text)

    def write_initial_state(self):
        """
        Writes the complete initial game stae to the output destination.
        This method outputs the entire 3D board configuration in the
        standard Khet format, including all layers and pieces.
        If draw detection is enabled, it also records the initial
        state for repetition tracking.
        """
        if not self.cube:
            return  # No game board to display

        # If draw detection is enabled, record the initial state
        if self.draw_detection_enabled:
            state_hash = self.get_game_state_hash()
            self.game_states[state_hash] = [0]   # Record at move 0

        # Output each layer of the 3D board
        for z in range(self.cube.k):
            # Writes layer header
            self.write_to_output(f"Layer {z}:")

            # Outputs all rows in this layer
            for y in range(self.cube.m):
                row_pieces = []
                # Collect all pieces in this row
                for x in range(self.cube.n):
                    piece = self.cube.get_piece(x, y, z)
                    row_pieces.append(str(piece))

                # Write the complete row as space-separated piece strings
                self.write_to_output(' '.join(row_pieces))

            # Add empty line between layers (except after the last layer)
            if z < self.cube.k - 1:
                self.write_to_output('')

    def handle_config_error(self, error_msg: str):
        """
        Handles config file errors.
        This method writes the error message to output, cleans
        up resouurces, and terminates the program with exix code 0.
        """
        # Writes the error message to the output destination
        self.write_to_output(error_msg)

        # Close the output file if it was opened
        if self.output_file:
            self.output_file.close()

        # Exit the program gracefully
        exit(0)

    def get_player_input(self, player_num: int) -> str:
        """
        Gets move input from the specified player.
        This method handles player input with proper error handling for
        end of file conditions which are treated as quit commands
        Returns:
            str: The Player's input string, or "q if EQF is encountered
        """

        try:
            # Read input from stdin and strip surrounding whitespace
            user_input = input().strip()
            return user_input
        except EOFError:
            # Handles end of file as quit
            return "q"

    def apply_move(self, move_str: str) -> tuple[bool, str | None]:
        """
        Applies a validated move to the actual game board
        This method executes moves that have already passed validation checks,
        modifying the game state according to the move rules. It handles:
        -Rotation moves
        -Movement moves
        -Laser flag processing(through laser firing is handled separately)

        """
        # Checks for laser fire flah and removes it fro move processing
        # Laser firing is handled separately after the move is applied
        move_str = move_str.strip()
        has_laser_flag = move_str.endswith("F")
        if has_laser_flag:
            move_str = move_str[:-1]

        # Validates basic move structure
        if not move_str.startswith("("):
            return False, "Move does not conform to expected pattern"

        # Find the closing parenthesis of source coordinates
        close_paren_idx = move_str.find(")", 1)
        if close_paren_idx == -1:
            return False, "Move does not conform to expected pattern"

        # Extracts and parses source coordinates
        src_coords_str = move_str[1:close_paren_idx]
        src_parts = src_coords_str.split(",")
        if len(src_parts) != 3:
            return False, "Move does not conform to expected pattern"
        try:
            src_x = int(src_parts[0].strip())
            src_y = int(src_parts[1].strip())
            src_z = int(src_parts[2].strip())
        except ValueError:
            return False, "Move does not conform to expected pattern"

        # Validates source coordinates are within board boundaries
        if not (0 <= src_x < self.cube.n and 0 <= src_y < self.cube.m and 0 <= src_z < self.cube.k):
            return False, f"The move {move_str} source is out of bounds"

        # Gets the piece at the source position
        piece = self.cube.get_piece(src_x, src_y, src_z)
        if piece.is_empty():
            return False, f"The cell ({src_x},{src_y},{src_z}) is empty"

        # Extract the move type portion after coordinates
        move_type_part = move_str[close_paren_idx + 1:]
        if not move_type_part:
            return False, "Move does not conform to expected pattern"

        # Handles clockwise rotation command
        if move_type_part == "C":
            # Pharaoh pieces dont rotate
            if piece.is_pharaoh():
                return True, None
            # Rotate the piece clockwise
            piece.rotate_clockwise()
            return True, None

        # Handle anti-clockwise rotation command
        elif move_type_part == "A":
            if piece.is_pharaoh():
                return True, None
            piece.rotate_anti_clockwise()
            return True, None

        # Handles movement command with destination coordinates
        elif move_type_part.startswith("M("):
            if not move_type_part.endswith(")"):
                return False, "Move does not conform to expected pattern"

            # Extract and parse destination coordinates
            dst_coords_str = move_type_part[2:-1]  # Skips "M(" and trailing ")"
            dst_parts = dst_coords_str.split(",")
            if len(dst_parts) != 3:
                return False, "Move does not conform to expected pattern"
            try:
                dst_x = int(dst_parts[0].strip())
                dst_y = int(dst_parts[1].strip())
                dst_z = int(dst_parts[2].strip())
            except ValueError:
                return False, "Move does not conform to expected pattern"

            # Validate destination coordinates are within board boundaries
            if not (0 <= dst_x < self.cube.n and 0 <= dst_y < self.cube.m and 0 <= dst_z < self.cube.k):
                return False, f"The move {move_str} destination is out of bounds"

            # Allow moving to same position
            if src_x == dst_x == src_y == dst_y and src_z == dst_z:
                return True, None

            # Pharaoh movemennt restrictions
            if piece.is_pharaoh() and dst_z < src_z:
                return False, "Pharaoh cannot be moved to lower layer"

            if piece.is_pharaoh() and dst_z > src_z and self.cube.k == 1:
                return False, "Pharaoh cannot be moved to a higher layer when K=1"

            # Verifies whether source and destination are adjacent in 3D space
            if not self.cube.is_adjacent(src_x, src_y, src_z, dst_x, dst_y, dst_z):
                return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to"
                               f"({dst_x}, {dst_y}, {dst_z}), not adjacent")

            # Gets the piece at the destination position
            dst_piece = self.cube.get_piece(dst_x, dst_y, dst_z)

            # Special handling for Scarab pieces
            if piece.is_scarab():
                if not dst_piece.is_empty():
                    # Scarabs can swap with mirror pieces or Anubis
                    if dst_piece.is_mirror_piece() or dst_piece.is_anubis():
                        # Performs the swap
                        self.cube.set_piece(src_x, src_y, src_z, dst_piece)
                        self.cube.set_piece(dst_x, dst_y, dst_z, piece)
                        return True, None
                    else:
                        return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to"
                                       f"({dst_x}, {dst_y}, {dst_z}), invalid scarab swap")
                else:
                    # Moves scarab to empty space
                    self.cube.set_piece(dst_x, dst_y, dst_z, piece)
                    self.cube.set_piece(src_x, src_y, src_z, Piece('.', Player.NEITHER))

                    return True, None
            else:
                # For non-Scarab pieces, destination must be empty
                if dst_piece.is_empty():
                    # Standard movement to empty space
                    self.cube.set_piece(dst_x, dst_y, dst_z, piece)
                    self.cube.set_piece(src_x, src_y, src_z, Piece('.', Player.NEITHER))
                    return True, None
                else:
                    return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to"
                                   f"({dst_x}, {dst_y}, {dst_z}), destination is already occupied")

        return False, "Move does not conform to expected pattern "

    def process_move(self, move_str: str) -> tuple[bool, str | None]:
        """
        Process a complete move from start to finish, including validation,
        execution, laser firing, and game state updates.
        This method orchestrates the entire move lifecycle:
        1.Quit command handling
        2.Move validation
        3.Move execution
        4.Draw detection
        5.Laser firing and win condition checking
        6.Player turn switching and state output
        """

        # Handles quit command
        move_str = move_str.strip()
        if move_str == "q":
            player_num = "1" if self.current_player == Player.PLAYER1 else "2"
            self.write_to_output(f"Player {player_num} performed the move q")
            self.write_to_output("The game ended via quit")
            return False, None

        # Validates the move using the move validator
        is_valid, error_msg = self.validate_move.validate_move(move_str, self.current_player)

        if not is_valid:
            # Move is invalid - returns error but game continues
            return True, error_msg

        # Applies the move to the game board
        move_successful, error_msg = self.apply_move(move_str)
        if not move_successful:
            # Move application failed
            return True, error_msg or "Move could not be applied"

        # Increments game state index for draw detection
        self.game_state_index += 1

        # Checks for draw by repetition
        is_draw, occurences = self.check_draw_by_repetition()
        if is_draw:
            player_num = "1" if self.current_player == Player.PLAYER1 else "2"
            self.write_to_output(f"Player {player_num} performed the move {move_str}")
            self.write_initial_state()
            self.write_to_output((f"Game ended in draw due to repetition of game state "
                                  f"{occurences[0]}, {occurences[1]}, {occurences[2]}"))
            return False, None

        # Handles laser firing if move includes "F" flag
        if move_str.endswith("F"):
            laser_simulator = LaserSimulator(self.cube)
            pharaoh_hit = laser_simulator.fire_laser(self.current_player)

            if pharaoh_hit:
                player_num = "1" if self.current_player == Player.PLAYER1 else "2"
                self.write_to_output(f"Player {player_num} performed the move {move_str}")
                self.write_initial_state()

                # Determines winner
                winner = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1
                player_num = "1" if winner == Player.PLAYER1 else "2"
                self.write_to_output(f"Player {player_num} won")
                return False, None

        # Moves completed successfullly
        player_num = "1" if self.current_player == Player.PLAYER1 else "2"
        self.write_to_output(f"Player {player_num} performed the move {move_str}")

        # Switches to the other player
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1

        # Output the new game state
        self.write_initial_state()

        # Game should continue
        return True, None

    def run_game_loop(self):
        """
        Main game loop that handles player interaction and move processing.
        This loop continuously prompts the players for moves, processes them,
        and manages game state until the game ends via win, draw, quit,
        or unexpected error.
        """
        # Initialises move validator for the current game board
        self.validate_move = MoveValidator(self.cube)

        # Main game loop - continues until termination condition
        while True:
            try:
                # Determines current player number for display
                player_num = "1" if self.current_player == Player.PLAYER1 else "2"

                # Output blank line for readability and prompt for more
                self.write_to_output("")
                self.write_to_output(f"Player {player_num} move:")

                # Gets move input from the current player
                move = self.get_player_input(int(player_num))

                # Processes the move and checks if the game should continue
                should_continue, error_msg = self.process_move(move)
                if not should_continue:
                    break
                if error_msg:
                    self.write_to_output(error_msg)
            except Exception as e:
                # Handles unexpected errors
                self.write_to_output(f"Unexpected error in game loop: {str(e)}")
                break

    def run(self, config_path: str):
        """
        Runs the egame in normal interactive mode.
        This method initialises the game from a config file,
        sets up output, and starts the main game loop.
        """
        # Sets up output file for game results
        output_path = self.setup_output_file(config_path)
        try:
            config_path_obj = Path(config_path)

            # Checks if config file exists
            if not config_path_obj.exists():
                self.write_to_output(f"Config file '{config_path}' not found")
            else:
                parser = ConfigParsing(config_path)
                cube, errors = parser.parse_config()
                if errors:
                    self.handle_config_error(errors[0])
                else:
                    # Sucessfully parsed configuration and game is setup
                    self.cube = cube
                    if self.draw_detection_enabled:
                        state_hash = self.get_game_state_hash()
                        self.game_states[state_hash] = [0]
                    self.write_initial_state()

            if self.cube is None:
                self.cube = GameCube(10, 8, 1)
            self.validate_move = MoveValidator(self.cube)
            self.run_game_loop()

        except Exception as e:

            # Handles unexpected errors during game initialisation
            error_msg = f"Unexpected error: {str(e)}"
            self.write_to_output(error_msg)
        finally:
            # Ensures output file is properly closed
            if self.output_file:
                self.output_file.close()

    def run_forced_win_mode(self, config_path: str, max_moves: int):
        """
        Runs the game in forced win analysis mode.
        This mode analyses whether Player 1 can force a win from
        the give position within the specified move depth, without interactive gameplay.
        """

        # Set up output file for analysis results
        output_path = self.setup_output_file(config_path)
        try:
            config_path_obj = Path(config_path)
            if not config_path_obj.exists():
                self.write_to_output(f"Config file '{config_path}' not found")
                return
            parser = ConfigParsing(config_path)
            cube, errors = parser.parse_config()
            if errors:
                self.handle_config_error(errors[0])
                return

            self.cube = cube
            # Creates forced win detector and perform analysis
            dectector = ForcedWinDetector(self.cube, max_moves)
            can_force_win = dectector.can_force_win()
            # Output analysis result
            self.write_to_output("true" if can_force_win else "false")

        except Exception as e:
            error_msg = f"Unexpected erro in forced win mode: {str(e)}"
            self.write_to_output(error_msg)
        finally:
            # Ensures output file is closed properly
            if self.output_file:
                self.output_file.close()


class ForcedWinDetector:
    """
    This Analyses game positions to determine if a player can force a win.
    This class implements a simplified game tree in order to find winning sequences
    by exploring possible moves and counter -moves within a limited depth
    """
    def __init__(self, cube: GameCube, max_moves: int):
        """
        Initialises the forced win detector with a game state and search depth.
        """
        # The current game board state is being analysed
        self.cube = cube

        # Maximum search depth
        self.max_moves = max_moves

        # Preserved copy of the original game state for restoration
        self.original_cube = self.deep_copy_cube(cube)

    def deep_copy_cube(self, cube: GameCube) -> GameCube:
        """
        Creates a deepy copy of a GameCube instance.
        This method createse a completely independent copy of the game state that can
        be modified without affecting the original.
        Returns:
            GameCube: A new independent copy of the game board
        """
        # Create new cube with same dimensions
        new_cube = GameCube(cube.n, cube.m, cube.k)

        # Copy all pieces from original to new cube
        for z in range(cube.k):
            for y in range(cube.m):
                for x in range(cube.n):
                    original_piece = cube.get_piece(x, y, z)
                    # Create new Piece instance with same properties
                    new_piece = Piece(original_piece.symbol, original_piece.owner)
                    new_cube.set_piece(x, y, z, new_piece)
        return new_cube

    def copy_cube_state(self, source: GameCube, target: GameCube):
        """
        Copy the game state from one cube to another.
        This is more efficient than deepy_copy_cube when both cubes
        already exist with the same dimensions.
        """
        for z in range(source.k):
            for y in range(source.m):
                for x in range(source.n):
                    source_piece = source.get_piece(x, y, z)
                    # Create new Piece and place it in target cube
                    target.set_piece(x, y, z, Piece(source_piece.symbol, source_piece.owner))

    def can_force_win(self) -> bool:
        """
        Determines if Player 1 can force a win within the search depth
        This method implements a simplified minimax-like search:
        1. For each possible Player 1 move
        2. Check if the move immediately wins
        3. If not, check if PLayer 2 has any winning responses
        4. If player 2 has no winning responses, this is a forced win sequence

        """
        # Get all legal moves for Player 1 from the current position
        p1_moves = self.get_all_possible_moves(Player.PLAYER1)

        # Test each possible Player 1 move
        for move in p1_moves:
            # Create temporary cube to simulate the move
            temp_cube = GameCube(self.cube.n, self.cube.m, self.cube.k)
            self.copy_cube_state(self.cube, temp_cube)

            # Apply the move to the temporary cube
            move_applied, _ = self.apply_move_to_cube(temp_cube, move, Player.PLAYER2)

            # Skips if the move could not be applied
            if not move_applied:
                continue

            # Checks if this move immediately wins the game
            if self.does_move_win(temp_cube, move, Player.PLAYER1):
                # This move wins - now check if Player 2 can counter
                p2_can_win = False
                P2_moves = self.get_all_possible_moves_for_cube(temp_cube, Player.PLAYER2)

                # Checks all possible Player 2 responses
                for p2_move in P2_moves:
                    p2_temp_cube = GameCube(temp_cube.n, temp_cube.m, temp_cube.k)
                    self.copy_cube_state(temp_cube, p2_temp_cube)

                    # Apply Player 2's move
                    p2_move_applied, _ = self.apply_move_to_cube(p2_temp_cube, p2_move, Player.PLAYER2)

                    # Check if Player 2's move wins
                    if p2_move_applied and self.does_move_win(p2_temp_cube, p2_move, Player.PLAYER2):
                        p2_can_win = True
                        break       # Player 2 can counter with a winning move

                # If Player 2 has no winning response, this is a forced win
                if not p2_can_win:
                    return True
        return False        # No forced win sequence found

    def get_all_possible_moves(self, player: Player) -> List[str]:
        """
        Get all possible moves for a player from the current game state
        Returns:
            List[str]: List of all legal move strings for the player
        """
        return self.get_all_possible_moves_for_cube(self.cube, Player)

    def get_all_possible_moves_for_cube(self, cube: GameCube, player: Player) -> List[str]:
        """
        Generates all possible legal moves for a player from a given game state.
        This methods explores two types of moves:
        1.Rotation moves: Clocwise rotation of pieces at their current positions
        2.Movement moves: Moving piees to adjacent positions in 3D spaced
        Each type is generated both with and without the laser fire flag("F")
        Returns:
            List[str]: List of all legal move strings the palyer can make
        """
        # Accumulator for all generated legal moves
        moves = []

        # Move validator instance to check move legality
        validator = MoveValidator(cube)

        # Phase 1:Generate all rotation moves
        for z in range(cube.k):
            for y in range(cube.m):
                for x in range(cube.n):
                    piece = cube.get_piece(x, y, z)

                    # Check if this position contains a movable piece owned by the player
                    if not piece.is_empty() and piece.owner == player and not piece.is_sphinx():

                        # Generate clockwise rotation move
                        move_str = f"({x}, {y}, {z})C"

                        # Valid the rotation move is legal
                        is_valid, _ = validator.validate_move(move_str, player)
                        if is_valid:
                            # Add both regular and laser-fire versions
                            moves.append(move_str)
                            moves.append(move_str + "F")

        # Phase 2: Generate all movement moves to adjacent positions
        for z in range(cube.k):
            for y in range(cube.m):
                for x in range(cube.n):
                    piece = cube.get_piece(x, y, z)

                    # Check if this postition contatins a movable piece owned by the player
                    if not piece.is_empty() and piece.owner == player and not piece.is_sphinx():

                        # Explores all 26 possible adjacent positions in 3D space
                        # (3x3x3 cube centered on current position, excluding the center)
                        for dz in range(-1, 2):      # Layer offset: -1,0, +1
                            for dy in range(-1, 2):  # Row offset:-1, 0, +1
                                for dx in range(-1, 2):      # Column offset: -1, 0, +1
                                    # Skip the current position
                                    if dx == 0 and dy == 0 and dz == 0:
                                        continue

                                    # Calculates target position coordinates
                                    new_x, new_y, new_z = x + dx, y + dy, z + dz

                                    # Check if target position is within board boundaries
                                    if cube.is_valid_position(new_x, new_y, new_z):
                                        # Generates movement command string
                                        move_str = f"({x}, {y}, {z})M({new_x}, {new_y}, {new_z})"

                                        # Validates if the movement move is legal
                                        # FIXED: Added missing comma is parameter list
                                        is_valid, _ = validator.validate_move(move_str.PLAYER)
                                        if is_valid:
                                            # Add both regular and laserr-fire versions
                                            moves.append(move_str)
                                            moves.append(move_str + "F")
        return moves

    def apply_move_to_cube(self, cube: GameCube, move_str: str, player: Player) -> tuple[bool, str]:
        """
        Applies a move to a GameCube instance and modify its state accordingly.
        This method handles the actualy execution of moves on the game board,
        including rotation, movements, and special piece interactions like
        scarab swaps.It performs validation modifies the board state.
        """

        move_str = move_str.strip()

        # Checks for laser fire flag and remove it if present
        has_laser_flag = move_str.endswith("F")
        if has_laser_flag:
            move_str = move_str[:-1]

        # Quit command is not allwed in forced win analysis mode
        if move_str == "q":
            return False, "Quit not allowed in forced win mode"

        # inds the closing parenthesis of the source coordinates
        close_paren_idx = move_str.find(")", 1)
        if close_paren_idx == -1:
            return False, "Move does not conform to expected pattern"

        # Extract and parse source coordinates
        src_coords_str = move_str[1:close_paren_idx]
        src_parts = src_coords_str.split(",")
        if len(src_parts) != 3:
            return False, "Move does not conform to expected pattern"

        try:
            src_x = int(src_parts[0].strip())
            src_y = int(src_parts[1].strip())
            src_z = int(src_parts[2].strip())
        except ValueError:
            return False, "Move does not conform to expected pattern"

        # Validates whether source coordinates are withing board boundaries
        if not (0 <= src_x < cube.n and 0 <= src_y < cube.m and 0 <= src_z < cube.k):
            return False, f"The move {move_str} source is out of bounds"

        # Get the piece at the source position
        piece = cube.get_piece(src_x, src_y, src_z)
        if piece.is_empty():
            return False, f"The cell ({src_x}, {src_y}, {src_z}) is empty"

        # Verifies whether the piece belongs to the current player
        if piece.owner != player:
            player_num = "1" if player == Player.PLAYER1 else "2"
            return False, f"Player {player_num} does not control piece ({src_x}, {src_y}, {src_z})"

        # Sphinx pieces cannot be moved under any circumstances
        if piece.is_sphinx():
            return False, f"Piece ({src_x}, {src_y}, {src_z}) cannot be moved"

        # Extract the move type portion after the coordinates
        move_type_part = move_str[close_paren_idx + 1:]
        if not move_type_part:
            return False, "Move does not conform to expected pattern"

        # Handle clockwise rotation command
        if move_type_part == "C":
            # Pharaoh pieces don't rotate(they have no orientation)
            if not piece.is_pharaoh():
                piece.rotate_clockwise()
            return True, None

        # Handles anti-clockwise rotation command
        elif move_type_part == "A":
            # Pharaoh pieces don't rotate (they no orientation)
            if not piece.is_pharaoh():
                piece.rotate_anti_clockwise()
            return True, None

        # Handes movement command with destination coordinates
        elif move_type_part.startswith("M("):
            if not move_type_part.endswith(")"):
                return False, "Move does not conform to expected pattern"

            # Extracts and parse destination coordinates
            dst_coords_str = move_type_part[2:-1]     # Skip "M(" and trailing ")"
            dst_parts = dst_coords_str.split(",")
            if len(dst_parts) != 3:
                return False, "Move does not conform to expected pattern"

            try:
                dst_x = int(dst_parts[0].strip())
                dst_y = int(dst_parts[1].strip())
                dst_z = int(dst_parts[2].strip())
            except ValueError:
                return False, "Move does not conform to expected pattern"

            # Validate destination coordinates are withing board boundaries
            if not (0 <= dst_x < cube.n and 0 <= dst_y < cube.m and 0 <= dst_z < cube.k):
                return False, f"The move {move_str} destination is out of bounds"

            # Allow moving to same position
            if src_x == dst_x and src_y == dst_y and src_z == dst_z:
                return True, None

            # Pharaoh movement restrictions
            if piece.is_pharaoh():
                # Cannot move to lower layers (strategic hiding prevention)
                if dst_z < src_z:
                    return False, "Pharaoh cannot be moved to lower layer"
                # In single-layer games,cannot moveto non-existent higher layers
                if cube.k == 1 and dst_z > src_z:
                    return False, "Pharaoh cannot be moved to a higher layer when K=1"

            # Verify source destination are adjacent in 3D space
            if not cube.is_adjacent(src_x, src_y, src_z, dst_x, dst_y, dst_z):
                return False, (f"Piece at ({src_x}, {src_y}, {src_z})"
                               f" cannot be moved to ({dst_x}, {dst_y}, {dst_z}), not adjacent")

            # Gets the piece at the destination position(if any)
            dst_piece = cube.get_piece(dst_x, dst_y, dst_z)

            # Special handling for Scarab pieces - can swap with certain pieces
            if piece.is_scarab():
                if not dst_piece.is_empty():
                    # Scarabs can only swap with mirror pieces or Anubis
                    if dst_piece.is_mirror_piece() or dst_piece.is_anubis():
                        # Performs the swap: move destination piece to source , Scarab to destintaion
                        cube.set_piece(src_x, src_y, src_z, dst_piece)
                        cube.set_piece(dst_x, dst_y, dst_z, piece)
                        return True, None
                    else:
                        return False, (f"Piece at ({src_x}, {src_y}, {src_z})"
                                       f"cannot be moved to ({dst_x}, {dst_y}, {dst_z}), invalid scarab swap")
                else:
                    # Moving to empty space
                    cube.set_piece(dst_x, dst_y, dst_z, piece)
                    cube.set_piece(src_x, src_y, src_z, piece('.', Player.NEITHER))
                    return True, None
            else:
                # For non-Scarab pieeces, destination must be empty
                if dst_piece.is_empty():
                    cube.set_piece(dst_x, dst_y, dst_z, piece)
                    cube.set_piece(src_x, src_y, src_z, Piece('.', Player.NEITHER))
                    return True, None
                else:
                    return False, (f"Piece at ({src_x}, {src_y}, {src_z}) cannot be moved to "
                                   f" ({dst_x}, {dst_y}, {dst_z}), destination is already occupied")
        return False, "Move does not conform to expected pattern "

    def does_move_win(self, cube: GameCube, move_str: str, player: Player) -> bool:
        """
        Determines if executing a specific move would result in winning the game.
        A move wins if either:
        1.The move includes laser firing("F" suffix) AND the laser hits and destroys the opponents
          Pharaoh or
        2. The move itself captures the opponent's Pharaoh(less common)
          This method simulates the move on a temporary game state and checks if the opponent's
          Pharaoh is eliminated as a result
          Returns:
            bool: True if the move wins the game , False otherwise
        """
        # Create a temporary copy of the game state for simulation
        temp_cube = GameCube(cube.n, cube.m, cube.k)
        self.copy_cube_state(cube, temp_cube)

        # Remove laser fire suffix to get the base move (rotation or movement)
        move_without_laser = move_str.rstrip("F")

        # Apply the base move(rotatation or movement) to the temporary state
        success, error = self.apply_move_to_cube(temp_cube, move_without_laser, player)

        # If the move could not be applied, it doesnt win
        if not success:
            return False

        # Checks if this move includese laser firing
        if move_str.endswith("F"):
            # Creates laser simulator for the post move game state
            laser_simulator = LaserSimulator(temp_cube)

            # Determine who the opponent is

            opponent = Player.PLAYER2 if player == Player.PLAYER1 else Player.PLAYER1
            # fires the laser from the current player's perspective
            pharaoh_hit = laser_simulator.fire_laser(player)

            # If the laser hit a Pharaoh,verify it was the opponent's Pharaoh
            if pharaoh_hit:
                # Search the entire board to see if opponent's Pharaoh still exists
                opponent_pharaoh_found = False
                for z in range(temp_cube.k):
                    for y in range(temp_cube.m):
                        for x in range(temp_cube.n):
                            piece = temp_cube.get_piece(x, y, z)
                            # Check if this piece is a Pharaoh owned by the opponent
                            if piece.is_pharaoh() and piece.owner == opponent:
                                opponent_pharaoh_found = True
                                break       # Found opponent's Pharaoh
                        if opponent_pharaoh_found:
                            break           # Exit middle loop if pharoah found
                    if opponent_pharaoh_found:
                        break   # Exit outer loop if pharaoh found

                # This move wins if the laser hit and the opponents pharaoh is gone
                return not opponent_pharaoh_found

        return False


def main():
    """
    Main entry point for the Khet 3D game
    This function handles the command line argument parsing and launches the appropriate game mode
    based on the users input.
    It supports both interactive gameplay and analytical modes for forced win detection
    """
    # Create argument parser with program description
    parser = argparse.ArgumentParser(description="Khet 3D Game")

    # Defines command line arguments
    parser.add_argument('config_path', help='Path to configuration file')
    parser.add_argument('--draw-detection', action='store_true', help='Enable draw detection')
    parser.add_argument('--win-detection', type=int, help='Enable win detection with given depth')

    # Parses command line arguments
    args = parser.parse_args()

    # Creates the main game controller instance
    game = KhetGame()

    # Determines which game mode to run based on arguments
    if args.win_detection is not None:
        # Run in forced win analyst mode with specified search depth
        game.run_forced_win_mode(args.config_path, args.win_detection)
    else:
        # Runs in normal interactive gameplay mode
        game.draw_detection_enabled = args.draw_detection
        game.run(args.config_path)
    # The game should only run once, not twice


if __name__ == '__main__':
    main()
