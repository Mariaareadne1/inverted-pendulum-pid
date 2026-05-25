# inverted-pendulum-pid

A PID controller written from scratch in Python, applied to a cart-pole system — with an interactive web dashboard for live gain tuning.

Built as part of preparing for robotics engineering roles. PID is in literally every robot ever made.

---

## What it does

Simulates a cart with a pole balanced upright on it. A PID controller applies horizontal forces to the cart to keep the pole from falling.

The physics (equations of motion for the cart-pole system) and the PID loop are both implemented by hand — no `control`, no `scipy.signal`, no `stable-baselines`.

```
u(t) = Kp · e(t)  +  Ki · ∫e dt  +  Kd · de/dt
```

Where `e(t)` is the pole's angle from vertical.

---

## Interactive dashboard

Open `dashboard.html` in a browser. No server needed.

- **Live-tune Kp, Ki, Kd** with sliders while the simulation runs
- **Presets** that demonstrate different failure modes (oscillation, integral windup, underpowered)
- **Real-time angle chart** — watch the controller fight to hold zero
- **Force arrow** visualized on the cart

Try these to see what each gain actually does:

| Experiment | What to do | What you'll see |
|---|---|---|
| Oscillation | Kp = 30, Ki = 0, Kd = 0 | Pole bounces endlessly |
| Integral windup | Ki = 3.0 | Controller overcorrects, slow recovery |
| Derivative dampening | Kd = 0 | Oscillates even with good Kp |
| Tuned | Kp = 15, Ki = 0.1, Kd = 3 | Holds stably |

---

## Python simulation

```bash
pip install numpy
python pid_sim.py
```

Returns trajectory data (angle, force, cart position over time) as a dict — can be logged, exported, or visualized separately.

```python
from pid_sim import run_episode

result = run_episode(Kp=15.0, Ki=0.1, Kd=3.0, max_steps=500)
print(result['survived_steps'])  # steps before failure (500 = never failed)
```

---

## Implementation notes

**Anti-windup:** The integral term is clamped to `[-10, 10]` to prevent runaway accumulation when the pole is far from vertical for too long.

**Actuator limit:** Force is clipped to `±15 N` — a nod toward realistic hardware constraints.

**Why cart-pole:** It's an unstable system (open-loop, it falls). That makes it a clean test for any feedback controller — if your gains are wrong, you know immediately.

---

## Why I built this

My background is in building generative systems — cellular automata, audio synthesis, live coding. I noticed that the underlying concept is always the same: a system that produces behavior from rules, and a feedback loop that steers it.

PID is the simplest version of that idea applied to physical control. I wanted to understand it concretely, not just know the formula.

---

## Files

```
pid_sim.py        — physics + PID in Python (no control libraries)
dashboard.html    — interactive browser visualization
```

---

*Maria Showalter · Columbia CS · [mariashowalter.com](https://mariashowalter.com)*
