# Bouncing Ball in Spinning Hexagon

A Python simulation of a ball bouncing inside a rotating hexagon, featuring gravity, friction, and realistic physics collisions.

## Requirements

- Python 3.x
- pygame

## Installation

1. Create a virtual environment (optional but recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running

Run the simulation:
```bash
python bouncing_ball_hexagon.py
```

## Controls

- **R**: Reset the simulation

## Physics Details

- **Gravity**: Constant downward acceleration.
- **Friction**: Air resistance reduces velocity over time.
- **Wall Collisions**: The ball bounces off the rotating walls. The reflection accounts for the wall's instantaneous velocity at the point of impact, transferring momentum from the spin to the ball.
- **Sub-stepping**: The physics simulation runs multiple steps per frame for stability.

