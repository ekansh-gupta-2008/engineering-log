import argparse
import sys
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt


def main():
    params, bump_height, output_path = parse_inputs()

    fn_sprung = natural_frequency(params["m_s"], params["k_s"])
    fn_unsprung = natural_frequency(params["m_u"], params["k_t"])
    zeta = damping_ratio(params["m_s"], params["k_s"], params["c_s"])

    t, body_disp = simulate_bump(params, bump_height)
    body_vel = np.gradient(body_disp, t)
    body_accel = np.gradient(body_vel, t)
    rms_accel = rms_acceleration(body_accel)

    print("\n--- Quarter-Car Suspension Analysis ---")
    print(f"Sprung Natural Frequency   : {fn_sprung:.2f} Hz")
    print(f"Unsprung Natural Frequency : {fn_unsprung:.2f} Hz")
    print(f"Sprung Damping Ratio (ζ)   : {zeta:.3f}")
    print(f"RMS Body Acceleration      : {rms_accel:.4f} m/s²")

    save_plot(t, body_disp, body_accel, bump_height, output_path)
    print(f"Bump response plot saved to: {output_path}")


def natural_frequency(m: float, k: float) -> float:
    """Return undamped natural frequency in Hz."""
    if m <= 0 or k <= 0:
        raise ValueError("Mass and stiffness must be strictly positive.")
    return float((1.0 / (2.0 * np.pi)) * np.sqrt(k / m))


def damping_ratio(m: float, k: float, c: float) -> float:
    """Return dimensionless damping ratio (zeta)."""
    if m <= 0 or k <= 0:
        raise ValueError("Mass and stiffness must be strictly positive.")
    if c < 0:
        raise ValueError("Damping coefficient cannot be negative.")
    return float(c / (2.0 * np.sqrt(k * m)))


def simulate_bump(params: dict, bump_height: float) -> tuple[np.ndarray, np.ndarray]:
    """
    Simulate 2-DOF quarter-car vertical response over a half-sine road bump.
    Returns (time_array, sprung_body_displacement_array).
    """
    m_s = params["m_s"]
    m_u = params["m_u"]
    k_s = params["k_s"]
    c_s = params["c_s"]
    k_t = params["k_t"]

    if min(m_s, m_u, k_s, k_t) <= 0 or c_s < 0:
        raise ValueError("Invalid physical parameters for quarter-car model.")

    t_start = 0.10
    bump_duration = 0.15

    def road_profile(t: float) -> float:
        if t_start <= t <= t_start + bump_duration:
            return bump_height * np.sin(np.pi * (t - t_start) / bump_duration)
        return 0.0

    def equations_of_motion(t: float, state: list[float]) -> list[float]:
        z_s, dz_s, z_u, dz_u = state
        z_r = road_profile(t)

        ddz_s = (-k_s * (z_s - z_u) - c_s * (dz_s - dz_u)) / m_s
        ddz_u = (
            k_s * (z_s - z_u)
            + c_s * (dz_s - dz_u)
            - k_t * (z_u - z_r)
        ) / m_u
        return [dz_s, ddz_s, dz_u, ddz_u]

    t_eval = np.linspace(0.0, 3.0, 1500)
    sol = solve_ivp(
        equations_of_motion,
        t_span=(0.0, 3.0),
        y0=[0.0, 0.0, 0.0, 0.0],
        t_eval=t_eval,
        method="RK45",
        rtol=1e-7,
        atol=1e-9,
    )

    if not sol.success:
        raise RuntimeError(f"ODE solver failed: {sol.message}")

    return sol.t, sol.y[0]


def rms_acceleration(accel_array: np.ndarray) -> float:
    """Return Root Mean Square (RMS) acceleration as a ride comfort metric."""
    arr = np.asarray(accel_array, dtype=float)
    if arr.size == 0:
        raise ValueError("Acceleration array cannot be empty.")
    return float(np.sqrt(np.mean(np.square(arr))))


def parse_inputs() -> tuple[dict, float, str]:
    """Parse parameters from CLI flags or interactive user prompts."""
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(
            description="2-DOF Quarter-Car Suspension Bump Simulator"
        )
        parser.add_argument("--ms", type=float, default=250.0, help="Sprung mass (kg)")
        parser.add_argument("--mu", type=float, default=35.0, help="Unsprung mass (kg)")
        parser.add_argument("--ks", type=float, default=20000.0, help="Spring rate (N/m)")
        parser.add_argument("--cs", type=float, default=1500.0, help="Damping coeff (N·s/m)")
        parser.add_argument("--kt", type=float, default=180000.0, help="Tire stiffness (N/m)")
        parser.add_argument("--bump", type=float, default=0.05, help="Bump height (m)")
        parser.add_argument("--out", type=str, default="bump_response.png", help="Output PNG")
        args = parser.parse_args()
        params = {
            "m_s": args.ms,
            "m_u": args.mu,
            "k_s": args.ks,
            "c_s": args.cs,
            "k_t": args.kt,
        }
        return params, args.bump, args.out

    print("Enter quarter-car parameters (press Enter for default):")
    params = {
        "m_s": _prompt_float("Sprung mass m_s [kg] (default 250): ", 250.0),
        "m_u": _prompt_float("Unsprung mass m_u [kg] (default 35): ", 35.0),
        "k_s": _prompt_float("Suspension spring rate k_s [N/m] (default 20000): ", 20000.0),
        "c_s": _prompt_float("Damper coefficient c_s [N·s/m] (default 1500): ", 1500.0),
        "k_t": _prompt_float("Tire vertical stiffness k_t [N/m] (default 180000): ", 180000.0),
    }
    bump_height = _prompt_float("Road bump height [m] (default 0.05): ", 0.05)
    return params, bump_height, "bump_response.png"


def _prompt_float(prompt: str, default: float) -> float:
    raw = input(prompt).strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        sys.exit(f"Invalid numeric input: {raw}")


def save_plot(
    t: np.ndarray,
    body_disp: np.ndarray,
    body_accel: np.ndarray,
    bump_height: float,
    output_path: str,
) -> None:
    """Generate and save a two-panel plot of sprung displacement and acceleration."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)

    ax1.plot(t, body_disp * 1000.0, color="#1f77b4", linewidth=1.8)
    ax1.axhline(0, color="gray", linestyle="--", linewidth=0.8)
    ax1.set_ylabel("Body Displacement (mm)")
    ax1.set_title(f"Quarter-Car Vertical Response ({bump_height * 100:.1f} cm Bump)")
    ax1.grid(True, alpha=0.3)

    ax2.plot(t, body_accel, color="#d62728", linewidth=1.5)
    ax2.axhline(0, color="gray", linestyle="--", linewidth=0.8)
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Body Acceleration (m/s²)")
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
