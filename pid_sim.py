"""
Inverted Pendulum — PID Controller from scratch
Maria Showalter · Columbia CS

Physics simulation + PID implemented manually (no scipy.signal, no control library).
Run this headless to generate training data / logs, or import into the dashboard.
"""

import numpy as np
import json
import time


# ─── Physics ──────────────────────────────────────────────────────────────────

class InvertedPendulum:
    """
    Single-pole cart-pole system.
    State: [cart_pos, cart_vel, pole_angle, pole_angular_vel]
    Control input: horizontal force on cart
    """

    def __init__(self):
        self.g = 9.81       # gravity (m/s²)
        self.m_cart = 1.0   # cart mass (kg)
        self.m_pole = 0.1   # pole mass (kg)
        self.l = 0.5        # half-pole length (m)
        self.dt = 0.02      # timestep (s)
        self.reset()

    def reset(self, noise=0.05):
        """Start near upright with small random perturbation."""
        self.x     = np.random.uniform(-noise, noise)   # cart position
        self.x_dot = 0.0
        self.theta     = np.random.uniform(-noise, noise)  # pole angle (rad, 0 = upright)
        self.theta_dot = 0.0
        return self.state

    @property
    def state(self):
        return np.array([self.x, self.x_dot, self.theta, self.theta_dot])

    def step(self, force):
        """Euler integration of cart-pole equations of motion."""
        g, mc, mp, l = self.g, self.m_cart, self.m_pole, self.l
        x, x_dot, th, th_dot = self.x, self.x_dot, self.theta, self.theta_dot

        cos_th = np.cos(th)
        sin_th = np.sin(th)
        total_mass = mc + mp

        # Equations of motion (standard cart-pole derivation)
        temp = (force + mp * l * th_dot**2 * sin_th) / total_mass
        th_acc = (g * sin_th - cos_th * temp) / (
            l * (4/3 - mp * cos_th**2 / total_mass)
        )
        x_acc = temp - mp * l * th_acc * cos_th / total_mass

        # Euler update
        self.x_dot     += self.dt * x_acc
        self.x         += self.dt * self.x_dot
        self.theta_dot += self.dt * th_acc
        self.theta     += self.dt * self.theta_dot

        return self.state

    def is_failed(self):
        return abs(self.theta) > 0.4 or abs(self.x) > 2.4


# ─── PID Controller ───────────────────────────────────────────────────────────

class PIDController:
    """
    Vanilla PID — written from scratch, no imports.

    u(t) = Kp * e(t) + Ki * ∫e dt + Kd * de/dt

    Anti-windup: integral clamped to [-windup_limit, windup_limit]
    """

    def __init__(self, Kp=10.0, Ki=0.5, Kd=2.0, setpoint=0.0, windup_limit=10.0):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint
        self.windup_limit = windup_limit

        self._integral = 0.0
        self._prev_error = None

    def reset(self):
        self._integral = 0.0
        self._prev_error = None

    def update(self, measurement, dt):
        error = self.setpoint - measurement

        # Proportional
        P = self.Kp * error

        # Integral with anti-windup clamp
        self._integral += error * dt
        self._integral = np.clip(self._integral, -self.windup_limit, self.windup_limit)
        I = self.Ki * self._integral

        # Derivative (first step: no previous error yet)
        if self._prev_error is None:
            D = 0.0
        else:
            D = self.Kd * (error - self._prev_error) / dt

        self._prev_error = error

        return P + I + D


# ─── Simulation Runner ────────────────────────────────────────────────────────

def run_episode(Kp, Ki, Kd, max_steps=500, seed=None):
    """
    Run one episode. Returns dict with full trajectory for visualization.
    """
    if seed is not None:
        np.random.seed(seed)

    env = InvertedPendulum()
    pid = PIDController(Kp=Kp, Ki=Ki, Kd=Kd, setpoint=0.0)

    env.reset()
    pid.reset()

    history = {
        "t": [], "x": [], "theta": [], "force": [],
        "error": [], "Kp": Kp, "Ki": Ki, "Kd": Kd,
        "survived_steps": 0, "failed": False,
    }

    for step in range(max_steps):
        state = env.state
        theta = state[2]

        force = pid.update(theta, env.dt)
        force = np.clip(force, -15.0, 15.0)  # actuator limit

        env.step(force)

        history["t"].append(round(step * env.dt, 4))
        history["x"].append(round(float(env.x), 4))
        history["theta"].append(round(float(np.degrees(env.theta)), 4))
        history["force"].append(round(float(force), 4))
        history["error"].append(round(float(np.degrees(theta)), 4))

        if env.is_failed():
            history["failed"] = True
            history["survived_steps"] = step
            break
    else:
        history["survived_steps"] = max_steps

    return history


if __name__ == "__main__":
    # Quick CLI test
    result = run_episode(Kp=15.0, Ki=0.1, Kd=3.0, max_steps=500, seed=42)
    print(f"Survived: {result['survived_steps']} steps | Failed: {result['failed']}")
    print(f"Final angle: {result['theta'][-1]:.2f}°")
