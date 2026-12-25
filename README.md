# Project 17: Grover's Search Algorithm & 2x2 Mini-Sudoku Solver

An implementation of **Lov Grover's Search Algorithm** using **Qiskit SDK v2.x**, **Qiskit Aer**, and a live interactive **FastAPI + HTML/JS** local web demo. It demonstrates quadratic search speedup ($O(\sqrt{N})$ vs. $O(N)$), amplitude overshooting, Boolean Satisfiability (SAT) oracle design with ancilla uncomputation, and noisy hardware simulation.

---

## Project Structure

| File / Folder | Description |
| :--- | :--- |
| `app.py` | FastAPI backend that imports and runs `grover_basic.py`, `grover_sudoku.py`, and `grover_noise.py` live on `localhost:8000`. |
| `index.html` | Interactive frontend featuring the 16 Treasure Chests search visualizer, live amplitude/mean math breakdown, and 2×2 Mini-Sudoku XOR gate tester. |
| `run_demo.bat` | One-click Windows launcher that sets up `.venv`, installs dependencies, starts the FastAPI server, and opens the browser. |
| `grover_basic.py` | Searches an unstructured 4-qubit database ($N = 16$) for a target state (e.g., `"1011"`) across iterations $k = 0 \dots 4$ to demonstrate amplitude amplification and overshooting. |
| `grover_sudoku.py` | Encodes a **2×2 binary Sudoku** puzzle as a quantum SAT oracle using XOR (CNOT) clause checks, phase kickback, and ancilla uncomputation to find `"0110"` and `"1001"`. |
| `grover_noise.py` | Benchmarks the 2×2 Sudoku solver on an ideal simulator vs. a noisy `AerSimulator` (~2% two-qubit `cx` depolarizing error). |
| `assets/` | Screenshots of the interactive web demo used in this README. |
| `requirements.txt` | Clean Python dependencies (`qiskit`, `qiskit-aer`, `numpy`, `matplotlib`, `fastapi`, `uvicorn`, `pydantic`). |

---

## Screenshots

### 1. Basic Grover's Search (`grover_basic.py`)
**Peak Amplification at $k = 3$ (95.6% measured / 96.1% theoretical)**
![Grover Basic Peak at k=3](assets/grover_basic_peak_k3.png)

**Amplitude Overshoot at $k = 4$ (Mean $\mu$ turns negative → drops to 58.2%)**
![Grover Basic Overshoot at k=4](assets/grover_basic_overshoot_k4.png)

---

### 2. 2×2 Binary Mini-Sudoku & Noise (`grover_sudoku.py`, `grover_noise.py`)
**Valid Board (`0110`) — All 4 XOR Checks Pass + Ideal Simulator (94.3%)**
![Sudoku Valid Ideal](assets/sudoku_valid_ideal.png)

**Invalid Board (`0010`) — XOR Checks Fail, No Phase Kickback**
![Sudoku Invalid Board](assets/sudoku_invalid_board.png)

**Hardware Noise Impact — 2% `CX` Depolarizing Error (drops to 27.4%)**
![Sudoku Noisy 2% Error](assets/sudoku_noisy_2pct.png)

---

## Core Concepts

- **Uniform Superposition ($|s\rangle$):** Applying Hadamard gates ($H^{\otimes n}$) across all $n$ qubits puts all $N = 2^n$ states into equal probability amplitude ($1/\sqrt{N}$).
- **Phase Oracle ($U_\omega$):** Flips the sign (phase) of valid solution state(s) from $+1$ to $-1$ without revealing the answer directly.
- **Diffuser ($U_s$):** Performs *inversion about the mean* ($2\mu - a$), amplifying the negative-phase target state while shrinking all incorrect states.
- **Optimal Iterations:**
  $$k \approx \frac{\pi}{4}\sqrt{\frac{N}{M}}$$
  where $N$ is the total search space and $M$ is the number of valid solutions.
  - Simple search ($N=16, M=1$): optimal $k \approx 3$
  - 2×2 Mini-Sudoku ($N=16, M=2$): optimal $k \approx 2$
- **Uncomputation:** Reversing the CNOT XOR checks on the 4 scratchpad clause qubits returns them to $|0\rangle$ so they do not remain entangled with the Sudoku cell qubits and break interference.

---

## How to Run the Interactive Web Demo

### Option 1: One-Click Launcher (Windows Recommended)
Double-click **`run_demo.bat`** inside the project folder. It automatically creates `.venv` if missing, installs `requirements.txt`, starts the server on **`http://127.0.0.1:8000`**, and opens your browser.

### Option 2: Manual Setup (Windows / macOS / Linux)
```bash
# 1. Create and activate a virtual environment (Python 3.12 recommended)
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Start the interactive web app
uvicorn app:app --reload --port 8000