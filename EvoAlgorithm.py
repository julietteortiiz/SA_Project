from GroceryList import FoodItem, GroceryList
import pandas as pd
import random
import math
import argparse




def loadFoodItems(filename):
    df = pd.read_csv(filename)

    columns = [
        "name", "store", "harmonized single category",
        "f_FPro_class", "price", "package_weight",
        "Protein", "Fiber, total dietary", "Sugars, total"
    ]

    #I decided to remove products with missing required nutritional information 
    # rather than assume their missing values are zero.
    # Remove rows with missing required values
    df = df.dropna(subset=columns)

    # Remove invalid prices and weights
    df = df[(df["price"] > 0) & (df["package_weight"] > 0)]
    df = df[df["f_FPro_class"].isin([0, 1, 2, 3])]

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
            row["Sugars, total"]
        )

        foodItems.append(item)

    return foodItems

def initialize_solution(selected_foods):
    g_list = {}
    total_cost = 0

    for item in selected_foods:
        quantity = random.randint(1, 5)

        if total_cost + (item.price * quantity) <= 75: # keep in the budget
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

        # Reduce quantities until the list is within budget.
        while total_cost > 75 and items:
            item = random.choice(list(items))
            items[item] -= 1
            total_cost -= item.price

            if items[item] == 0:
                del items[item]

        # Make sure the grocery list is not empty.
        if not items:
            affordable = [item for item in all_food_items if item.price <= 75]
            item = random.choice(affordable)
            items[item] = 1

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


    
if __name__ == "__main__":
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

    best, history = genetic_algorithm(
        all_food_items,
        args.population,
        args.selection,
        args.crossover,
        args.mutation,
        args.generations,
        args.seed
    )

    print("\nBest Grocery List:")

    for item, qty in best.items.items():
        print(item.name, qty)

    total_cost = sum(item.price * qty for item, qty in best.items.items())

    print("Total Cost:", total_cost)
    print("Final Fitness:", best.listScore)
         



