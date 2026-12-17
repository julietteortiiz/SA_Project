from EvoAlgorithm import loadFoodItems, genetic_algorithm, random_search
from GroceryList import GroceryList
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
    population_histories = {}

    for population in pop_sizes:
        runs = []
        histories = []

        # Keep approximately the same evaluation budget.
        budget = 99100
        generations = (budget - population) // (population - 1)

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

            # Save final fitness and generation history.
            runs.append(optimal.listScore)
            histories.extend(history)

        fitness_values.append(runs)
        population_histories[population] = histories

    return fitness_values, population_histories


# Evaluate the effect of different selection methods.
def selection_experiment(methods, seeds):
    fitness_values = []
    selection_histories = {}

    for method in methods:
        runs = []
        histories = []

        for seed in seeds:
            best, history = genetic_algorithm(
                all_food_items,
                population_size=100,
                method=method,
                crossover_probability=0.2,
                mutation_probability=0.1,
                generations=1000,
                seed=seed
            )

            # Save final fitness and generation history.
            runs.append(best.listScore)
            histories.extend(history)

        fitness_values.append(runs)
        selection_histories[method] = histories

    return fitness_values, selection_histories


# Evaluate the effect of different mutation probabilities.
def mutation_experiment(probabilities, seeds):
    fitness_values = []
    mutation_histories = {}

    for probability in probabilities:
        runs = []
        histories = []

        for seed in seeds:
            best, history = genetic_algorithm(
                all_food_items,
                population_size=100,
                method="rank",
                crossover_probability=0.2,
                mutation_probability=probability,
                generations=1000,
                seed=seed
            )

            # Save final fitness and generation history.
            runs.append(best.listScore)
            histories.extend(history)

        fitness_values.append(runs)
        mutation_histories[probability] = histories

    return fitness_values, mutation_histories

# Checking the effect of different crossover probabilities.
def crossover_experiment(probabilities, seeds):
    fitness_values = []
    crossover_histories = {}

    for probability in probabilities:
        runs = []
        histories = []

        for seed in seeds:
            best, history = genetic_algorithm(
                all_food_items,
                population_size=100,
                method="rank",
                crossover_probability=probability,
                mutation_probability=0.1,
                generations=1000,
                seed=seed
            )

            # Save final fitness and generation history.
            runs.append(best.listScore)
            histories.extend(history)

        fitness_values.append(runs)
        crossover_histories[probability] = histories

    return fitness_values, crossover_histories

# Compare the best GA configuration against random search.
def random_search_experiment(config, seeds):
    ga_values = []
    random_values = []
    ga_histories = []
    random_histories = []

    for seed in seeds:

        # Run the GA and count fitness evaluations.
        GroceryList.evaluation_count = 0

        ga_best, ga_history = genetic_algorithm(
            all_food_items,
            population_size=config["population"],
            method=config["selection"],
            crossover_probability=config["crossover"],
            mutation_probability=config["mutation"],
            generations=config["generations"],
            seed=seed
        )

        budget = GroceryList.evaluation_count

        # Run random search with the same evaluation budget.
        GroceryList.evaluation_count = 0

        random_best, random_history = random_search(
            all_food_items,
            evaluations=budget,
            seed=seed
        )

        # Verify that both algorithms use the same budget.
        assert GroceryList.evaluation_count == budget

        ga_values.append(ga_best.listScore)
        random_values.append(random_best.listScore)

        # Convert generations into fitness evaluations.
        for entry in ga_history:
            entry["evaluation"] = (
                config["population"]
                + entry["generation"] * (config["population"] - 1)
            )

        ga_histories.extend(ga_history)
        random_histories.extend(random_history)

    return ga_values, random_values, ga_histories, random_histories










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

    fitness_values, population_histories = population_size(
        pop_sizes, seeds
    )

    # Reuse the baseline population history.
    population_histories[100] = histories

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

    # Compare fitness over generations.
    plt.figure()

    for population in sorted(population_histories):
        history_df = pd.DataFrame(population_histories[population])
        average_history = history_df.groupby("generation").mean()

        plt.plot(
            average_history.index,
            average_history["best"],
            label=f"Population {population}"
        )

    plt.xlabel("Generation")
    plt.ylabel("Average Best Fitness")
    plt.title("Population Size: Fitness over Generations")
    plt.legend()
    plt.tight_layout()
    plt.savefig("population_fitness_history.png")
    plt.close()

    # Selection method experiment
    methods = ["roulette"]

    selection_values, selection_histories = selection_experiment(
        methods, seeds
    )

    # Reuse rank selection results from the baseline.
    selection_histories["rank"] = histories

    selection_results = pd.DataFrame(
        [optimals] + selection_values,
        index=["rank", "roulette"],
        columns=seeds
    )

    selection_summary = pd.DataFrame({
        "Mean": selection_results.mean(axis=1),
        "Standard deviation": selection_results.std(axis=1),
        "Minimum": selection_results.min(axis=1),
        "Maximum": selection_results.max(axis=1)
    })

    print("\nSelection Method Experiment:")
    print(selection_summary)

    selection_results.to_csv("selection_results.csv")
    selection_summary.to_csv("selection_summary.csv")

    # Compare fitness over generations for both methods.
    plt.figure()

    for method in ["rank", "roulette"]:
        history_df = pd.DataFrame(selection_histories[method])
        average_history = history_df.groupby("generation").mean()

        plt.plot(
            average_history.index,
            average_history["best"],
            label=method
        )

    plt.xlabel("Generation")
    plt.ylabel("Average Best Fitness")
    plt.title("Effect of Selection Method on Fitness")
    plt.legend()
    plt.tight_layout()
    plt.savefig("selection_fitness_history.png")
    plt.close()


    # Mutation probability experiment
      
    probabilities = [0.0, 0.3]

    mutation_values, mutation_histories = mutation_experiment(
        probabilities, seeds
    )

    # Reuse the baseline mutation probability.
    mutation_histories[0.1] = histories

    mutation_results = pd.DataFrame(
        [optimals] + mutation_values,
        index=[0.1] + probabilities,
        columns=seeds
    )

    mutation_summary = pd.DataFrame({
        "Mean": mutation_results.mean(axis=1),
        "Standard deviation": mutation_results.std(axis=1),
        "Minimum": mutation_results.min(axis=1),
        "Maximum": mutation_results.max(axis=1)
    })

    print("\nMutation Probability Experiment:")
    print(mutation_summary)

    mutation_results.to_csv("mutation_results.csv")
    mutation_summary.to_csv("mutation_summary.csv")

    # Compare fitness over generations.
    plt.figure()

    for probability in sorted(mutation_histories):
        history_df = pd.DataFrame(
            mutation_histories[probability]
        )
        average_history = history_df.groupby("generation").mean()

        plt.plot(
            average_history.index,
            average_history["best"],
            label=f"Mutation {probability}"
        )

    plt.xlabel("Generation")
    plt.ylabel("Average Best Fitness")
    plt.title("Effect of Mutation Probability on Fitness")
    plt.legend()
    plt.tight_layout()
    plt.savefig("mutation_fitness_history.png")
    plt.close()

    # Crossover probability experiment
    crossover_probabilities = [0.0, 0.8]

    crossover_values, crossover_histories = crossover_experiment(
        crossover_probabilities, seeds
    )

    # Reuse the baseline crossover probability.
    crossover_histories[0.2] = histories

    crossover_results = pd.DataFrame(
        [optimals] + crossover_values,
        index=[0.2] + crossover_probabilities,
        columns=seeds
    )

    crossover_summary = pd.DataFrame({
        "Mean": crossover_results.mean(axis=1),
        "Standard deviation": crossover_results.std(axis=1),
        "Minimum": crossover_results.min(axis=1),
        "Maximum": crossover_results.max(axis=1)
    })

    print("\nCrossover Probability Experiment:")
    print(crossover_summary)

    crossover_results.to_csv("crossover_results.csv")
    crossover_summary.to_csv("crossover_summary.csv")

    #Compare fitness over generations.
    plt.figure()

    for probability in sorted(crossover_histories):
        history_df = pd.DataFrame(
            crossover_histories[probability]
        )
        average_history = history_df.groupby("generation").mean()

        plt.plot(
            average_history.index,
            average_history["best"],
            label=f"Crossover {probability}"
        )

    plt.xlabel("Generation")
    plt.ylabel("Average Best Fitness")
    plt.title("Effect of Crossover Probability on Fitness")
    plt.legend()
    plt.tight_layout()
    plt.savefig("crossover_fitness_history.png")
    plt.close()
    

     # Find the best-performing configuration from each experiment.
    candidates = [
        ("population", summary["Mean"].idxmax(),
         summary["Mean"].max()),

        ("selection", selection_summary["Mean"].idxmax(),
         selection_summary["Mean"].max()),

        ("mutation", mutation_summary["Mean"].idxmax(),
         mutation_summary["Mean"].max()),

        ("crossover", crossover_summary["Mean"].idxmax(),
         crossover_summary["Mean"].max())
    ]

    # Select the configuration with the highest mean fitness.
    parameter, value, score = max(
        candidates, key=lambda x: x[2]
    )

    # Start with the baseline configuration.
    best_config = {
        "population": 100,
        "selection": "rank",
        "mutation": 0.1,
        "crossover": 0.2,
        "generations": 1000
    }

    # Apply the best-performing parameter.
    best_config[parameter] = value

    # Adjust generations if population size changes.
    population = int(best_config["population"])
    best_config["population"] = population

    best_config["generations"] = (
        (99100 - population) // (population - 1)
    )

    print("\nBest GA Configuration:")
    print(best_config)
    print("Mean Fitness:", score)

        # Compare the best GA against random search.
    ga_values, random_values, ga_histories, random_histories = (
        random_search_experiment(best_config, seeds)
    )

    comparison_results = pd.DataFrame(
        [ga_values, random_values],
        index=["Genetic Algorithm", "Random Search"],
        columns=seeds
    )

    comparison_summary = pd.DataFrame({
        "Mean": comparison_results.mean(axis=1),
        "Standard deviation": comparison_results.std(axis=1),
        "Minimum": comparison_results.min(axis=1),
        "Maximum": comparison_results.max(axis=1)
    })

    print("\nGA vs. Random Search:")
    print(comparison_summary)

    comparison_results.to_csv("comparison_results.csv")
    comparison_summary.to_csv("comparison_summary.csv")

    # Average fitness across all seeds.
    ga_average = pd.DataFrame(ga_histories)
    ga_average = ga_average.groupby("evaluation").mean()

    random_average = pd.DataFrame(random_histories)
    random_average = random_average.groupby("evaluation").mean()

    # Compare both algorithms using fitness evaluations.
    plt.figure()

    plt.plot(
        ga_average.index,
        ga_average["best"],
        label="Genetic Algorithm"
    )

    plt.plot(
        random_average.index,
        random_average["best"],
        label="Random Search"
    )

    plt.xlabel("Fitness Evaluations")
    plt.ylabel("Average Best Fitness")
    plt.title("Genetic Algorithm vs. Random Search")
    plt.legend()
    plt.tight_layout()
    plt.savefig("random_search_comparison.png")
    plt.close()









