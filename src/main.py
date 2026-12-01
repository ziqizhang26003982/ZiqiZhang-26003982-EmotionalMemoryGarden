#Emotional Memory Garden
import random
import time
import math
from pathlib import Path

import sounddevice as sd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection

SCRIPT_FOLDER = Path(__file__).parent
img_path = SCRIPT_FOLDER.parent / "media" / "memory.jpg"

# ==================================
# 1. MemoryCell: Create memory cells
# ==================================

class MemoryCell:

    def __init__(self, state=0):
        self.state = state
        self.age = 0

    def decide(self, neighbours, sound_level):

        # Empty: waiting for new memories
        if self.state == 0:

            if neighbours >= 2 and sound_level > 0.5:
                self.state = 1
                self.age = 0

        # Growing: a new memory is forming
        elif self.state == 1:

            self.age += 1

            if self.age >= 2:
                self.state = 2
                self.age = 0

        # Existing: a memory is being kept
        elif self.state == 2:

            if sound_level < 0.2:
                self.age += 1
            else:
                self.age = 0

            if self.age >= 6:
                self.state = 3
                self.age = 0

        # Fading: a memory is disappearing
        elif self.state == 3:

            self.age += 1

            if self.age >= 2:
                self.state = 0
                self.age = 0


# ==================================
# 2. MemoryGarden: Manage the garden
# ==================================

class MemoryGarden:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.grid = []

        for y in range(height):

            row = []

            for x in range(width):
                row.append(MemoryCell())

            self.grid.append(row)

    # Count active neighbouring cells
    def count_neighbours(self, x, y):

        count = 0

        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:

                if dx == 0 and dy == 0:
                    continue

                nx = x + dx
                ny = y + dy

                if 0 <= nx < self.width and 0 <= ny < self.height:

                    state = self.grid[ny][nx].state

                    if state == 1 or state == 2:
                        count = count + 1

        return count

    # Update all cells
    def step(self, sound_level):

        new_grid = []

        for y in range(self.height):

            new_row = []

            for x in range(self.width):

                old_cell = self.grid[y][x]

                new_cell = MemoryCell(old_cell.state)
                new_cell.age = old_cell.age

                neighbours = self.count_neighbours(x, y)

                new_cell.decide(neighbours, sound_level)

                new_row.append(new_cell)

            new_grid.append(new_row)

        self.grid = new_grid

        # Generate new memories according to sound intensity
        number_of_new_cells = int(sound_level * 5)

        for i in range(number_of_new_cells):

            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)

            if self.grid[y][x].state == 0:
                self.grid[y][x].state = 1
                self.grid[y][x].age = 0

    # Display the garden
    def display(self):

        symbols = {
            0: ".",
            1: "*",
            2: "O",
            3: "~"
        }

        for y in range(self.height):

            row = ""

            for x in range(self.width):

                state = self.grid[y][x].state

                row += symbols[state] + " "

            print(row)

# ==================================
# 3. GardenVisualizer: Draw the memory garden
# ==================================

class GardenVisualizer:

    # Warm colour palette
    COLORS = {
        1: "#F5B6C8",  # Growing
        2: "#F05A70",  # Existing
        3: "#B77AAB"   # Fading
    }

    def __init__(self):

        plt.ion()

        self.fig, self.ax = plt.subplots(figsize=(9, 8))

        # Keep the original memory.jpg background
        self.background_image = plt.imread(img_path)

        self.frame = 0

        self.width = 20
        self.height = 20

        self.fig.canvas.manager.set_window_title(
            "Emotional Memory Garden"
        )

        # Create stable background dust particles
        rng = np.random.default_rng(18)

        self.dust_x = rng.uniform(
            -0.5, self.width - 0.5, 150
        )

        self.dust_y = rng.uniform(
            -0.5, self.height - 0.5, 150
        )

        self.dust_size = rng.uniform(
            1.0, 5.0, 150
        )

    # ----------------------------------
    # Get active memory cells
    # ----------------------------------

    def get_active_cells(self, garden):

        active = []

        for y in range(garden.height):
            for x in range(garden.width):

                cell = garden.grid[y][x]

                if cell.state == 0:
                    continue

                # Fading memories gradually lose intensity
                if cell.state == 3:
                    strength = max(
                        0.12, 0.72 - cell.age * 0.22
                    )

                elif cell.state == 1:
                    strength = 0.72

                else:
                    strength = 0.88

                active.append({
                    "x": float(x),
                    "y": float(y),
                    "state": cell.state,
                    "age": cell.age,
                    "strength": strength
                })

        return active

    # ----------------------------------
    # Background particles
    # ----------------------------------

    def draw_background_dust(self):

        self.ax.scatter(
            self.dust_x,
            self.dust_y,
            s=self.dust_size,
            c="#F6DCE8",
            alpha=0.055,
            linewidths=0,
            zorder=1
        )

    # ----------------------------------
    # Transparent memory surfaces
    # ----------------------------------

    def draw_translucent_surfaces(
        self, garden, active_lookup
    ):

        polygons = []
        face_colors = []

        for y in range(garden.height - 1):
            for x in range(garden.width - 1):

                a = active_lookup.get((x, y))
                b = active_lookup.get((x + 1, y))
                c = active_lookup.get((x, y + 1))
                d = active_lookup.get((x + 1, y + 1))

                triangles = []

                if a and b and c:
                    triangles.append((a, b, c))

                if b and c and d:
                    triangles.append((b, d, c))

                for triangle in triangles:

                    points = [
                        (item["x"], item["y"])
                        for item in triangle
                    ]

                    average_strength = sum(
                        item["strength"] for item in triangle
                    ) / 3.0

                    polygons.append(points)

                    face_colors.append(
                        (
                            0.95,
                            0.35,
                            0.52,
                            0.035 * average_strength
                        )
                    )

        if polygons:

            surface_collection = PolyCollection(
                polygons,
                facecolors=face_colors,
                edgecolors="none",
                zorder=2
            )

            self.ax.add_collection(surface_collection)

    # ----------------------------------
    # Fine connecting lines
    # ----------------------------------

    def draw_connection_lines(
        self, garden, active_lookup
    ):

        segments = []
        line_colors = []

        for (x, y), item in active_lookup.items():

            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):

                    if dx == 0 and dy == 0:
                        continue

                    nx = x + dx
                    ny = y + dy

                    if (nx, ny) not in active_lookup:
                        continue

                    # Avoid drawing the same line twice
                    if (ny, nx) < (y, x):
                        continue

                    other = active_lookup[(nx, ny)]

                    # Slight movement creates a less rigid structure
                    phase = self.frame * 0.035

                    offset_x = 0.045 * np.sin(
                        phase + x * 0.7 + y
                    )

                    offset_y = 0.045 * np.cos(
                        phase + y * 0.6 + x
                    )

                    p1 = (
                        item["x"] + offset_x,
                        item["y"] + offset_y
                    )

                    p2 = (
                        other["x"] - offset_x,
                        other["y"] - offset_y
                    )

                    segments.append([p1, p2])

                    alpha = 0.12 * min(
                        item["strength"],
                        other["strength"]
                    )

                    line_colors.append(
                        (1.0, 0.55, 0.68, alpha)
                    )

        if segments:

            line_collection = LineCollection(
                segments,
                colors=line_colors,
                linewidths=0.55,
                zorder=3
            )

            self.ax.add_collection(line_collection)

    # ----------------------------------
    # Floating translucent particles
    # ----------------------------------

    def draw_particles(self, active_cells):

        particle_x = {1: [], 2: [], 3: []}
        particle_y = {1: [], 2: [], 3: []}
        particle_alpha = {1: [], 2: [], 3: []}
        particle_size = {1: [], 2: [], 3: []}

        for item in active_cells:

            x = item["x"]
            y = item["y"]
            state = item["state"]
            strength = item["strength"]

            # Each memory cell creates four small particles
            for particle_index in range(4):

                phase = (
                    self.frame * 0.035
                    + x * 1.71
                    + y * 2.13
                    + particle_index * 2.4
                )

                # Smooth drifting movement
                drift_x = (
                    0.16 * np.sin(phase)
                    + 0.055 * np.cos(phase * 1.7)
                )

                drift_y = (
                    0.16 * np.cos(phase * 0.83)
                    + 0.05 * np.sin(phase * 1.4)
                )

                angle = (
                    particle_index * (np.pi / 2)
                    + phase * 0.18
                )

                radius = 0.10 + 0.045 * particle_index

                px = (
                    x + drift_x + radius * np.cos(angle)
                )

                py = (
                    y + drift_y + radius * np.sin(angle)
                )

                pulse = 0.72 + 0.28 * np.sin(phase * 1.3)

                alpha = strength * pulse

                particle_x[state].append(px)
                particle_y[state].append(py)
                particle_alpha[state].append(alpha)

                particle_size[state].append(
                    5.0 + 3.0 * (particle_index % 3)
                )

        # Draw fading particles first
        for state in (3, 1, 2):

            if not particle_x[state]:
                continue

            color = self.COLORS[state]

            xs = np.asarray(particle_x[state])
            ys = np.asarray(particle_y[state])
            alphas = np.asarray(particle_alpha[state])
            sizes = np.asarray(particle_size[state])

            # Outer glow
            self.ax.scatter(
                xs,
                ys,
                s=sizes * 8,
                c=color,
                alpha=0.055,
                linewidths=0,
                zorder=4
            )

            # Inner glow
            self.ax.scatter(
                xs,
                ys,
                s=sizes * 2.8,
                c=color,
                alpha=0.16,
                linewidths=0,
                zorder=5
            )

            # Small translucent particle cores
            self.ax.scatter(
                xs,
                ys,
                s=sizes,
                c=color,
                alpha=np.clip(
                    alphas * 0.52, 0.035, 0.48
                ),
                linewidths=0,
                zorder=6
            )

    # ----------------------------------
    # Main update function
    # ----------------------------------

    def update(self, garden, sound_level):

        self.frame += 1

        self.ax.clear()

        # Draw the original memory.jpg background
        self.ax.imshow(
            self.background_image,
            extent=[
                -1,
                garden.width,
                garden.height,
                -1
            ],
            aspect="auto",
            alpha=1.0,
            zorder=0
        )

        self.ax.set_aspect("equal")
        self.ax.axis("off")

        self.ax.set_xlim(-0.8, garden.width - 0.2)
        self.ax.set_ylim(garden.height - 0.2, -0.8)

        # Draw background particles
        self.draw_background_dust()

        # Collect active memory cells
        active_cells = self.get_active_cells(garden)

        active_lookup = {
            (int(item["x"]), int(item["y"])): item
            for item in active_cells
        }

        # Draw each visual layer from back to front
        self.draw_translucent_surfaces(
            garden, active_lookup
        )

        self.draw_connection_lines(
            garden, active_lookup
        )

        self.draw_particles(active_cells)

        # Project title
        self.ax.text(
            0.0,
            -0.43,
            "EMOTIONAL MEMORY GARDEN",
            color="#F7EAF0",
            fontsize=11,
            fontweight="light",
            alpha=0.78,
            family="sans-serif"
        )

        # Sound intensity display
        self.ax.text(
            0.0,
            garden.height - 0.05,
            "SOUND INTENSITY  "
            + str(round(sound_level, 2)),
            color="#EFA5B9",
            fontsize=8,
            alpha=0.7,
            family="sans-serif"
        )

        plt.pause(0.001)

    def close(self):

        plt.ioff()
        plt.close(self.fig)
        
# ==================================       
# 3. Collecting sound signals
# ==================================

def get_sound_level():

     #recoding setting
     duration = 0.5
     sample_rate = 44100

     #record sound from micophone
     audio = sd.rec(
         int(duration * sample_rate ),
         samplerate = sample_rate,
         channels=1,
         dtype="float32"
     )

     # Wait until recording finishes
     sd.wait()

     # Calculate sound intensity using RMS
     rms = np.sqrt(np.mean(audio ** 2))

     #Convert sound intensity into a 0-1 range
     sound_level = min(rms * 15, 1.0)

     return sound_level

# ==================================
# 4. Start the simulation
# ==================================

garden = MemoryGarden(20, 20)
visualizer= GardenVisualizer()

print("")
print("Emotional Memory Garden")
print("Microphone is ready...")
print("Make some sound to grow the garden!")
print("Starting simulation...")
print("")

step = 0

try:
    while True:

        step += 1
        # Get real sound from microphone

        sound_level = get_sound_level()

        garden.step(sound_level)

        visualizer.update(garden,sound_level)

       

        print("Step:", step)
        print("Sound level:", round(sound_level, 2))


        print("")
        print("----------------------------------------")


except KeyboardInterrupt:

    print("")
    print("Simulation stopped.")

