import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.primitives import StatevectorSampler
from qiskit.visualization import plot_histogram


def create_diffuser(n: int) -> QuantumCircuit:
    """Universal n-qubit Inversion About the Mean (Us)."""
    qc = QuantumCircuit(n, name="Diffuser")
    qc.h(range(n))
    qc.x(range(n))
    qc.mcp(np.pi, list(range(n - 1)), n - 1)
    qc.x(range(n))
    qc.h(range(n))
    return qc


def add_xor(qc: QuantumCircuit, a, b, output):
    """Computes a XOR b into output qubit using 2 CNOTs."""
    qc.cx(a, output)
    qc.cx(b, output)


def create_sudoku_oracle() -> QuantumCircuit:
    """
    2x2 Binary Sudoku SAT Oracle:
      [ v0 | v1 ]
      [ v2 | v3 ]
    Rules (adjacent cells cannot match):
      v0 != v1, v0 != v2, v1 != v3, v2 != v3
    """
    var_qubits = QuantumRegister(4, name="v")      # 4 Sudoku cells
    clause_qubits = QuantumRegister(4, name="c")   # 4 scratchpad XOR checks
    output_qubit = QuantumRegister(1, name="out")  # Phase kickback target
    qc = QuantumCircuit(var_qubits, clause_qubits, output_qubit, name="Sudoku_Oracle")

    clause_list = [(0, 1), (0, 2), (1, 3), (2, 3)]

    # 1. Check all 4 adjacency rules via XOR (CNOTs)
    for i, (a, b) in enumerate(clause_list):
        add_xor(qc, var_qubits[a], var_qubits[b], clause_qubits[i])

    # 2. Flip output qubit (which is in |->) ONLY if all 4 clauses are 1
    qc.mcx(clause_qubits, output_qubit[0])

    # 3. Uncompute the clause qubits so they return to |0> and stay unentangled
    for i, (a, b) in enumerate(clause_list):
        add_xor(qc, var_qubits[a], var_qubits[b], clause_qubits[i])

    return qc


def build_sudoku_grover(iterations: int = 2) -> QuantumCircuit:
    var_qubits = QuantumRegister(4, name="v")
    clause_qubits = QuantumRegister(4, name="c")
    output_qubit = QuantumRegister(1, name="out")
    cbits = ClassicalRegister(4, name="cbits")

    qc = QuantumCircuit(var_qubits, clause_qubits, output_qubit, cbits)

    # Put output qubit in |-> state for phase kickback
    qc.initialize([1, -1] / np.sqrt(2), output_qubit)

    # Put the 4 Sudoku cell qubits in uniform superposition
    qc.h(var_qubits)

    oracle = create_sudoku_oracle()
    diffuser = create_diffuser(4)

    # Run Grover iterations (optimal k ≈ (pi/4) * sqrt(16/2) ≈ 2)
    for _ in range(iterations):
        qc.append(oracle, list(range(9)))
        qc.append(diffuser, var_qubits)

    # Measure ONLY the 4 Sudoku cell qubits
    qc.measure(var_qubits, cbits)
    return qc


if __name__ == "__main__":
    qc = build_sudoku_grover(iterations=2)

    sampler = StatevectorSampler()
    result = sampler.run([qc], shots=1024).result()
    counts = result[0].data.cbits.get_counts()

    print("Top Sudoku solutions:", dict(sorted(counts.items(), key=lambda x: -x[1])[:4]))

    plot_histogram(counts)
    plt.title("2x2 Binary Sudoku Solutions (2 Grover Iterations)")
    plt.show()