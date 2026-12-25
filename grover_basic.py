import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def create_diffuser(n: int) -> QuantumCircuit:
    """Inversion about the mean (Us) for n qubits."""
    qc = QuantumCircuit(n, name="Diffuser")
    qc.h(range(n))
    qc.x(range(n))
    # Multi-Controlled Z via mcp(pi) on the last qubit
    qc.mcp(np.pi, list(range(n - 1)), n - 1)
    qc.x(range(n))
    qc.h(range(n))
    return qc


def create_target_oracle(target: str) -> QuantumCircuit:
    """Phase oracle that flips the sign of `target` (little-endian handled)."""
    n = len(target)
    qc = QuantumCircuit(n, name=f"Oracle({target})")
    # Reverse string so index 0 maps to Qiskit's rightmost bit (qubit 0)
    rev = target[::-1]

    # Flip qubits that should be '0' so the target becomes |11...1>
    for i, bit in enumerate(rev):
        if bit == "0":
            qc.x(i)

    # Multi-Controlled Z marks |11...1> with a -1 phase
    qc.mcp(np.pi, list(range(n - 1)), n - 1)

    # Uncompute the X gates
    for i, bit in enumerate(rev):
        if bit == "0":
            qc.x(i)

    return qc


def run_grover(oracle: QuantumCircuit, diffuser: QuantumCircuit, n: int, iterations: int, shots: int = 1024):
    """Builds and runs Grover's loop using Qiskit v2 StatevectorSampler."""
    qc = QuantumCircuit(n)
    qc.h(range(n))  # Uniform superposition |s>

    for _ in range(iterations):
        qc.append(oracle, range(n))
        qc.append(diffuser, range(n))

    qc.measure_all()

    sampler = StatevectorSampler()
    result = sampler.run([qc], shots=shots).result()
    counts = result[0].data.meas.get_counts()
    return counts


if __name__ == "__main__":
    n = 4
    target = "1011"
    oracle = create_target_oracle(target)
    diffuser = create_diffuser(n)

    # Optimal k ≈ (pi/4) * sqrt(16) ≈ 3
    iterations_list = [1, 2, 3, 4, 5]
    probs = []

    for k in iterations_list:
        counts = run_grover(oracle, diffuser, n, iterations=k, shots=1024)
        prob = counts.get(target, 0) / 1024
        probs.append(prob)
        print(f"Iterations = {k} | P('{target}') = {prob:.3f} ({prob*100:.1f}%)")

    # Plot amplitude amplification & overshooting
    plt.plot(iterations_list, probs, marker="o", linewidth=2)
    plt.title(f"Grover's Search: Target '{target}' (n={n}, N=16)")
    plt.xlabel("Iterations (k)")
    plt.ylabel("Measurement Probability")
    plt.xticks(iterations_list)
    plt.ylim(0, 1.05)
    plt.grid(True)
    plt.show()