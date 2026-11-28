from collections import deque
import heapq
import itertools


# Directions: up, down, left, right
DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
]


def get_neighbors(grid, current):
    rows = len(grid)
    cols = len(grid[0])

    row, col = current

    for dr, dc in DIRECTIONS:
        new_row = row + dr
        new_col = col + dc

        neighbor = (new_row, new_col)

        # Check grid boundaries
        if not (0 <= new_row < rows and 0 <= new_col < cols):
            continue

        # Skip walls
        if grid[new_row][new_col]:
            continue

        yield neighbor


def reconstruct_path(previous, start, end):
    path = []

    if end not in previous and start != end:
        return path

    current = end

    while current != start:
        path.append(current)
        current = previous[current]

    path.append(start)
    path.reverse()

    return path


# Breadth-First Search (BFS)
def bfs(grid, start, end):
    queue = deque([start])

    visited = {start}
    previous = {}

    exploration_order = []

    while queue:
        current = queue.popleft()
        exploration_order.append(current)

        if current == end:
            break

        for neighbor in get_neighbors(grid, current):

            if neighbor in visited:
                continue

            visited.add(neighbor)
            previous[neighbor] = current
            queue.append(neighbor)

    path = reconstruct_path(previous, start, end)

    return exploration_order, path


# Depth-First Search (DFS)
def dfs(grid, start, end):
    stack = [start]

    visited = {start}
    previous = {}

    exploration_order = []

    while stack:
        current = stack.pop()
        exploration_order.append(current)

        if current == end:
            break

        for neighbor in get_neighbors(grid, current):

            if neighbor in visited:
                continue

            visited.add(neighbor)
            previous[neighbor] = current
            stack.append(neighbor)

    path = reconstruct_path(previous, start, end)

    return exploration_order, path


# Dijkstra's Algorithm
def dijkstra(grid, start, end):
    counter = itertools.count()

    priority_queue = [(0, next(counter), start)]

    distances = {start: 0}
    previous = {}

    visited = set()
    exploration_order = []

    while priority_queue:
        current_distance, _, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)
        exploration_order.append(current)

        if current == end:
            break

        for neighbor in get_neighbors(grid, current):

            new_distance = current_distance + 1

            if new_distance < distances.get(neighbor, float("inf")):

                distances[neighbor] = new_distance
                previous[neighbor] = current

                heapq.heappush(
                    priority_queue,
                    (new_distance, next(counter), neighbor)
                )

    path = reconstruct_path(previous, start, end)

    return exploration_order, path


# A* Search
def astar(grid, start, end):
    counter = itertools.count()

    def heuristic(cell):
        row, col = cell
        end_row, end_col = end

        # Manhattan distance
        return abs(row - end_row) + abs(col - end_col)

    # Priority queue stores: (f_score, tie_breaker, cell)
    priority_queue = [
        (heuristic(start), next(counter), start)
    ]

    g_score = {start: 0}
    previous = {}

    visited = set()
    exploration_order = []

    while priority_queue:
        _, _, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)
        exploration_order.append(current)

        if current == end:
            break

        for neighbor in get_neighbors(grid, current):

            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbor, float("inf")):

                g_score[neighbor] = tentative_g
                previous[neighbor] = current

                f_score = tentative_g + heuristic(neighbor)

                heapq.heappush(
                    priority_queue,
                    (f_score, next(counter), neighbor)
                )

    path = reconstruct_path(previous, start, end)

    return exploration_order, path