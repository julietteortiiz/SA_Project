import pandas as pd





class FoodItem:

    def __init__(self, name: str, store: str, category: str, processed_level: int, price: float, 
    weight: float, protein: float, fiber: float, sugars: float):
        self.name = name
        self.store = store #target, whole foods, or walmart
        self.category = category #baby-food, seafood, etc
        self.processed_level = processed_level #3-0, 3 being ultraprocessed
        self.weight = weight #in grams
        self.price = price #usd
        # per 100 grams
        self.protein = protein
        self.fiber = fiber
        self.sugars = sugars
        self.score = self.itemScore()

        

    def itemScore(self):
        # +1 is to avoid divide by 0 errors
        # For ultraprocessed food the protein and fiber reward is reduced by half
        # if a food item is minimally processed the nutrition will double (divide by 0.5)
        den = (self.processed_level + 1) / 2 
        nutrition = (self.weight / 100) * ((self.protein + self.fiber) / den - self.sugars)

        return nutrition / self.price


    
# Chromosome
class GroceryList:
    def __init__(self, items: dict[FoodItem, int]):
        self.items = items
        self.budget = 75
        self.listScore = self.calculateScore()

    def calculateScore(self):
        totalNutrition = 0
        totalCost = 0
        # we shouldn't add each item's score because each item score is 
        # already divided by its price --> So can recover each item's nutrition
        # score by multiplying item.score by item.price.
        for item, quantity in self.items.items():
            totalNutrition += item.score * item.price * quantity
            totalCost += item.price * quantity

        # Penalize invalid grocery lists that goes over the budget (75)
        if totalCost > self.budget or totalCost == 0:
            return -float("inf")

        return totalNutrition / totalCost
    

import pandas as pd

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


if __name__ == "__main__":
    foods = loadFoodItems("data/GroceryDB_foods.csv")

    print("Number of valid food items:", len(foods))

    for item in foods[:5]:
        print(item.name, item.price, item.score)






