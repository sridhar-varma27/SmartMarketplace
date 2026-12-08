"""Command-line correctness check for the Smart Marketplace CO1 baseline."""
from data.products import products, hand_trace_products, generate_catalogue
from src.linear_search import linear_search
from src.session1_models import scan_cost_models, verify_search
from src.session3_amortized import run_growth_experiment
from src.session4_fingerprints import collision_demo
from src.session5_profiling import compare_search_strategies
from src.session6_model_selection import choose_strategy


def main():
    category, max_price = "Laptop", 60000
    results, comparisons = linear_search(products, category, max_price)
    print("SMART MARKETPLACE — CO1 BASELINE")
    print("-" * 48)
    print(f"Query: {category}, price < ₹{max_price:,}, stock > 0")
    for product in results:
        print(f"{product['id']} | {product['title']} | ₹{product['price']:,} | Stock: {product['stock']}")
    print(f"\nProducts: {len(products)} | Comparisons: {comparisons}")
    print("20-record oracle:", verify_search(hand_trace_products, category, max_price)["correct"])
    print("1000-record model:", scan_cost_models(1000))
    history, summary = run_growth_experiment(32)
    print("Dynamic array:", summary)
    _, fingerprints = collision_demo(2)
    print("Fingerprint collision buckets:", len(fingerprints["collision_buckets"]))
    profile = compare_search_strategies(generate_catalogue(1000))
    print("Profile correctness:", profile["correct"])
    print("Model selection:", choose_strategy(10000, 100))


if __name__ == "__main__":
    main()
