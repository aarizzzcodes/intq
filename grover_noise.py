import matplotlib.pyplot as plt
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.visualization import plot_histogram

# Import the Sudoku builder you just verified
from grover_sudoku import build_sudoku_grover


def build_noise_model(cx_error_rate: float = 0.02) -> NoiseModel:
    """Models ~2% two-qubit CNOT depolarizing noise from the handbook."""
    noise_model = NoiseModel()
    error_2q = depolarizing_error(cx_error_rate, 2)
    noise_model.add_all_qubit_quantum_error(error_2q, ["cx"])
    return noise_model


if __name__ == "__main__":
    qc = build_sudoku_grover(iterations=2)
    shots = 1024

    # 1. Ideal Simulator
    ideal_sim = AerSimulator()
    qc_ideal = transpile(qc, ideal_sim)
    ideal_counts = ideal_sim.run(qc_ideal, shots=shots).result().get_counts()

    # 2. Noisy Simulator (~2% CX error)
    noisy_sim = AerSimulator(noise_model=build_noise_model(0.02))
    qc_noisy = transpile(qc, noisy_sim)
    noisy_counts = noisy_sim.run(qc_noisy, shots=shots).result().get_counts()

    # Calculate combined probability of the two valid Sudoku answers
    targets = ("0110", "1001")
    ideal_success = sum(ideal_counts.get(t, 0) for t in targets) / shots * 100
    noisy_success = sum(noisy_counts.get(t, 0) for t in targets) / shots * 100

    print(f"Ideal Combined Success ('0110' + '1001'): {ideal_success:.1f}%")
    print(f"Noisy Combined Success (~2% CX error):    {noisy_success:.1f}%")

    # Side-by-side comparison plot
    plot_histogram(
        [ideal_counts, noisy_counts],
        legend=["Ideal Simulator", "Noisy (~2% CX Error)"],
        title="2x2 Sudoku: Ideal vs. Noisy Hardware",
    )
    plt.show()