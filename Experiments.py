from EvoAlgorithm import loadFoodItems, genetic_algorithm
import pandas as pd
import matplotlib.pyplot as plt

all_food_items = loadFoodItems("data/GroceryDB_foods.csv")


# Run the baseline configuration with different seeds.
def baseline(seeds):
    optimals = []
    histories = []

    for seed in seeds:
        best, history = genetic_algorithm(
            all_food_items,
            population_size=100,
            method="rank",
            crossover_probability=0.2,
            mutation_probability=0.1,
            generations=1000,
            seed=seed
        )

        optimals.append(best.listScore)
        histories.extend(history)

    return optimals, histories


# Evaluate the effect of different population sizes.
def population_size(pop_sizes, seeds):
    fitness_values = []

    for population in pop_sizes:
        runs = []

        # Keep approximately the same search budget.
        generations = 100000 // population

        for seed in seeds:
            optimal, history = genetic_algorithm(
                all_food_items,
                population_size=population,
                method="rank",
                crossover_probability=0.2,
                mutation_probability=0.1,
                generations=generations,
                seed=seed
            )

            runs.append(optimal.listScore)

        fitness_values.append(runs)

    return fitness_values


if __name__ == "__main__":

    seeds = [111, 222, 333, 444, 555,
             666, 777, 888, 999, 1010]

    # Baseline experiment
    optimals, histories = baseline(seeds)

    print("\nBaseline Results:")
    print("Mean:", pd.Series(optimals).mean())
    print("Standard deviation:", pd.Series(optimals).std())

    # Plot average best and mean fitness across trials.
    baseline_history = pd.DataFrame(histories)
    baseline_history = baseline_history.groupby("generation").mean()

    plt.figure()
    plt.plot(baseline_history.index,
             baseline_history["best"], label="Best Fitness")
    plt.plot(baseline_history.index,
             baseline_history["mean"], label="Mean Fitness")

    plt.xlabel("Generation")
    plt.ylabel("Fitness")
    plt.title("Baseline Fitness over Generations")
    plt.legend()
    plt.tight_layout()
    plt.savefig("baseline_fitness.png")
    plt.close()

    # Population size experiment
    pop_sizes = [10, 50, 200]
    fitness_values = population_size(pop_sizes, seeds)

    results = pd.DataFrame(
        [optimals] + fitness_values,
        index=[100] + pop_sizes,
        columns=seeds
    )

    summary = pd.DataFrame({
        "Mean": results.mean(axis=1),
        "Standard deviation": results.std(axis=1),
        "Minimum": results.min(axis=1),
        "Maximum": results.max(axis=1)
    })

    print("\nPopulation Size Experiment:")
    print(summary)

    results.to_csv("population_results.csv")
    summary.to_csv("population_summary.csv")

    # Compare final fitness across population sizes.
    plt.figure()
    plt.boxplot([optimals] + fitness_values)
    plt.xticks([1, 2, 3, 4], ["100", "10", "50", "200"])
    plt.xlabel("Population Size")
    plt.ylabel("Final Best Fitness")
    plt.title("Effect of Population Size on Fitness")
    plt.tight_layout()
    plt.savefig("population_experiment.png")
    plt.close()