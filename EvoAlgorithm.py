from GroceryList import FoodItem, GroceryList
import pandas as pd
import random
import math
import argparse
import re


# This is a filter This removes products whose recorded weight is more than
# twice the weight extracted from their name.
def valid_package_weight(row):
    name = row["name"].lower()
    weight = row["package_weight"]

    match = re.search(r"(\d+(?:\.\d+)?)\s*(oz|lb)\b", name)

    if match is None:
        return True

    amount = float(match.group(1))
    unit = match.group(2)

    if unit == "oz":
        expected_weight = amount * 28.3495
    else:
        expected_weight = amount * 453.592

    return weight <= expected_weight * 2




def loadFoodItems(filename):
    df = pd.read_csv(filename)

    columns = [
        "name", "store", "harmonized single category",
        "f_FPro_class", "price", "package_weight",
        "Protein", "Fiber, total dietary"
    ]

    #I decided to remove products with missing required nutritional information 
    # rather than assume their missing values are zero.
    # Remove rows with missing required values
    df = df.dropna(subset=columns)

    # Remove invalid prices and weights
    df = df[(df["price"] > 0) & (df["package_weight"] > 0)]
    df = df[df["f_FPro_class"].isin([0, 1, 2, 3])]



     # Keep nutritional values marked as converted to 100g
    df = df[df["is_Nuts_Converted_100g"] == 1]

    # Remove invalid nutritional values
    df = df[
        (df["Protein"] >= 0) &
        (df["Fiber, total dietary"] >= 0) &
        (df["Protein"] + df["Fiber, total dietary"] <= 100)
    ]

    # Remove packages over 10kg
    df = df[df["package_weight"] <= 10000]
    df = df[df.apply(valid_package_weight, axis=1)]

    




    foodItems = []

    for _, row in df.iterrows():
        item = FoodItem(
            row["name"],
            row["store"],
            row["harmonized single category"],
            int(row["f_FPro_class"]),
            row["price"],
            row["package_weight"],
            row["Protein"],
            row["Fiber, total dietary"],
        )

        foodItems.append(item)

    return foodItems

def initialize_solution(selected_foods, budget=75):
    g_list = {}
    total_cost = 0

    for item in random.sample(selected_foods, len(selected_foods)):
        max_affordable = int((budget - total_cost) // item.price)
        if max_affordable < 1:
            continue  

        quantity = random.randint(1, min(5, max_affordable))
        g_list[item] = quantity
        total_cost += item.price * quantity

    return GroceryList(g_list)



def initialize_population(all_food_items, n):
    P = []
    for i in range(n):
        selected_foods = random.sample(all_food_items, k=5)
        P.append(initialize_solution(selected_foods))
    return P

#Source: https://www.geeksforgeeks.org/python/sorting-objects-of-user-defined-class-in-python/
def rank(P, num_parents):
    parents = []
    sorted_P = sorted(P, key = lambda x: x.listScore, reverse=True)
    n = len(P)
    p = [n - i for i in range(n)] 
    return random.choices(sorted_P, weights = p, k = num_parents) 

def roulette(P, num_parents):
    # Select parents based on their fitness, giving individuals
    # with higher fitness a higher chance of being selected.
    valid_P = [
       individual for individual in P
       if math.isfinite(individual.listScore)
   ]

    scores = [individual.listScore for individual in valid_P]
    minimum = min(scores)

    # Shift fitness scores because probabilities cannot be negative.
    weights = [
        score - minimum + 0.000001
        for score in scores
    ]

    return random.choices(
        valid_P, weights=weights, k=num_parents
    )


def apply_crossover(parents, crossover_probability):
    num_parents = len(parents)
    offspring = []

    for i in range(math.ceil(num_parents/2)):
        p1 = random.choice(parents)
        p2 = random.choice(parents)

        # Keep parent 1 if crossover does not occur.
        if random.random() >= crossover_probability:
            offspring.append(GroceryList(p1.items.copy()))
            continue

        offspring_items = dict(p1.subset(math.ceil(len(p1.items)/2)).items)
        p2_items = p2.subset(math.ceil(len(p2.items)/2))

        for item, qty in p2_items.items.items():
            offspring_items[item] = qty

        offspring.append(GroceryList(offspring_items))

    return offspring

# Randomly modify grocery lists to introduce new solutions by:
# Increase the quantity of an existing food.
# Decrease the quantity of an existing food.
# Add a new food to the grocery list.

def apply_mutation(offspring, all_food_items, mutation_probability):
    mutated_offspring = []

    for child in offspring:
        items = child.items.copy()

        if random.random() < mutation_probability:
            action = random.choice(["increase", "decrease", "add"])

            if action == "increase" and items:
                item = random.choice(list(items))
                items[item] += 1

            elif action == "decrease" and items:
                item = random.choice(list(items))
                items[item] -= 1

                if items[item] == 0:
                    del items[item]

            elif action == "add":
                item = random.choice(all_food_items)
                items[item] = items.get(item, 0) + 1

        mutated_offspring.append(GroceryList(items))

    return mutated_offspring


# Repair grocery lists that exceed the budget or are empty.

def repair(offspring, all_food_items):
    repaired_offspring = []

    for child in offspring:
        items = child.items.copy()
        total_cost = sum(item.price * qty for item, qty in items.items())

        # Remove quantities until within budget
        while total_cost > 75 and items:
            item = random.choice(list(items))
            items[item] -= 1
            total_cost -= item.price

            if items[item] == 0:
                del items[item]

        # Ensure at least five distinct food items
        while len(items) < 5:
            affordable = []

            # Try random products first
            for _ in range(50):
                candidate = random.choice(all_food_items)

                if candidate not in items and candidate.price <= 75 - total_cost:
                    affordable.append(candidate)
                    break

            # Search the entire dataset if necessary
            if not affordable:
                affordable = [
                    item for item in all_food_items
                    if item not in items
                    and item.price <= 75 - total_cost
                ]

            if affordable:
                item = random.choice(affordable)
                items[item] = 1
                total_cost += item.price

            elif items:
                # Free up money to add more items
                item = random.choice(list(items))
                items[item] -= 1
                total_cost -= item.price

                if items[item] == 0:
                    del items[item]

            else:
                raise ValueError("Cannot create an affordable list")

        repaired_offspring.append(GroceryList(items))

    return repaired_offspring





def select_parents(P, method, num_parents):
    if method == "rank":
        return rank(P, num_parents)
    elif method == "roulette":
        return roulette(P, num_parents)
    else:
        raise ValueError("Method requested was neither rank or roulette")
    
    
    
# Evolve the population until the search budget is exhausted.
def genetic_algorithm(all_food_items, population_size, method,
                      crossover_probability, mutation_probability,
                      generations, seed):

    random.seed(seed)

    P = initialize_population(all_food_items, population_size)
    P = repair(P, all_food_items)

    history = []

    for generation in range(generations + 1):

        best = max(P, key=lambda x: x.listScore)
        mean = sum(x.listScore for x in P) / len(P)

        # Show how the best grocery list evolves.
        if generation in [0, 100, 250, 500, 1000]:
            print(f"\nBest Grocery List at Generation {generation}:")

            for item, qty in best.items.items():
                print(item.name, qty)

            total_cost = sum(
                item.price * qty for item, qty in best.items.items()
            )

            print("Total Cost:", round(total_cost, 2))
            print("Fitness:", round(best.listScore, 4))
            print()



        # Record fitness for our experiments.
        history.append({
            "generation": generation,
            "best": best.listScore,
            "mean": mean
        })

        print(f"Generation {generation}: Best = {best.listScore:.4f}, Mean = {mean:.4f}")

        if generation == generations:
            break

        # Preserve the best individual (elitism).
        new_P = [best]

        while len(new_P) < population_size:
            parents = select_parents(P, method, 2)

            offspring = apply_crossover(parents, crossover_probability)

            offspring = apply_mutation(offspring, all_food_items, mutation_probability)

            offspring = repair(offspring, all_food_items)

            new_P.extend(offspring)

        P = new_P[:population_size]

    return best, history



def random_search(all_food_items, evaluations, seed):
    random.seed(seed)

    best = None
    history = []

    for i in range(evaluations):

        # Generate a random individual using the same
        # method as the GA's initial population.
        individual = initialize_population(all_food_items, 1)
        individual = repair(individual, all_food_items)[0]

        # Keep the best solution found so far.
        if best is None or individual.listScore > best.listScore:
            best = individual

        history.append({
            "evaluation": i + 1,
            "best": best.listScore
        })

    return best, history




    
if __name__ == "__main__":

    # Allows changing the GA parameters using the command line.
    parser = argparse.ArgumentParser()

    parser.add_argument("--population", type=int, default=10)
    parser.add_argument("--selection", choices=["rank", "roulette"], default="rank")
    parser.add_argument("--crossover", type=float, default=0.8)
    parser.add_argument("--mutation", type=float, default=0.1)
    parser.add_argument("--generations", type=int, default=100)
    parser.add_argument("--seed", type=int, default=888)

    args = parser.parse_args()

    all_food_items = loadFoodItems("data/GroceryDB_foods.csv")
    print("Total Food Items:", len(all_food_items))

    




    GroceryList.evaluation_count = 0

    best, history = genetic_algorithm(
        all_food_items,
        args.population,
        args.selection,
        args.crossover,
        args.mutation,
        args.generations,
        args.seed
    )

    print("Actual GA Evaluations:", GroceryList.evaluation_count)

    print("\nBest Grocery List:")

    for item, qty in best.items.items():
        print(item.name, qty)

    total_cost = sum(item.price * qty for item, qty in best.items.items())

    print("Total Cost:", total_cost)
    print("Final Fitness:", best.listScore)

    #Testing Random Search

    evaluations = args.population + args.generations * (
        args.population - 1
    )

    GroceryList.evaluation_count = 0  # IMPORTANT

    random_best, random_history = random_search(
        all_food_items,
        evaluations=evaluations,
        seed=args.seed
    )

    print("Actual Random Search Evaluations:",
          GroceryList.evaluation_count)

    print("Fitness Evaluation Budget:", evaluations)

    print("\nRandom Search Results:")

    for item, qty in random_best.items.items():
        print(item.name, qty)

    
    # Calculate the total cost of the random search solution
    random_cost = sum(
        item.price * qty for item, qty in random_best.items.items()
    )
    print("Total Cost:", round(random_cost, 2))

    print("Final Fitness:", random_best.listScore)

