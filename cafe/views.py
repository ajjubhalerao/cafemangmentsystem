from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .models import FoodItem, Order, OrderItem


def login_view(request):
    # If admin is already logged in, send them straight to the dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    error_message = ''

    # When the user submits the login form (POST request)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Check if username and password match a user in MySQL
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            error_message = 'Invalid username or password.'

    return render(request, 'cafe/login.html', {'error_message': error_message})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    total_items = FoodItem.objects.count()
    total_orders = Order.objects.count()
    total_revenue = Order.objects.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    recent_orders = Order.objects.prefetch_related('items').order_by('-order_id')[:5]

    return render(request, 'cafe/dashboard.html', {
        'total_items': total_items,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    })


@login_required
def menu_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category = request.POST.get('category', '').strip()
        price = request.POST.get('price', '').strip()
        description = request.POST.get('description', '').strip()
        image = request.FILES.get('image')

        if not name or not category or not price:
            messages.error(request, 'Please fill in Food Name, Category, and Price.')
            return redirect('menu')

        try:
            price_value = Decimal(price)
            if price_value < 0:
                raise InvalidOperation
        except InvalidOperation:
            messages.error(request, 'Please enter a valid price.')
            return redirect('menu')

        FoodItem.objects.create(
            name=name,
            category=category,
            price=price_value,
            description=description,
            image=image,
        )
        messages.success(request, f'"{name}" added to the menu!')
        return redirect('menu')

    food_items = FoodItem.objects.all().order_by('food_id')
    return render(request, 'cafe/menu.html', {'food_items': food_items})


@login_required
def delete_food_view(request, food_id):
    if request.method == 'POST':
        food_item = get_object_or_404(FoodItem, food_id=food_id)
        food_name = food_item.name
        food_item.delete()
        messages.success(request, f'"{food_name}" deleted from the menu.')
    return redirect('menu')


@login_required
def place_order_view(request):
    food_items = FoodItem.objects.all().order_by('food_id')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()

        if not customer_name:
            messages.error(request, 'Please enter the customer name.')
            return redirect('place_order')

        selected_items = []
        total_amount = Decimal('0.00')

        for item in food_items:
            raw_qty = request.POST.get(f'qty_{item.food_id}', '0').strip()
            try:
                qty = int(raw_qty) if raw_qty else 0
            except ValueError:
                qty = 0

            if qty > 0:
                subtotal = item.price * qty
                total_amount += subtotal
                selected_items.append({
                    'food_item': item,
                    'quantity': qty,
                    'subtotal': subtotal,
                })

        if not selected_items:
            messages.error(request, 'Please select a quantity greater than 0 for at least one item.')
            return redirect('place_order')

        order = Order.objects.create(
            customer_name=customer_name,
            total_amount=total_amount,
        )

        for entry in selected_items:
            OrderItem.objects.create(
                order=order,
                food_item=entry['food_item'],
                food_name=entry['food_item'].name,
                quantity=entry['quantity'],
                price=entry['food_item'].price,
                subtotal=entry['subtotal'],
            )

        messages.success(
            request,
            f'Order #{order.order_id} placed for {customer_name}! Total Bill: ₹{total_amount}',
        )
        return redirect('bill', order_id=order.order_id)

    orders = Order.objects.prefetch_related('items').order_by('-order_id')
    return render(request, 'cafe/order.html', {
        'food_items': food_items,
        'orders': orders,
    })


@login_required
def bill_view(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        order_id=order_id,
    )
    return render(request, 'cafe/bill.html', {'order': order})
