import pygame
import math
import random

pygame.init()
pygame.font.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Colored 3D Cube")

# Lock mouse to window and hide cursor
pygame.event.set_grab(True)
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((400, 300))

clock = pygame.time.Clock()

# Colors
GREEN = (50, 255, 50)
DARK_GRAY = (50, 50, 50)
BLACK = (0, 0, 0)

font_small = pygame.font.Font(None, 36)
font_tiny = pygame.font.Font(None, 24)

# Six random colors for six faces
face_colors = [
    (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
    for _ in range(6)
]

# Cube vertices
cube_vertices = [
    (-1, -1, -1),
    (1, -1, -1),
    (1, 1, -1),
    (-1, 1, -1),
    (-1, -1, 1),
    (1, -1, 1),
    (1, 1, 1),
    (-1, 1, 1),
]

# Faces: vertex indices for each face
cube_faces = [
    [0, 3, 2, 1],  # Back
    [4, 5, 6, 7],  # Front
    [0, 1, 5, 4],  # Bottom
    [3, 7, 6, 2],  # Top
    [0, 4, 7, 3],  # Left
    [1, 2, 6, 5],  # Right
]

# Edges for wireframe
cube_edges = [
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 0),
    (4, 5),
    (5, 6),
    (6, 7),
    (7, 4),
    (0, 4),
    (1, 5),
    (2, 6),
    (3, 7),
]

# Rotation
rotation_x = 0.0
rotation_y = 0.0
rotation_z = 0.0

"""# Drag
drag_start = None
is_dragging = False
last_drag_pos = None"""


def rotate_point(point, rx, ry, rz):
    x, y, z = point
    cos_a, sin_a = math.cos(rx), math.sin(rx)
    y_new = y * cos_a - z * sin_a
    z_new = y * sin_a + z * cos_a
    y, z = y_new, z_new
    cos_b, sin_b = math.cos(ry), math.sin(ry)
    x_new = x * cos_b + z * sin_b
    z_new = -x * sin_b + z * cos_b
    x, z = x_new, z_new
    cos_c, sin_c = math.cos(rz), math.sin(rz)
    x_new = x * cos_c - y * sin_c
    y_new = x * sin_c + y * cos_c
    x, y = x_new, y_new
    return (x, y, z)


def project_point(point):
    x, y, z = point
    distance = 4.0
    factor = distance / (distance + z)
    sx = x * 150 * factor + 400
    sy = -y * 150 * factor + 300
    return (sx, sy, z)


def cross_product(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot_product(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def subtract(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r:
                rotation_x = rotation_y = rotation_z = 0.0
    # Get relative mouse movement
    mouse_vector = pygame.mouse.get_rel()

    dx, dy = mouse_vector

    # Camera rotation
    sensitivity = 0.005

    rotation_y += dx * sensitivity
    rotation_x += dy * sensitivity

    screen.fill(BLACK)

    # Rotate and project
    rotated = [
        rotate_point(v, rotation_x, rotation_y, rotation_z) for v in cube_vertices
    ]
    projected = [project_point(v) for v in rotated]

    # Build faces with depth and visibility
    faces_to_draw = []
    for i, face in enumerate(cube_faces):
        face_proj = [projected[face[j]] for j in range(4)]
        face_rot = [rotated[face[j]] for j in range(4)]

        # Compute normal from first three vertices
        v0, v1, v2 = face_rot[0], face_rot[1], face_rot[2]
        edge1 = subtract(v1, v0)
        edge2 = subtract(v2, v0)
        normal = cross_product(edge1, edge2)

        # Camera is at (0, 0, -distance), looking toward +z
        # Use a small threshold to avoid rejecting faces near the edge
        view_dir = (0, 0, -1)
        dot = dot_product(normal, view_dir)

        # FIX: Use a small threshold so faces aren't rejected when nearly parallel
        if dot > 0.001:
            avg_z = sum(p[2] for p in face_proj) / 4
            faces_to_draw.append((avg_z, face_proj, face_colors[i]))

    # Painter's algorithm: far first
    faces_to_draw.sort(key=lambda f: f[0], reverse=True)

    # Draw faces
    for _, proj, color in faces_to_draw:
        screen_points = [(int(p[0]), int(p[1])) for p in proj]
        pygame.draw.polygon(screen, color, screen_points, 0)

        # Wireframe overlay
    # Draw ALL 12 cube edges
    for edge in cube_edges:
        start = projected[edge[0]]
        end = projected[edge[1]]

        pygame.draw.line(
            screen,
            (200, 200, 200),
            (int(start[0]), int(start[1])),
            (int(end[0]), int(end[1])),
            2,
        )

    # Draw all 8 vertices
    for vertex in projected:
        pygame.draw.circle(screen, GREEN, (int(vertex[0]), int(vertex[1])), 4)

    # Instructions
    screen.blit(font_small.render("Click and drag to rotate", True, GREEN), (20, 560))
    screen.blit(
        font_tiny.render("Press 'R' to reset | ESC to quit", True, DARK_GRAY), (20, 585)
    )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
