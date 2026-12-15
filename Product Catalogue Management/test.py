from datetime import date, timedelta

class Inventory:

    def __init__(self, foodstuff_name, foodstuff_quantity, date_purchased_foodstuff):
        self.foodstuff_name = foodstuff_name
        self.foodstuff_quantity = foodstuff_quantity
        self.date_purchased_foodstuff = date.fromisoformat(date_purchased_foodstuff)

    def foodstuff_expiry_date(self):
        return (self.date_purchased_foodstuff + timedelta(days=7))

    def action(self):
        if date.today() >= self.foodstuff_expiry_date():
            return ("Replace foodstuff")
        else:
            return ("Foodstuff is okay!")

    def to_dict(self):
        return {
            "foodstuff_name": self.foodstuff_name,
            "foodstuff_quantity": self.foodstuff_quantity,
            "date_purchased_foodstuff": self.date_purchased_foodstuff.isoformat(),
            "action": self.action()
        }

    def check_quantity(self):
        return  f'Total quantity is {self.foodstuff_quantity}'

    def use_foodstuff(self,foodstuff_amount_used):
        if self.foodstuff_quantity < foodstuff_amount_used:
            return f'Not enought {self.foodstuff_name} in stock'
        self.foodstuff_quantity -= foodstuff_amount_used
        return f'Used {foodstuff_amount_used} of {self.foodstuff_name}'

    def check_remaining_stock(self):
        return f'Remaining stock of {self.foodstuff_name} is {self.foodstuff_quantity}'


class InventoryTracker:

    def __init__(self):
        self.inventory = []

    def add_foodstuff(self, foodstuff_name, foodstuff_quantity, date_purchased_foodstuff):
        foodstuff_name = foodstuff_name.strip().lower()

        if not foodstuff_name:
            raise ValueError("foodstuff name cannot be empty")
        
        if not foodstuff_quantity:
            raise ValueError("foodstuff quantity cannot be empty")

        self.inventory.append(Inventory(foodstuff_name, foodstuff_quantity, date_purchased_foodstuff))
        return "Inventory added successfullly"

    def view_available_foodstuff(self):
        stock = []
        for foodstuff in self.inventory:
            stock.append(foodstuff.to_dict())
        return stock

inventory = InventoryTracker()
inventory.add_foodstuff('Beans', '10', '2026-12-07')
inventory.add_foodstuff('Rice', '50', '2026-12-03')
print(inventory.view_available_foodstuff())

            




        
            
        
        

        
        




    
        

        






        




        

        


        

        


    


       

            
           
       
       
        
       
    
       





    


   




