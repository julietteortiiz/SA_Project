import random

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
    
    #return a subset of size n of original grocery list
    def subset(self, n):
        subset = {}
        for i in range(n):
            item = random.choice(list(self.items.items()))
            subset[item[0]] = item[1]
        return GroceryList(subset)



    
