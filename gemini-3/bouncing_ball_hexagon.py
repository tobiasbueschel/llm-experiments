import pygame
import math

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60
HEXAGON_RADIUS = 250
ROTATION_SPEED = 0.03  # radians per frame
GRAVITY = 0.5
FRICTION = 0.99  # Air resistance per frame
BOUNCE_DAMPING = 0.8  # Restitution coefficient (bounciness)
BALL_RADIUS = 15

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
BLUE = (50, 150, 255)

def vec_sub(v1, v2): return (v1[0] - v2[0], v1[1] - v2[1])
def vec_add(v1, v2): return (v1[0] + v2[0], v1[1] + v2[1])
def vec_dot(v1, v2): return v1[0] * v2[0] + v1[1] * v2[1]
def vec_scale(v, s): return (v[0] * s, v[1] * s)
def vec_len(v): return math.sqrt(v[0]**2 + v[1]**2)
def vec_norm(v):
    l = vec_len(v)
    if l == 0: return (0, 0)
    return (v[0]/l, v[1]/l)

class Ball:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.vx = 5.0
        self.vy = 0.0

    def update(self):
        self.vy += GRAVITY
        self.vx *= FRICTION
        self.vy *= FRICTION
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen):
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.radius)

def get_hexagon_vertices(center, radius, angle):
    vertices = []
    for i in range(6):
        theta = angle + i * (2 * math.pi / 6)
        x = center[0] + radius * math.cos(theta)
        y = center[1] + radius * math.sin(theta)
        vertices.append((x, y))
    return vertices

def closest_point_on_segment(p, a, b):
    ab = vec_sub(b, a)
    ap = vec_sub(p, a)
    ab_len_sq = ab[0]**2 + ab[1]**2
    if ab_len_sq == 0: return a
    t = vec_dot(ap, ab) / ab_len_sq
    t = max(0, min(1, t))
    return vec_add(a, vec_scale(ab, t))

def resolve_collision(ball, vertices, center, angular_velocity):
    # Check collision with each wall
    for i in range(6):
        p1 = vertices[i]
        p2 = vertices[(i + 1) % 6]

        # Calculate wall normal pointing INWARDS to the hexagon center
        edge = vec_sub(p2, p1)
        # Normal candidates: (-y, x) or (y, -x)
        n1 = (-edge[1], edge[0])
        c_rel = vec_sub(center, p1)

        # Choose the one pointing towards center
        if vec_dot(n1, c_rel) > 0:
            normal = vec_norm(n1)
        else:
            normal = vec_norm((edge[1], -edge[0]))

        closest = closest_point_on_segment((ball.x, ball.y), p1, p2)
        dist_vec = vec_sub((ball.x, ball.y), closest)

        # Distance from ball center to the closest point on the segment
        dist = vec_len(dist_vec)

        # Check if ball is overlapping with the wall
        # We check if the ball is on the "wrong" side of the wall plane or just close enough
        # Project ball-to-closest vector onto the normal.
        # If the ball is inside, (ball - closest) dot normal should be positive.
        # But let's just use distance threshold.

        # Important: Handle the case where the ball is slightly outside.
        # Vector from p1 to ball
        p1_ball = vec_sub((ball.x, ball.y), p1)
        perp_dist = vec_dot(p1_ball, normal)

        # If perp_dist is less than radius, we might have a collision
        # But we also need to ensure we are within the segment bounds (handled by closest_point logic implicitly if we use distance)

        # Simplified check: purely distance based, assuming we want to keep ball inside.
        # However, standard polygon containment is tricky.
        # Simpler approach:
        # Treat walls as infinite planes for collision, but capped by segments?
        # No, segment distance is robust.

        if dist < ball.radius:
             # Use the pre-calculated inward normal for reflection
             # This prevents issues where dist_vec is zero or wonky

             # Check if we are actually hitting this segment "from the inside" or if we are tunneling
             # If we use the 'closest' point, we are safe.

             overlap = ball.radius - dist

             # If the ball center is somehow PAST the wall (outside), dist calculation still works
             # but we need to make sure we push it back IN.
             # The 'normal' points IN.
             # We should push the ball in the direction of 'normal' if it's stuck.

             # Check which side of the wall the ball is on using cross product or dot product with normal
             # p1_ball dot normal gives distance from line.
             # If < radius, collision.

             # Refined check:
             if perp_dist < ball.radius:
                 # Make sure we are within the segment length roughly (closest point check)
                 if vec_len(vec_sub(closest, (ball.x, ball.y))) < ball.radius:

                     # Push out
                     # If perp_dist is negative, we are OUTSIDE. We need to push by (radius - perp_dist) along normal.
                     # If perp_dist is positive (0 to radius), we are INSIDE. Push by (radius - perp_dist) along normal.
                     push_amt = ball.radius - perp_dist
                     ball.x += normal[0] * push_amt
                     ball.y += normal[1] * push_amt

                     # Recalculate closest point for velocity calculation after push?
                     # Technically strictly needed, but small error is fine.

                     # Velocity of the wall at the impact point
                     r = vec_sub(closest, center)
                     wall_vx = -angular_velocity * r[1]
                     wall_vy = angular_velocity * r[0]

                     rel_vx = ball.vx - wall_vx
                     rel_vy = ball.vy - wall_vy

                     vel_dot_normal = rel_vx * normal[0] + rel_vy * normal[1]

                     # Only bounce if moving towards the wall
                     if vel_dot_normal < 0:
                         j = -(1 + BOUNCE_DAMPING) * vel_dot_normal
                         ball.vx += j * normal[0]
                         ball.vy += j * normal[1]

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Bouncing Ball in Spinning Hexagon")
    clock = pygame.time.Clock()

    center = (WIDTH // 2, HEIGHT // 2)
    ball = Ball(center[0], center[1] - 50, BALL_RADIUS)
    rotation_angle = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # Reset
                    ball.x, ball.y = center[0], center[1] - 50
                    ball.vx, ball.vy = 5, 0
                    rotation_angle = 0

        # Update
        # Sub-stepping for stability
        steps = 4
        dt = 1.0 / steps
        for _ in range(steps):
            rotation_angle += ROTATION_SPEED * dt

            # Gravity per step
            ball.vy += GRAVITY * dt

            # Friction per step (scaled roughly)
            ball.vx *= pow(FRICTION, dt)
            ball.vy *= pow(FRICTION, dt)

            ball.x += ball.vx * dt
            ball.y += ball.vy * dt

            vertices = get_hexagon_vertices(center, HEXAGON_RADIUS, rotation_angle)
            resolve_collision(ball, vertices, center, ROTATION_SPEED)

        # Failsafe: if ball is too far, reset
        if vec_len(vec_sub((ball.x, ball.y), center)) > HEXAGON_RADIUS * 2:
            ball.x, ball.y = center
            ball.vx, ball.vy = 0, 0

        # Draw
        screen.fill(BLACK)
        vertices = get_hexagon_vertices(center, HEXAGON_RADIUS, rotation_angle)
        pygame.draw.polygon(screen, BLUE, vertices, 5)
        ball.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()

