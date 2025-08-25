# Simulations

A collection of physics simulations and demos. The primary script in this repository is a fast, stable particle simulation that spawns **non-overlapping balls** and simulates elastic collisions using a spatial-hash for efficient collision detection.

> **Main file:** `particles.py`

---

## Overview

The `particles.py` demo creates a window filled with many small circular particles (balls) that move, collide elastically, and bounce off the window edges. The simulation focuses on stability and performance: it uses positional correction in collisions, an elastic impulse solver for equal-mass particles, and a spatial hash (grid) to reduce pairwise collision checks.

This repo currently includes:

* `particles.py` — the particle simulation demo.
* `.gitattributes` — simple repo attributes to normalize line endings.

---

## Features

* Non-overlapping spawn of up to thousands of particles (configurable).
* Efficient collision detection using a spatial hash (grid cells).
* Elastic, equal-mass collisions with positional correction.
* Optional gravity, global drag, velocity clamping, and vector visualization.
* Keyboard controls for runtime interaction.

---

## Requirements

* Python 3.8+
* [pygame](https://www.pygame.org/)

Install dependencies with pip:

```bash
pip install pygame
```

---

## Running

From the repository root, run:

```bash
python particles.py
```

The simulation window will open. Close the window or press `Esc` to quit.

---

## Controls

* `Space` — Pause / Resume simulation
* `G` — Toggle gravity on/off
* `V` — Toggle drawing velocity vectors
* `R` — Randomize particle velocities
* `Esc` — Quit

These are implemented in the main event loop of `particles.py`.

---

## Configuration (tweakable constants)

At the top of `particles.py` you can change the simulation behavior by editing constants:

* `WIDTH, HEIGHT` — window size in pixels.
* `RADIUS` — particle radius (px).
* `N_BALLS` — number of particles to spawn.
* `BORDER_PAD` — extra padding from window edges when spawning / clamping.
* `MAX_SPAWN_TRIES` — how many attempts the spawner will make to place non-overlapping balls.
* `MOBILE` — when `True`, particles are given initial random velocities; `False` leaves them static.
* `GRAVITY_ACC` — gravity acceleration vector (px/s²).
* `REST_COEFF` — coefficient of restitution (1.0 is perfectly elastic).
* `GLOBAL_DRAG` — slight air resistance applied each frame.
* `MAX_SPEED` — maximum velocity magnitude (clamping to avoid numerical instability).
* `CELL_SIZE` — spatial hash cell size; recommended \~ `2 * RADIUS + 2`.

Tweak these values to test different regimes (low-density, high-density, micro vs macro behaviors).

---

## Implementation notes

* **Non-overlapping spawn:** The spawner attempts to place `N_BALLS` without overlap and will raise a `RuntimeError` if it cannot after `MAX_SPAWN_TRIES`. Reduce `N_BALLS` or `RADIUS` if you hit this.

* **Collision resolution:** Uses equal-mass impulse with restitution and positional correction to avoid tunneling and sticky overlaps.

* **Spatial hashing:** A simple grid reduces collision checks from O(n²) to near-linear cost for reasonable distributions.

* **Stability tips:** Lowering `dt` (higher frame-rate) and ensuring `MAX_SPEED` is reasonable improves numerical stability. Increasing `CELL_SIZE` too much will reduce accuracy of neighbor queries.

---

## Performance

The script is tuned for speed and stability (frame cap at 120 Hz). If you want to run many thousands of particles, consider:

* Increasing `CELL_SIZE` slightly for sparse distributions.
* Reducing `RADIUS` and increasing `N_BALLS` slowly to find the balance for your machine.
* Disabling vector drawing (`show_vectors`) for faster rendering.

---

## Contributing

Contributions are welcome. Ideas:

* Add configurable command-line options (argparse) for runtime parameters.
* Implement variable masses and radii.
* Add recording/export of simulation data (CSV or images).
* Add a GUI to tweak parameters live.

Please open issues or pull requests.

---

## License

This project is provided under the MIT License — feel free to use and modify for educational or personal projects.

---

## Acknowledgements

Thanks for checking out the simulation. If you want me to add usage examples, a small performance benchmark, or package the demo with an executable, open an issue or ask here and I can help.
