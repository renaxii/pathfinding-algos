import pygame
import asyncio

from algorithms import bfs, dfs, dijkstra, astar

pygame.init()

# Window settings
WIDTH = 800
ROWS = 16
COLS = 20
CELL_SIZE = 40

GRID_TOP = 96
HEIGHT = GRID_TOP + ROWS * CELL_SIZE

# Colors
WHITE = (245, 245, 245)
BLACK = (30, 35, 45)
GREEN = (80, 190, 120)
RED = (220, 90, 90)
BLUE = (130, 190, 230)
YELLOW = (245, 210, 100)
GRID_COLOR = (190, 195, 200)

PANEL_COLOR = (250, 250, 250)
BUTTON_COLOR = (235, 239, 242)
SELECTED_COLOR = (218, 233, 226)
RUN_COLOR = (75, 120, 150)
TEXT_COLOR = (45, 55, 65)
SELECTED_TEXT = (45, 95, 70)

# Set up window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pathfinding Visualizer")

font = pygame.font.SysFont("Arial", 16, bold=True)
small_font = pygame.font.SysFont("Arial", 13)

# Available algorithms
algorithms = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "A*": astar
}

selected_algorithm = "BFS"

# Algorithm selection buttons
button_width = 132
button_height = 42
button_gap = 8
button_y = 12
button_start_x = 12

algorithm_buttons = {}

for i, name in enumerate(algorithms):
    x = button_start_x + i * (button_width + button_gap)

    algorithm_buttons[name] = pygame.Rect(
        x, button_y, button_width, button_height
    )

# Run button
run_button = pygame.Rect(578, button_y, 210, button_height)

# Grid: False = empty, True = wall
grid = [[False for _ in range(COLS)] for _ in range(ROWS)]

# Start and end positions
start = (1, 1)
end = (14, 18)

# Animation variables
animation_order = []
animation_index = 0

explored = set()
final_path = []
path_cells = set()

frame_counter = 0
animating = False

# Dragging variables
moving_start = False
moving_end = False
wall_mode = None


def reset_search():
    global animation_order, animation_index
    global explored, final_path, path_cells
    global frame_counter, animating

    animation_order = []
    animation_index = 0

    explored.clear()
    final_path = []
    path_cells.clear()

    frame_counter = 0
    animating = False


def edit_wall(cell, make_wall):
    row, col = cell

    if cell == start or cell == end:
        return

    if grid[row][col] != make_wall:
        grid[row][col] = make_wall
        reset_search()


def run_search():
    global animation_order, animation_index
    global explored, final_path, path_cells
    global frame_counter, animating

    search_function = algorithms[selected_algorithm]

    animation_order, final_path = search_function(
        grid, start, end
    )

    animation_index = 0
    explored = set()
    path_cells = set()
    frame_counter = 0

    animating = True

    print("Algorithm:", selected_algorithm)
    print("Visited cells:", len(animation_order))
    print("Path length:", len(final_path))

    if not final_path:
        print("No path found!")


def draw_interface():
    # Top panel
    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        (0, 0, WIDTH, GRID_TOP)
    )

    # Algorithm buttons
    for name, rect in algorithm_buttons.items():

        selected = name == selected_algorithm

        color = SELECTED_COLOR if selected else BUTTON_COLOR
        text_color = SELECTED_TEXT if selected else TEXT_COLOR

        pygame.draw.rect(
            screen, color, rect, border_radius=8
        )

        label = font.render(name, True, text_color)

        screen.blit(
            label,
            label.get_rect(center=rect.center)
        )

    # Run button
    pygame.draw.rect(
        screen,
        RUN_COLOR,
        run_button,
        border_radius=8
    )

    run_text = font.render(
        "Run search",
        True,
        WHITE
    )

    screen.blit(
        run_text,
        run_text.get_rect(center=run_button.center)
    )

    # Instructions
    instruction = small_font.render(
        "Select an algorithm  |  Press SPACE to run",
        True,
        TEXT_COLOR
    )

    screen.blit(instruction, (14, 65))

    status = small_font.render(
        f"Selected: {selected_algorithm}",
        True,
        SELECTED_TEXT
    )

    screen.blit(
        status,
        (WIDTH - status.get_width() - 14, 65)
    )


def draw_grid():
    screen.fill(WHITE)

    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL_SIZE
            y = GRID_TOP + row * CELL_SIZE
            cell = (row, col)

            color = WHITE

            # Walls
            if grid[row][col]:
                color = BLACK

            # Explored cells
            elif cell in explored:
                color = BLUE

            # Shortest path
            if cell in path_cells:
                color = YELLOW

            # Start and end
            if cell == start:
                color = GREEN
            elif cell == end:
                color = RED

            pygame.draw.rect(
                screen,
                color,
                (x, y, CELL_SIZE, CELL_SIZE)
            )

            pygame.draw.rect(
                screen,
                GRID_COLOR,
                (x, y, CELL_SIZE, CELL_SIZE),
                1
            )

    draw_interface()


def get_cell(mouse_pos):
    x, y = mouse_pos

    col = x // CELL_SIZE
    row = (y - GRID_TOP) // CELL_SIZE

    if (
        GRID_TOP <= y < HEIGHT
        and 0 <= row < ROWS
        and 0 <= col < COLS
    ):
        return (row, col)

    return None


async def main():
    global start, end
    global moving_start, moving_end, wall_mode
    global animation_order, animation_index
    global explored, final_path, path_cells
    global frame_counter, animating
    global selected_algorithm

    running = True

    while running:

        # Handle events
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            # Mouse pressed
            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    # Check algorithm buttons
                    for name, rect in algorithm_buttons.items():

                        if rect.collidepoint(event.pos):
                            selected_algorithm = name
                            reset_search()

                    # Check run button
                    if run_button.collidepoint(event.pos):
                        run_search()

                    # Check grid
                    cell = get_cell(event.pos)

                    if cell is not None:

                        # Move start
                        if cell == start:
                            moving_start = True
                            wall_mode = None

                        # Move end
                        elif cell == end:
                            moving_end = True
                            wall_mode = None

                        # Place or remove walls
                        else:
                            wall_mode = not grid[cell[0]][cell[1]]
                            edit_wall(cell, wall_mode)

            # Mouse moving
            if event.type == pygame.MOUSEMOTION:

                cell = get_cell(event.pos)

                if cell is not None:
                    buttons = pygame.mouse.get_pressed()

                    # Move start
                    if moving_start and buttons[0]:

                        if not grid[cell[0]][cell[1]] and cell != end:
                            start = cell
                            reset_search()

                    # Move end
                    elif moving_end and buttons[0]:

                        if not grid[cell[0]][cell[1]] and cell != start:
                            end = cell
                            reset_search()

                    # Place or remove walls
                    elif wall_mode is not None and buttons[0]:
                        edit_wall(cell, wall_mode)

            # Mouse released
            if event.type == pygame.MOUSEBUTTONUP:

                if event.button == 1:
                    moving_start = False
                    moving_end = False
                    wall_mode = None

            # Keyboard
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:
                    run_search()

        # Animate algorithm
        if animating:

            frame_counter += 1

            if frame_counter >= 3:
                frame_counter = 0

                if animation_index < len(animation_order):

                    explored.add(
                        animation_order[animation_index]
                    )

                    animation_index += 1

                else:
                    animating = False
                    path_cells = set(final_path)

        # Draw everything
        draw_grid()
        pygame.display.flip()

        # Allow browser event loop to process tasks
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())