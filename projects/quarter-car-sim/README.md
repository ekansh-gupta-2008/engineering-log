# Quarter-Car Suspension Bump Simulator

`projects/quarter-car-sim/README.md`

## Overview & Objective

A command-line Python tool that simulates the vertical ride response of a 2-DOF quarter-car model over a single half-sine road bump. It solves the coupled sprung/unsprung equations of motion with an adaptive RK45 integrator and reports natural frequencies, damping ratio and an RMS body-acceleration ride-comfort metric. It also saves a displacement and acceleration plot of the sprung mass.

**Objective:** quickly compare how spring rate, damper rate, tire stiffness and mass split change body motion and ride comfort for a single suspension corner.

## Mathematical Model & Parameters

**State vector:** `x = [z_s, ż_s, z_u, ż_u]` (positive up, measured from static equilibrium, gravity omitted). Initial condition is `x(0) = 0`.

**Equations of motion** (sprung mass `m_s`, unsprung mass `m_u`):

```
m_s · z̈_s = −k_s (z_s − z_u) − c_s (ż_s − ż_u)
m_u · z̈_u =  k_s (z_s − z_u) + c_s (ż_s − ż_u) − k_t (z_u − z_r(t))
```

**Road input** (half-sine bump of height `h`, start `t₀`, duration `T`):

```
z_r(t) = h · sin( π (t − t₀) / T )   for t₀ ≤ t ≤ t₀ + T
z_r(t) = 0                           otherwise
```

**Derived metrics:**

| Metric | Formula | Code |
|---|---|---|
| Sprung natural frequency | `f_s = (1/2π) · √(k_s / m_s)` | `natural_frequency(m_s, k_s)` |
| Unsprung natural frequency | `f_u = (1/2π) · √(k_t / m_u)` | `natural_frequency(m_u, k_t)` |
| Sprung damping ratio | `ζ = c_s / (2 · √(k_s · m_s))` | `damping_ratio(m_s, k_s, c_s)` |
| RMS body acceleration | `√( mean( z̈_s² ) )` | `rms_acceleration(...)` |

Body acceleration is obtained by double numerical differentiation (`np.gradient`) of the solved sprung displacement.

**Default parameters:**

| Symbol | Description | Default | Unit | CLI flag |
|---|---|---|---|---|
| `m_s` | Sprung mass | 250 | kg | `--ms` |
| `m_u` | Unsprung mass | 35 | kg | `--mu` |
| `k_s` | Suspension spring rate | 20000 | N/m | `--ks` |
| `c_s` | Damper coefficient | 1500 | N·s/m | `--cs` |
| `k_t` | Tire vertical stiffness | 180000 | N/m | `--kt` |
| `h` | Bump height | 0.05 | m | `--bump` |
| — | Output PNG path | `bump_response.png` | — | `--out` |

**Fixed simulation settings:**

| Setting | Value |
|---|---|
| Bump start `t₀` / duration `T` | 0.10 s / 0.15 s |
| Time span | 0 – 3.0 s, 1500 evaluation points (~2 ms spacing) |
| Integrator | `scipy.integrate.solve_ivp`, `RK45`, `rtol=1e-7`, `atol=1e-9` |

**Default-case results** (`m_s=250`, `m_u=35`, `k_s=20000`, `c_s=1500`, `k_t=180000`):

| Output | Value |
|---|---|
| Sprung natural frequency | 1.42 Hz |
| Unsprung natural frequency | 11.41 Hz |
| Sprung damping ratio ζ | 0.335 |

The frequencies and ζ are decoupled single-DOF estimates: the sprung value uses `k_s` only and the unsprung value uses `k_t` only. They ignore the series spring combination and the coupling between the two masses.

## Features & Usage

- 2-DOF coupled quarter-car model with a half-sine bump input
- Two input modes: CLI flags or interactive prompts (Enter accepts the default)
- Input validation: masses and stiffnesses must be positive and `c_s ≥ 0` (`ValueError`); a non-numeric interactive entry exits with an error
- Solver failure is raised as a `RuntimeError`
- Two-panel plot saved at 150 dpi (9 × 6 in)
  - Top: sprung body displacement (mm)
  - Bottom: sprung body acceleration (m/s²)

**Install:**

```bash
pip install numpy scipy matplotlib
```

**Run with defaults (CLI mode):**

```bash
python project.py --ms 250 --mu 35 --ks 20000 --cs 1500 --kt 180000 --bump 0.05
```

**Custom run (stiffer damper, 8 cm bump, custom output):**

```bash
python project.py --cs 2500 --bump 0.08 --out stiff_damper.png
```

**Interactive mode** (no arguments; output is always `bump_response.png`):

```bash
python project.py
```

**Console output:**

```
--- Quarter-Car Suspension Analysis ---
Sprung Natural Frequency   : x.xx Hz
Unsprung Natural Frequency : x.xx Hz
Sprung Damping Ratio (ζ)   : x.xxx
RMS Body Acceleration      : x.xxxx m/s²
Bump response plot saved to: bump_response.png
```

## Next Iteration

- **Analytic acceleration:** take `z̈_s` directly from the equations of motion at each solver output instead of `np.gradient(np.gradient(z_s))`, to remove numerical-differentiation noise from the RMS metric.
- **Windowed RMS:** compute RMS over the post-bump response only (e.g. `t > t₀ + T`) so the metric is not diluted by the quiet 3 s window.
- **Speed-dependent bump:** set `T = bump_length / v` with a `--speed` flag, so excitation frequency scales with vehicle speed.
- **Coupled eigen-analysis:** replace the decoupled frequency and ζ estimates with eigenvalues of the 4×4 state matrix `A` (`np.linalg.eig`) to get the true body-hop and wheel-hop modes.
- **Frequency-domain response:** add a transfer-function sweep, `|Z_s/Z_r|` and `|z̈_s/Z_r|`, with a Bode plot.
- **Random road input:** drive the model with an ISO 8608 PSD road profile (class A–D) and report RMS acceleration against the ISO 2631 weighting.
- **Validation:** cross-check the time response against the MATLAB state-space model in `projects/quarter-car-model/`, overlaying both curves and reporting max displacement error.
- **Parameter sweep:** add a `--sweep cs` option that plots RMS acceleration against damping ratio to locate the comfort-optimal damping.
- **Output flag in interactive mode:** expose `--out` there too, instead of the fixed `bump_response.png`.