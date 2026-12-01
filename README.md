# ZiqiZhang-26003982-EmotionalMemoryGarden
A sound-interactive Cellular Automata System exploring how memories form and fade.

# Emotional Memory Garden

## 1. Introduction 

Emotional Memory Garden is an interactive generative system that explores the relationship between sound, emotion and memory. The project revolves around the following key questions:
- Can memories grow, change and fade like living things?

The system uses environmental sound as its input. A microphone captures sound, and Python measures its intensity. This value then influences a cellular automata system, where small cells appear, grow, remain and gradually disappear.

I wanted to turn the abstract process of memory into a visual experience. By making sounds around the installation, audiences can influence the development of the garden. The changing cells represent how memories may form, stay with us and slowly fade over time.

## 2. Background

Cellular Automata is the main computational idea behind this project. It is a system made up of many small cells. Each cell changes according to a set of rules and the states of its neighbouring cells. Although the rules are simple, interactions between cells can create complex patterns.

While exploring the relationship between sound, emotion and memory, I was inspired by The Memory Machine (2002–2003), an interactive sound installation created by artists Cathy Lane and Nye Parry (Lane and Parry, 2002–2003).

I was particularly interested in how voices and recordings can be repeated, cut and rearranged into fragmented sounds. This made me think about memory as something unstable that can change over time.

Research by Belfi, Karlan and Tranel (2016) suggests that music can evoke vivid autobiographical memories. This further encouraged me to explore how sound can act as a trigger for personal memories and emotions.

This inspired me to use sound intensity as the main input for my project.

## 3. Implementation

### 3.1 System Architecture

 This project was developed using Python and consists of four main components:

1. Audio Input: Uses a microphone to capture sounds from the surrounding environment.
2. Signal Processing: Uses NumPy to calculate sound intensity and convert it into a value between 0 and 1.
3. Cellular Automata: Uses `MemoryCell` and `MemoryGarden` to manage cell states, neighbour relationships and update rules.
4. Visualisation: Uses Matplotlib to create dynamic visual effects, including floating particles, translucent surfaces, connecting lines and layered glowing effects.

The system is controlled by a continuously running main loop. In each cycle, it first captures sound from the microphone, then calculates the sound intensity, updates the states of the cells in the garden, and finally refreshes the visualisation window.

With this structure, sound can continuously influence the changes in the garden, creating a real-time interactive generative system.

### 3.2 Signal Processing

The project uses the SoundDevice library to capture real microphone input. Each recording lasts 0.5 seconds. 

The system uses NumPy to calculate the Root Mean Square (RMS) value to measure sound intensity, and then converts it into a value between 0 and 1:

```python
# Calculate sound intensity using RMS
rms = np.sqrt(np.mean(audio ** 2))
# Convert sound intensity into a 0-1 range
sound_level = min(rms * 15, 1.0)
```
The system then uses the sound intensity to influence cell generation and state changes:

1. Higher sound intensity may activate more cells.
2. Lower sound intensity affects the fading process of existing cells.
3. When the environment remains quiet, cells in the Existing state gradually move into the Fading state.

### 3.3 Cellular Automata

The garden consists of a 20 × 20 grid, containing a total of 400 cells. Each cell changes according to local rules and the states of its neighbouring cells. This reflects a key principle of cellular automata, where simple local interactions can produce complex overall patterns (Berto and Tagliabue, 2024).

Each cell has two main attributes:
1. state: Represents the current state of the cell.
2. age: Records the number of update cycles the cell has spent in its current state.

I designed four states for the cells:
- 0 – Empty: An empty space waiting for a new memory to form.
- 1 – Growing: A new memory is forming.
- 2 – Existing: A memory continues to exist.
- 3 – Fading: A memory is gradually fading away.

Each cell updates according to its current state, the number of neighbouring active cells and the current sound intensity.

#### State transition rules:
#### Empty → Growing

When an empty cell has at least two active neighbours and the sound intensity is greater than 0.5, it enters the Growing state.

In addition, the system has a separate random activation mechanism. The number of random activation attempts in each cycle is determined by `int(sound_level * 5)`. The system randomly selects cell positions. If a selected cell is in the Empty state, it changes to Growing. However, not every attempt creates a new cell, because the selected cell may already be in another state or may have been selected before.

#### Growing → Existing

After a cell enters the Growing state, it moves into the Existing state after two update cycles.

#### Existing → Fading

When the sound intensity falls below 0.2, cells in the Existing state begin to accumulate their age.If the low sound intensity continues for six update cycles, the cell moves into the Fading state.If the sound intensity returns to 0.2 or above, the fading counter is reset.

```python
 # Existing: a memory is being kept
        elif self.state == 2:

            if sound_level < 0.2:
                self.age += 1
            else:
                self.age = 0

            if self.age >= 6:
                self.state = 3
                self.age = 0
```
#### Fading → Empty

After entering the Fading state, a cell returns to the Empty state after another two update cycles, waiting for possible activation again.

The system checks the eight neighbours surrounding each cell. Only cells in the Growing and Existing states are counted as active neighbours.

I use synchronous updating. This means that the new states of all cells are calculated based on the previous grid before the entire grid is updated together. This prevents the update order from affecting the results.

Through these rules, I hope to simulate an artificial memory system with a life cycle, allowing cells to change continuously through sound and local interactions.

### 3.4 Interface Design

I used Matplotlib to create a separate visualisation window, with `memory.jpg` as the background.

I designed a warmer color scheme with a cozier vibe for three non-empty states:
- Growing: Light pink `#F5B6C8`
- Existing: Coral red `#F05A70`
- Fading: Purple `#B77AAB`

To make the visualisation more organic, I developed several layers of visual effects. I used small background particles to create depth, and `PolyCollection` to draw translucent surfaces between active cells. I also used `LineCollection` to create fine connecting lines between neighbouring cells.

In addition, each active memory cell generates four small floating particles. Sine and cosine functions control their movement, creating a gentle drifting effect. I also used multiple layers of scatter plots to create outer and inner glows around the particles. Their transparency changes over time, making the visualisation appear softer and more dynamic.

```python
# Smooth drifting movement
drift_x = (
    0.16 * np.sin(phase)
    + 0.055 * np.cos(phase * 1.7)
)

drift_y = (
    0.16 * np.cos(phase * 0.83)
    + 0.05 * np.sin(phase * 1.4)
)
```
Finally, the interface displays the project title "Emotional Memory Garden", and the current sound intensity. This allows the audience to observe the relationship between sound input and changes in the garden.

## 4. Results


Video demonstration:
[![Emotional Memory Garden Demo](https://img.youtube.com/vi/-Sm95c32GDE/hqdefault.jpg)](https://youtube.com/shorts/-Sm95c32GDE?is=XMieM8wExZifgL-r)


## 5. Reflection

Through this project, I gradually learned how to turn an abstract artistic idea into a working interactive system. During programming, I often made small mistakes, such as incorrect indentation, missing punctuation or accidentally typing extra letters. When facing bigger problems, I searched for YouTube tutorials, read online documentation, explored examples created by others and discussed solutions with my classmates. These experiences taught me to solve problems step by step.

### Visual Development and AI Assistance

The visual design went through four main stages. The first version displayed the system in the Terminal. The second used a black background with glowing dots. The third introduced a background image, different particle colours and glow effects. Finally, I added floating particles, translucent surfaces and connecting lines to create the current organic visual style.

As iterations go on, the code structure is getting messier and messier. So I used AI to help me organise the code structure, making it clearer and easier to read. I still made the final adjustments myself.

#### Here are four iterations of the visual effects:

| <img src="media/Iteration%20effect1.png" width="400"> | <img src="media/Iteration%20effect2.png" width="400"> |
|---|---|
| <img src="media/Iteration%20effect3.png" width="400"> | <img src="media/Iteration%20effect4.png" width="400"> |

### Technical Progress

One of my biggest improvements was changing the system from simulated sound values to real microphone input. I learned how to capture surrounding sounds and process them in real time, making the installation more interactive. I also developed the visualisation from a simple Terminal display into a separate window with more complex visual effects.

### Limitations and Future Development

The current system still relies on simple sound thresholds and age counters. It cannot store complete memories or truly simulate human memory.

In the future, I would like to explore more ways for audiences to interact with the installation, such as using cameras, facial recognition or motion tracking. These interactions could allow the garden to respond to people's facial expressions and body movements, making the experience more personal and engaging.

I would also like to improve the sound analysis. Instead of focusing only on sound intensity, the system could explore sound duration, tone, rhythm and emotional changes. This could create a richer connection between the audience's input and the growth of the memory garden.

## 6. References

Belfi, A.M., Karlan, B. and Tranel, D. (2016) “Music evokes vivid autobiographical memories”, *Memory*, 24(7), pp. 979–989. Available at: https://www.tandfonline.com/doi/full/10.1080/09658211.2015.1061012

Berto, F. and Tagliabue, J. (2023) “Cellular Automata”, *The Stanford Encyclopedia of Philosophy*. Available at: https://plato.stanford.edu/archives/sum2025/entries/cellular-automata/ (Accessed: 1 December 2026).

Lane, C. and Parry, N. (2002–2003) *The Memory Machine* [Interactive sound installation]. Available at: https://cathylane.co.uk/works/the-memory-machine-2/ (Accessed: 29 November 2026).
