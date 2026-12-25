import numpy as np
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from qiskit import transpile
from qiskit_aer import AerSimulator

# Import directly from your existing Project 17 files
from grover_basic import create_target_oracle, create_diffuser, run_grover
from grover_sudoku import build_sudoku_grover
from grover_noise import build_noise_model

app = FastAPI(title="Project 17: Grover's Search Live Demo")


class BasicRequest(BaseModel):
    target: str = "1011"
    iterations: int = 1
    shots: int = 1024


class SudokuRequest(BaseModel):
    iterations: int = 2
    noisy: bool = False
    cx_error: float = 0.02
    shots: int = 1024


def compute_exact_steps(n: int = 4, max_k: int = 4):
    """Exact amplitude/mean arithmetic for loops 0..max_k (1 target, N=16)."""
    N = 2 ** n
    target_amp = 1.0 / np.sqrt(N)
    wrong_amp = 1.0 / np.sqrt(N)
    steps = [{
        "k": 0,
        "target_before": round(target_amp, 4),
        "wrong_before": round(wrong_amp, 4),
        "mean": round(1.0 / np.sqrt(N), 4),
        "two_mean": round(2.0 / np.sqrt(N), 4),
        "target_after": round(target_amp, 4),
        "wrong_after": round(wrong_amp, 4),
        "target_prob": round((target_amp ** 2) * 100, 1),
        "wrong_prob": round((wrong_amp ** 2) * 100, 1),
    }]

    for k in range(1, max_k + 1):
        # 1. Oracle flips target sign
        t_flip = -target_amp
        w_stay = wrong_amp
        # 2. Mean after oracle
        mean = ((N - 1) * w_stay + t_flip) / N
        two_mean = 2 * mean
        # 3. Diffuser: 2*mean - a
        target_amp = two_mean - t_flip
        wrong_amp = two_mean - w_stay
        steps.append({
            "k": k,
            "target_before": round(t_flip, 4),
            "wrong_before": round(w_stay, 4),
            "mean": round(mean, 4),
            "two_mean": round(two_mean, 4),
            "target_after": round(target_amp, 4),
            "wrong_after": round(wrong_amp, 4),
            "target_prob": round((target_amp ** 2) * 100, 1),
            "wrong_prob": round((wrong_amp ** 2) * 100, 1),
        })
    return steps


@app.get("/")
def serve_home():
    return FileResponse("index.html")


@app.post("/api/basic")
def api_basic(req: BasicRequest):
    k = max(0, min(4, req.iterations))
    target = req.target if len(req.target) == 4 and set(req.target) <= {"0", "1"} else "1011"
    steps = compute_exact_steps(4, 4)

    oracle = create_target_oracle(target)
    diffuser = create_diffuser(4)
    counts = run_grover(oracle, diffuser, 4, iterations=k, shots=req.shots)

    probs = {
        format(i, "04b"): round(counts.get(format(i, "04b"), 0) / req.shots * 100, 1)
        for i in range(16)
    }
    return {
        "target": target,
        "k": k,
        "shots": req.shots,
        "probs": probs,
        "target_measured_prob": probs.get(target, 0.0),
        "step_math": steps[k],
        "curve": [{"k": s["k"], "prob": s["target_prob"]} for s in steps],
    }


@app.post("/api/sudoku")
def api_sudoku(req: SudokuRequest):
    k = max(0, min(3, req.iterations))
    qc = build_sudoku_grover(iterations=k)
    if req.noisy:
        sim = AerSimulator(noise_model=build_noise_model(req.cx_error))
    else:
        sim = AerSimulator()
    qc_t = transpile(qc, sim)
    counts = sim.run(qc_t, shots=req.shots).result().get_counts()

    probs = {
        format(i, "04b"): round(counts.get(format(i, "04b"), 0) / req.shots * 100, 1)
        for i in range(16)
    }
    combined = round(probs.get("0110", 0) + probs.get("1001", 0), 1)
    return {
        "k": k,
        "noisy": req.noisy,
        "shots": req.shots,
        "probs": probs,
        "combined_success": combined,
    }