import random

class FoodItem:

    def __init__(self, name: str, store: str, category: str, processed_level: int, price: float, 
    weight: float, protein: float, fiber: float):
        self.name = name
        self.store = store #target, whole foods, or walmart
        self.category = category #baby-food, seafood, etc
        self.processed_level = processed_level #3-0, 3 being ultraprocessed
        self.weight = weight #in grams
        self.price = price #usd
        # per 100 grams
        self.protein = protein
        self.fiber = fiber
        self.score = self.itemScore()

        
    def itemScore(self):
        # +1 is to avoid divide by 0 errors
        # For ultraprocessed food the protein and fiber reward is reduced by half
        # if a food item is minimally processed the nutrition will double (divide by 0.5)
        den = (self.processed_level + 1) / 2
        nutrition = (self.weight / 100) * ((self.protein + self.fiber) / den)

        return nutrition / self.price

# Chromosome
class GroceryList:
    evaluation_count = 0
    def __init__(self, items: dict[FoodItem, int]):
        self.items = items
        self.budget = 75
        self._listScore = None

    # I changed this so that fitness is calculated only when we actually access listScore. 
    # The result is saved so we don't calculate it again for the same object.
    @property
    def listScore(self):
        if self._listScore is None:
            self._listScore = self.calculateScore()

        return self._listScore


    # Select a subset without repeating food items.
    def subset(self, n):
        selected = random.sample(
            list(self.items.items()), min(n, len(self.items))
        )
        return GroceryList(dict(selected))
    

    def calculateScore(self):
        GroceryList.evaluation_count += 1


        totalNutrition = 0
        totalCost = 0

        # Recover the nutrition score before dividing by cost.
        for item, quantity in self.items.items():
            totalNutrition += item.score * item.price * quantity
            totalCost += item.price * quantity

        # Penalize empty lists or lists over the budget.
        if totalCost > self.budget or totalCost == 0 or len(self.items) < 5:
            return -float("inf")

        # Reward diversity in food categories.
        categories = {item.category 
        for item, qty in self.items.items() 
        if qty > 0
        
        }

        diversity_reward = len(categories) * 10

        return (totalNutrition / totalCost) + diversity_reward




    
