import json
from datetime import datetime
import os

# Custom Exceptions
class OutOfStockError(Exception):
    """Custom exception for insufficient stock."""
    pass

class InvalidProductError(Exception):
    """Custom exception for invalid product selection."""
    pass

class InsufficientPaymentError(Exception):
    """Custom exception for insufficient payment."""
    pass

class Product:
    def __init__(self, product_id, name, price, stock, category="General", description=""):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category
        self.description = description
    
    def reduce_stock(self, quantity):
        """Reduce product stock by given quantity."""
        if quantity > self.stock:
            raise OutOfStockError(f"Only {self.stock} units of '{self.name}' available, but {quantity} requested.")
        self.stock -= quantity
    
    def __str__(self):
        stock_status = "✅ In Stock" if self.stock > 0 else "❌ Out of Stock"
        return f"{self.name} - ${self.price:.2f} | {stock_status} ({self.stock} available)"

class ShoppingCart:
    def __init__(self):
        self.items = {}  # {product_id: (product, quantity)}
        self.products = self._initialize_products()
    
    def _initialize_products(self):
        """Initialize the product catalog."""
        return {
            "P001": Product("P001", "Laptop", 999.99, 10, "Electronics", "High-performance laptop"),
            "P002": Product("P002", "Smartphone", 699.99, 15, "Electronics", "Latest smartphone"),
            "P003": Product("P003", "Headphones", 149.99, 25, "Electronics", "Noise-cancelling"),
            "P004": Product("P004", "T-Shirt", 19.99, 50, "Clothing", "Cotton t-shirt"),
            "P005": Product("P005", "Coffee Mug", 12.99, 30, "Home", "Ceramic mug"),
            "P006": Product("P006", "Book", 24.99, 20, "Books", "Bestselling novel"),
            "P007": Product("P007", "Backpack", 49.99, 12, "Accessories", "Water-resistant"),
            "P008": Product("P008", "Water Bottle", 29.99, 40, "Home", "Stainless steel"),
            "P009": Product("P009", "Mouse", 25.99, 8, "Electronics", "Wireless mouse"),
            "P010": Product("P010", "Keyboard", 79.99, 5, "Electronics", "Mechanical keyboard")
        }
    
    def display_products(self):
        """Display all available products."""
        print("\n" + "="*70)
        print("🛍️  AVAILABLE PRODUCTS")
        print("="*70)
        
        categories = {}
        for product in self.products.values():
            if product.category not in categories:
                categories[product.category] = []
            categories[product.category].append(product)
        
        for category, products in categories.items():
            print(f"\n📦 {category.upper()}")
            print("-" * 50)
            for product in products:
                print(f"🆔 {product.product_id}: {product}")
                if product.description:
                    print(f"   📝 {product.description}")
                print()
    
    def add_to_cart(self, product_id, quantity):
        """
        Add product to cart with comprehensive error handling.
        
        Raises:
            KeyError: If product ID doesn't exist
            ValueError: If quantity is not a valid positive number
            OutOfStockError: If insufficient stock available
        """
        try:
            # Check if product exists
            if product_id not in self.products:
                raise InvalidProductError(f"❌ Product ID '{product_id}' not found in store.")
            
            product = self.products[product_id]
            
            # Validate quantity input
            try:
                quantity = int(quantity)
            except ValueError:
                raise ValueError("❌ Quantity must be a valid whole number.")
            
            if quantity <= 0:
                raise ValueError("❌ Quantity must be a positive number.")
            
            # Check stock availability
            if quantity > product.stock:
                raise OutOfStockError(f"❌ Insufficient stock! Only {product.stock} units of '{product.name}' available.")
            
            # Add to cart or update quantity
            if product_id in self.items:
                self.items[product_id] = (product, self.items[product_id][1] + quantity)
            else:
                self.items[product_id] = (product, quantity)
            
            print(f"✅ Added {quantity} x '{product.name}' to cart successfully!")
            return True
            
        except (InvalidProductError, ValueError, OutOfStockError) as e:
            print(f"Error: {e}")
            return False
    
    def remove_from_cart(self, product_id):
        """
        Remove product from cart.
        
        Raises:
            KeyError: If product not in cart
        """
        try:
            if product_id not in self.items:
                raise InvalidProductError(f"❌ Product '{product_id}' not found in your cart.")
            
            product_name = self.items[product_id][0].name
            del self.items[product_id]
            print(f"✅ Removed '{product_name}' from cart successfully!")
            return True
            
        except InvalidProductError as e:
            print(f"Error: {e}")
            return False
    
    def view_cart(self):
        """Display current cart contents."""
        if not self.items:
            print("\n🛒 Your shopping cart is empty.")
            return
        
        print("\n" + "="*60)
        print("🛒 YOUR SHOPPING CART")
        print("="*60)
        
        total = 0
        for i, (product_id, (product, quantity)) in enumerate(self.items.items(), 1):
            item_total = product.price * quantity
            total += item_total
            print(f"{i}. {product.name}")
            print(f"   Quantity: {quantity} | Price: ${product.price:.2f} | Total: ${item_total:.2f}")
            print(f"   Product ID: {product_id}")
            print()
        
        print("-" * 60)
        print(f"💰 CART TOTAL: ${total:.2f}")
        print("=" * 60)
    
    def get_cart_total(self):
        """Calculate total amount in cart."""
        return sum(product.price * quantity for product, quantity in self.items.values())
    
    def checkout(self, payment_amount):
        """
        Process checkout and payment.
        
        Raises:
            ValueError: If payment amount is invalid
            InsufficientPaymentError: If payment is less than total
        """
        try:
            # Check if cart is empty
            if not self.items:
                raise ValueError("❌ Your cart is empty. Add items before checkout.")
            
            total = self.get_cart_total()
            
            # Validate payment amount
            try:
                payment_amount = float(payment_amount)
            except ValueError:
                raise ValueError("❌ Payment amount must be a valid number.")
            
            if payment_amount <= 0:
                raise ValueError("❌ Payment amount must be positive.")
            
            # Check if payment is sufficient
            if payment_amount < total:
                raise InsufficientPaymentError(
                    f"❌ Insufficient payment! Total: ${total:.2f}, Paid: ${payment_amount:.2f}\n"
                    f"   Additional ${total - payment_amount:.2f} required."
                )
            
            # Process the order (reduce stock)
            for product_id, (product, quantity) in self.items.items():
                product.reduce_stock(quantity)
            
            # Generate receipt
            change = payment_amount - total
            self._generate_receipt(total, payment_amount, change)
            
            # Clear cart after successful checkout
            self.items.clear()
            
            return True
            
        except (ValueError, InsufficientPaymentError, OutOfStockError) as e:
            print(f"Checkout failed: {e}")
            return False
    
    def _generate_receipt(self, total, payment_amount, change):
        """Generate and display receipt."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print("\n" + "="*50)
        print("🧾 ORDER RECEIPT")
        print("="*50)
        print(f"Date: {timestamp}")
        print("-" * 50)
        
        for product_id, (product, quantity) in self.items.items():
            item_total = product.price * quantity
            print(f"• {product.name} x {quantity}: ${item_total:.2f}")
        
        print("-" * 50)
        print(f"Subtotal: ${total:.2f}")
        print(f"Amount Paid: ${payment_amount:.2f}")
        print(f"Change: ${change:.2f}")
        print("=" * 50)
        print("✅ Thank you for your purchase! 🎉")
        print("=" * 50)
    
    def update_quantity(self, product_id, new_quantity):
        """
        Update quantity of a product in cart.
        
        Raises:
            KeyError: If product not in cart
            ValueError: If quantity is invalid
            OutOfStockError: If insufficient stock
        """
        try:
            if product_id not in self.items:
                raise InvalidProductError(f"❌ Product '{product_id}' not found in cart.")
            
            product = self.products[product_id]
            
            # Validate new quantity
            try:
                new_quantity = int(new_quantity)
            except ValueError:
                raise ValueError("❌ Quantity must be a valid whole number.")
            
            if new_quantity < 0:
                raise ValueError("❌ Quantity cannot be negative.")
            
            if new_quantity == 0:
                return self.remove_from_cart(product_id)
            
            # Check stock for the new quantity
            if new_quantity > product.stock:
                raise OutOfStockError(f"❌ Only {product.stock} units of '{product.name}' available.")
            
            self.items[product_id] = (product, new_quantity)
            print(f"✅ Updated '{product.name}' quantity to {new_quantity}.")
            return True
            
        except (InvalidProductError, ValueError, OutOfStockError) as e:
            print(f"Error: {e}")
            return False

def get_numeric_input(prompt, input_type=float):
    """Safely get numeric input from user with error handling."""
    while True:
        try:
            user_input = input(prompt).strip()
            if input_type == int:
                return int(user_input)
            else:
                return float(user_input)
        except ValueError:
            print("❌ Invalid input! Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n\nOperation cancelled.")
            return None

def main():
    cart = ShoppingCart()
    
    print("🎉 WELCOME TO THE ONLINE SHOPPING CART SYSTEM!")
    print("=" * 55)
    
    while True:
        print("\n📋 MAIN MENU:")
        print("1. 🏪 Browse Products")
        print("2. 🛒 View Cart")
        print("3. ➕ Add Item to Cart")
        print("4. ✏️  Update Item Quantity")
        print("5. ❌ Remove Item from Cart")
        print("6. 💰 Checkout")
        print("7. 🚪 Exit")
        print("-" * 35)
        
        try:
            choice = input("Enter your choice (1-7): ").strip()
            
            if choice == "1":
                cart.display_products()
                
            elif choice == "2":
                cart.view_cart()
                
            elif choice == "3":
                cart.display_products()
                product_id = input("\nEnter Product ID to add: ").strip().upper()
                quantity = get_numeric_input("Enter quantity: ", int)
                if quantity is not None:
                    cart.add_to_cart(product_id, quantity)
                
            elif choice == "4":
                cart.view_cart()
                if cart.items:
                    product_id = input("\nEnter Product ID to update: ").strip().upper()
                    new_quantity = get_numeric_input("Enter new quantity: ", int)
                    if new_quantity is not None:
                        cart.update_quantity(product_id, new_quantity)
                
            elif choice == "5":
                cart.view_cart()
                if cart.items:
                    product_id = input("\nEnter Product ID to remove: ").strip().upper()
                    cart.remove_from_cart(product_id)
                
            elif choice == "6":
                cart.view_cart()
                if cart.items:
                    total = cart.get_cart_total()
                    print(f"\n💰 Total amount to pay: ${total:.2f}")
                    payment = get_numeric_input("Enter payment amount: $")
                    if payment is not None:
                        success = cart.checkout(payment)
                        if success:
                            print("\n🎊 Order completed successfully! Your items will be shipped soon.")
                
            elif choice == "7":
                print("\n🙏 Thank you for shopping with us!")
                print("👋 Goodbye! Visit again!")
                break
                
            else:
                print("❌ Invalid choice! Please enter a number between 1-7.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Thank you for using our shopping system! Goodbye!")
            break
        except Exception as e:
            print(f"❌ An unexpected error occurred: {e}")

# Demonstration of the exception handling
def demonstrate_exceptions():
    """Demonstrate the exception handling features."""
    print("\n" + "="*60)
    print("🛡️  EXCEPTION HANDLING DEMONSTRATION")
    print("="*60)
    
    cart = ShoppingCart()
    
    # Demonstrate InvalidProductError (KeyError)
    print("\n1. Testing Invalid Product ID:")
    cart.add_to_cart("INVALID_ID", 1)
    
    # Demonstrate ValueError for quantity
    print("\n2. Testing Invalid Quantity:")
    cart.add_to_cart("P001", "invalid_quantity")
    
    # Demonstrate OutOfStockError
    print("\n3. Testing Insufficient Stock:")
    cart.add_to_cart("P001", 100)  # More than available stock
    
    # Demonstrate InsufficientPaymentError
    print("\n4. Testing Checkout with Insufficient Payment:")
    cart.add_to_cart("P001", 1)
    cart.checkout(10.00)  # Less than total

if __name__ == "__main__":
    # Uncomment the line below to see exception demonstrations
    # demonstrate_exceptions()
    
    main()