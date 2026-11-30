from GroceryList import FoodItem, GroceryList
import pandas as pd
import random
import math

random.seed(888)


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
    for item in selected_foods:
        quantity = random.randint(0, 5)
        g_list[item] = quantity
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

def roulette(P):
    parents = []
    return parents

def apply_crossover(parents):
    num_parents = len(parents)
    offspring = []
    for i in range(math.ceil(num_parents/2)):
        p1 = random.choice(parents)
        p2 = random.choice(parents)
        offspring_items = dict(p1.subset(math.floor(len(p1.items)/2)).items)
        p2_items = p2.subset(math.floor(len(p2.items)/2))
        for item, qty in p2_items.items.items():
            offspring_items[item] = qty
        offspring.append(GroceryList(offspring_items))
    return offspring

#def apply_mutation(offspring):


def select_parents(P, method, num_parents):
    if method == "rank":
        return rank(P, num_parents)
    elif method == "roulette":
        return roulette(P, num_parents)
    else:
        raise ValueError("Method requested was neither rank or roulette")
    
if __name__ == "__main__":
    #Read in CSV file, get all valid food items
    all_food_items = loadFoodItems("data/GroceryDB_foods.csv")
    print("Total Food Items:", len(all_food_items))

    #Create Initial Population
    #Evaluate fitness: GroceryList calculates fitness upon creation
    num_solutions = 4
    P = initialize_population(all_food_items, num_solutions)
    
    search_budget = 1
    #Choose either "rank" or "roulette"
    method = "rank"
    while search_budget >= 0:
        num_parents = 2
        parents = select_parents(P, method, num_parents)
        offspring = apply_crossover(parents)
        search_budget -= 1
        apply_mutation(offspring)
    #     selected_offspring = evaluate_offspring()
    #     for offspring in selected_offspring:
    #         P.add(offspring)
         



