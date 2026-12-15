# Quarter-Car Suspension Simulator
#### Video Demo: (https://youtu.be/AIX2SJd0PiQ)
#### Description:

The **Quarter-Car Suspension Simulator** is a command-line vehicle dynamics tool written in Python that models the vertical ride behavior of a two-degree-of-freedom (2-DOF) suspension corner traversing a road bump. It computes fundamental suspension characteristics—sprung and unsprung natural frequencies and the sprung damping ratio—numerically integrates the coupled equations of motion over a half-sine speed bump, evaluates ride comfort via Root Mean Square (RMS) vertical body acceleration, and generates a two-panel response plot.

### Background & Physics Model
In automotive suspension engineering, a quarter-car model isolates one corner of a vehicle into two coupled masses:
- **Sprung mass ($m_s$)**: the portion of the chassis and body supported by the suspension spring ($k_s$) and viscous damper ($c_s$).
- **Unsprung mass ($m_u$)**: the wheel, tire, brake, and upright assembly supported against the road surface by the tire's vertical spring stiffness ($k_t$).

When the tire encounters a road profile $z_r(t)$, the vertical displacements of the sprung mass ($z_s$) and unsprung mass ($z_u$) are governed by two coupled second-order linear ordinary differential equations:

$$m_s \ddot{z}_s = -k_s(z_s - z_u) - c_s(\dot{z}_s - \dot{z}_u)$$

$$m_u \ddot{z}_u = k_s(z_s - z_u) + c_s(\dot{z}_s - \dot{z}_u) - k_t(z_u - z_r(t))$$

By rewriting this system into four first-order state-space equations, the simulator integrates the transient response over a 3.0-second window using `scipy.integrate.solve_ivp` (Runge-Kutta 4(5)). Ride comfort is quantified by taking the RMS value of the vertical sprung body acceleration ($\ddot{z}_s$), which is standard practice in automotive ride evaluation (such as ISO 2631).

### Project Files
- **`project.py`**: The main application module. It provides `parse_inputs()` to accept parameters either via CLI flags (`--ms`, `--mu`, `--ks`, `--cs`, `--kt`, `--bump`, `--out`) or interactive prompts, alongside four pure engineering functions:
  - `natural_frequency(m, k)`: Calculates undamped natural frequency in Hz.
  - `damping_ratio(m, k, c)`: Calculates the dimensionless damping ratio $\zeta$.
  - `simulate_bump(params, bump_height)`: Integrates the 2-DOF system over a half-sine road bump and returns time and body displacement arrays.
  - `rms_acceleration(accel_array)`: Computes the RMS acceleration comfort metric in $\text{m/s}^2$.
  - `save_plot(...)`: Exports a high-resolution PNG showing sprung displacement (mm) and body acceleration ($\text{m/s}^2$) versus time.
- **`test_project.py`**: Unit test suite using `pytest` that validates analytical edge cases, zero-input stability, sine-wave RMS identities, and invalid-parameter error handling across all core functions.
- **`requirements.txt`**: Lists the third-party dependencies (`numpy`, `scipy`, `matplotlib`).

### Design Decisions
A key design priority was separating numerical computation from I/O. Keeping `natural_frequency`, `damping_ratio`, `simulate_bump`, and `rms_acceleration` free of `print()` and `input()` calls ensures deterministic unit testing and allows the physics core to be reused in future suspension sweeps. Supporting both `argparse` flags and interactive defaults makes batch testing fast while remaining accessible to first-time users.
