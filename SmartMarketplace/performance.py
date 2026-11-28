"""Run a compact Session 1–6 benchmark summary from the terminal."""
import statistics
import time

from data.products import generate_catalogue
from src.linear_search import linear_search
from src.session2_hardware import memory_layout_experiment, filtering_experiment
from src.session3_amortized import run_growth_experiment
from src.session5_profiling import compare_search_strategies


def main():
    print("CO1 PERFORMANCE EXPERIMENTS")
    print("=" * 72)
    for size in [100, 1000, 10000, 100000]:
        dataset = generate_catalogue(size)
        times = []
        for _ in range(5):
            start = time.perf_counter()
            result, comparisons = linear_search(dataset, "Laptop", 60000)
            times.append((time.perf_counter() - start) * 1000)
        print(f"Linear scan | n={size:>6} | comparisons={comparisons:>6} | median={statistics.median(times):.4f} ms | matches={len(result)}")
    data = generate_catalogue(10000)
    print("\nMemory layout:", memory_layout_experiment(data))
    print("Filtering:", [{k: v for k, v in row.items() if k != "Correct IDs"}
                         for row in filtering_experiment(data)])
    print("Dynamic array:", run_growth_experiment(64)[1])
    print("Profile:", compare_search_strategies(data))


if __name__ == "__main__":
    main()
