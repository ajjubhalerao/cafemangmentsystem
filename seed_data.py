import os
from decimal import Decimal
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_project.settings')
django.setup()

from cafe.models import FoodItem, Order, OrderItem


SAMPLE_FOODS = [
    {
        'name': 'Cold Coffee',
        'category': 'Coffee',
        'price': Decimal('120.00'),
        'description': 'Chilled creamy coffee topped with chocolate drizzle.',
        'image': 'food_images/cold_coffee.jpg',
    },
    {
        'name': 'Hot Cappuccino',
        'category': 'Coffee',
        'price': Decimal('140.00'),
        'description': 'Freshly brewed espresso with velvety steamed milk foam.',
        'image': 'food_images/cappuccino.jpg',
    },
    {
        'name': 'Masala Chai',
        'category': 'Tea',
        'price': Decimal('40.00'),
        'description': 'Hot spiced Indian tea brewed with ginger and cardamom.',
        'image': 'food_images/masala_chai.jpg',
    },
    {
        'name': 'Veg Grilled Sandwich',
        'category': 'Snacks',
        'price': Decimal('95.00'),
        'description': 'Crispy toasted sandwich stuffed with fresh veggies and cheese.',
        'image': 'food_images/veg_sandwich.jpg',
    },
    {
        'name': 'Crispy French Fries',
        'category': 'Snacks',
        'price': Decimal('90.00'),
        'description': 'Golden salted potato fries served with tomato ketchup.',
        'image': 'food_images/french_fries.jpg',
    },
    {
        'name': 'Margherita Pizza',
        'category': 'Fast Food',
        'price': Decimal('220.00'),
        'description': 'Classic cheese pizza topped with fresh basil leaves.',
        'image': 'food_images/margherita_pizza.jpg',
    },
    {
        'name': 'Classic Veg Burger',
        'category': 'Fast Food',
        'price': Decimal('130.00'),
        'description': 'Crispy veggie patty with melted cheese, lettuce, and tomato.',
        'image': 'food_images/veg_burger.jpg',
    },
    {
        'name': 'Chocolate Brownie',
        'category': 'Dessert',
        'price': Decimal('110.00'),
        'description': 'Warm fudgy chocolate brownie with rich chocolate sauce.',
        'image': 'food_images/chocolate_brownie.jpg',
    },
    {
        'name': 'Blueberry Muffin',
        'category': 'Dessert',
        'price': Decimal('85.00'),
        'description': 'Soft bakery-style muffin loaded with juicy blueberries.',
        'image': 'food_images/blueberry_muffin.jpg',
    },
    {
        'name': 'Mango Smoothie',
        'category': 'Beverages',
        'price': Decimal('150.00'),
        'description': 'Refreshing thick mango smoothie blended with chilled yogurt.',
        'image': 'food_images/mango_smoothie.jpg',
    },
]


SAMPLE_ORDERS = [
    {
        'customer_name': 'Rahul Sharma',
        'items': [('Cold Coffee', 2), ('Veg Grilled Sandwich', 1)],
    },
    {
        'customer_name': 'Priya Patel',
        'items': [('Margherita Pizza', 1), ('Crispy French Fries', 1), ('Mango Smoothie', 2)],
    },
    {
        'customer_name': 'Amit Verma',
        'items': [('Hot Cappuccino', 2), ('Chocolate Brownie', 1)],
    },
]


def run_seed():
    for item_data in SAMPLE_FOODS:
        food = FoodItem.objects.filter(name=item_data['name']).first()
        if not food:
            FoodItem.objects.create(**item_data)
        elif not food.image:
            food.image = item_data['image']
            food.save()

    # Add sample customer orders if there are no orders yet
    if Order.objects.count() == 0:
        for order_data in SAMPLE_ORDERS:
            total = Decimal('0.00')
            order_lines = []

            for food_name, qty in order_data['items']:
                food = FoodItem.objects.filter(name=food_name).first()
                if food:
                    subtotal = food.price * qty
                    total += subtotal
                    order_lines.append((food, qty, subtotal))

            if order_lines:
                order = Order.objects.create(
                    customer_name=order_data['customer_name'],
                    total_amount=total,
                )
                for food, qty, subtotal in order_lines:
                    OrderItem.objects.create(
                        order=order,
                        food_item=food,
                        food_name=food.name,
                        quantity=qty,
                        price=food.price,
                        subtotal=subtotal,
                    )

    print('10 food items (with images) and 3 sample orders added successfully!')


if __name__ == '__main__':
    run_seed()
