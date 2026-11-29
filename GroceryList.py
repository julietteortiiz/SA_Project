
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
        self.score = itemScore(self)

    def itemScore(self):
        # +1 is to avoid divide by 0 errors
        # over 2 means that if a food it is ultraprocessed it's nutrition will be reduced by half
        # if a food item is minimally processed the nutrition will double (divide by 0.5)
        den = (self.processed_level + 1) / 2 
        nutitrion = (self.weight * (self.protein + self.fiber - self.sugars)) / den
        return nutrition / self.price

class GroceryList:
    def __init__(items: dict[FoodItem, int]):
        self.items = items
        self.listScore = 0

        def calculateScore(self):
            self.listScore = 0
            for item in self.items:
                score += item.score






