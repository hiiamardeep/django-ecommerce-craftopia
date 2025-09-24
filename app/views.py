from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from .models import Product
from .models import Cart
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Address, Order, CancelationReason, OrderItem
from django.contrib.auth import login
from .models import CartItem
from .models import UserProfile
from .forms import UserProfileForm # type: ignore
from .models import Category
from django import forms
import random
from django.http import JsonResponse
from django.db.models import Q

from .forms import AddressForm


def admin_check(user):
    return user.is_staff

# Homepage View (Admin Panel can be called here too)
def home(request):
    return render(request, 'index.html') # home


def order_view(request):
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user)
        
    return render(request, 'orders.html', {'orders' : orders})


# Product List View
def product_list(request):
    query = request.GET.get('q', '').strip()  # Get the search query, remove whitespace.
    products = []
    latest_products = Product.objects.order_by('-created_at')[:4]
    All_products = Product.objects.all()
    if query:
        # Search across multiple fields
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
        no_results = not products.exists()
    else:
        no_results = False

    context = {
        'latest_products': latest_products,
        'All_products': All_products,
        'products': products,
        'query': query,
        'no_results': no_results,

    }
    return render(request, 'product.html', context)


def submit_rating(request, product_id):
    if request.method == 'POST':
        # Get the product by ID
        product = get_object_or_404(Product, id=product_id)
        
        # Get the rating value from the form
        rating_value = request.POST.get('rating')
        
        if rating_value:
            # Cast the rating to an integer
            rating_value = int(rating_value)
            
            # Ensure the rating value is between 1 and 5
            if 1 <= rating_value <= 5:
                product.rating = rating_value
                product.save()
                return redirect('home')

        return redirect('home')  # Or a relevant page if it's not a POST request
            
        

def product_details(request, id):
    product = get_object_or_404(Product, id=id)
    full_stars = int(product.rating)
    empty_stars = 5 - full_stars
    return render(request, 'product_details.html', {'product': product, 'full_stars': full_stars, 'empty_stars': empty_stars,})

from django.db.models.signals import post_save
from django.dispatch import receiver

def update_product_stock(sender, instance, created, **kwargs):
    if created:  # Only update on new purchases
        product, created = Product.objects.get_or_create(
            name=instance.product_name,
            defaults={'quantity_in_stock': instance.quantity, 'price': instance.price_per_unit, 'source': instance.source}
        )
        if not created:  # If the product already exists, update stock and source
            product.quantity_in_stock += instance.quantity
            product.source = instance.source
            product.save()




# Cart Page


def cart_view(request):
    if request.user.is_authenticated:
        cart_items = Cart.objects.filter(user=request.user)  # Fetch items for authenticated users
    else:
        for item in cart_items:
            print(f"Product ID: {item.product.id}")
        # Session-based cart logic for unauthenticated users
        session_cart = request.session.get('cart', {})
        cart_items = []
        for product_id, quantity in session_cart.items():
            product = Product.objects.get(id=product_id)
            cart_items.append({'product': product, 'quantity': quantity})
    
    return render(request, 'cart.html', {'cart_items': cart_items})





    




def add_to_cart(request, product_id):
    if not request.user.is_authenticated:
        messages.error(request, "You need to log in to add items to the cart.")
        return redirect('/account/')
    
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        product_id = request.GET.get('product_id')
        cart_item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product, 
            defaults={'quantity': 1, 'price': product.price},
        )
    
        if not created:
            messages.info(request, f"{product.name} is already in your cart.")
        else:  # If the product is newly added to the cart
            messages.success(request, f"{product.name} has been added to your cart successfully!")
        if product_id:
            return redirect('product_details', id=product_id)
        else:
            return redirect('product')




def remove_from_cart(request, product_id):
    if request.user.is_authenticated:
        cart_item = get_object_or_404(Cart, user=request.user, product_id=product_id)
        cart_item.delete()
    return redirect('cart')

def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        order.delete()
    return redirect('orders')

def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        reason = request.POST.get("reason")
        if reason:

            CancelationReason.objects.create(order=order, reason=reason)
            order.status = 'canceled'
            product = order.product
            product.stock += order.quantity
            product.save()
            order.save()
            return redirect('orders')  # Redirect to the orders page

    return render(request, 'cancel_order.html', {'order': order})


@login_required
def order_confirmation(request, order_id):
    # Retrieve the order and product
    order = get_object_or_404(Order, id=order_id)
    product = order.product  # Assuming 'product' is associated with the order

    # Check if product ID exists
    if product:
        return render(request, 'order_confirmation.html', {'product': product})
    else:
        messages.error(request, "Product not found.")
        return redirect('home')

    



# Account Page (Login and Registration)
def account_page(request):
    if request.method == 'POST':
        # Login Logic
        if 'login' in request.POST:
            username = request.POST['username']
            password = request.POST['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:

                auth_login(request, user)
                return redirect('/')
            else:
                return render(request, 'account.html', {'error': 'Invalid username or password.'})

        # Registration Logic
        elif 'register' in request.POST:
            username = request.POST['username']
            email = request.POST['email']
            password = request.POST['password']

            if User.objects.filter(username=username).exists():
                return render(request, 'account.html', {'error': 'Username already exists.'})

            # Create a new user
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('account') 

    return render(request, 'account.html')


# About Page (Basic information about the site)
def about(request):
    return render(request, 'about.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home') 
        else:
            return render(request, 'account.html', {'error': 'Invalid credentials'})
    return render(request, 'profile.html')

# Logout View
def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect('account') 


def force_logout_on_restart(request):
    if not request.session.session_key:  # If no active session, force logout
        logout(request)
    return redirect("login")

# Admin Panel (Only accessible to logged-in admins)
@login_required
def admin_panel(request):
    return render(request, 'admin_panel.html')



def buy_product(request, product_id, address_id=None):
    if not request.user.is_authenticated:
        messages.error(request, "You need to log in to add items to the cart.")
        return redirect('/account/')
    
    
    
    if request.user.is_authenticated:
        # Fetch the user's address if available
        
        if request.method == "POST":
            # Handle the post logic here
            pass  # Replace with your purchase handling logic
        product = get_object_or_404(Product, id=product_id)
        address_id = request.POST.get('address_id')
        if address_id is None:
        # Fetch the default address for the user
            address = Address.objects.filter(user=request.user).first()
            

        return render(request, "buy.html", {
            "product": product,
            'address': address
        })       
    
@login_required
def profile_view(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        profile = None

    return render(request, 'profile.html', {"is_superuser": request.user.is_superuser,'user_email': request.user.email,'profile': profile})

@login_required
def edit_address(request, address_id):
    # Fetch the address object belonging to the logged-in user
    address = get_object_or_404(Address, id=address_id, user=request.user)
    product_id = request.GET.get('product_id')
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            if product_id:
                return redirect('place_order', product_id=product_id)
            else:
                return redirect('address')
            
    else:
        form = AddressForm(instance=address)

    return render(request, 'edit_address.html', {'form': form, 'address': address})

def add_address(request):
    product_id = request.GET.get('product_id')
    
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)  # Don't save to the database yet
            address.user = request.user  # Set the user field to the logged-in user
            address.save()
            if product_id:
                return redirect('place_order', product_id=product_id)
            else:
                return redirect('address')  # Now save the address
           
    else:
        form = AddressForm()
    return render(request, 'add_address.html', {'form': form})

def address_view(request):
    # Fetch the logged-in user's addresses
    addresses = Address.objects.filter(user=request.user)  # Adjust if `user` is related properly
    return render(request, 'address.html', {'addresses': addresses})

def delete_address(request, id):
    address = get_object_or_404(Address, id=id)
    product_id = request.GET.get('product_id')
    if request.method == 'POST':
        address.delete()
        if product_id:
            return redirect('place_order', product_id=product_id)
        else:
            return redirect('address')

    
    return render(request, 'confirm_delete.html', {'address': address})


@login_required
def edit_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        profile = UserProfile(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'edit_profile.html', {'form': form})



                #CATEGORY

def category_view(request):
    categories = Category.objects.all()
    print(categories)
    return render(request, 'category.html', {'categories': categories})

def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)  # Get the category or show a 404 error
    products = Product.objects.filter(category=category)    # Fetch products in this category
    return render(request, 'category_products.html', {
        'category': category,
        'products': products
    })




@login_required
def place_order(request, product_id):
    if not request.user.is_authenticated:
        messages.error(request, "You need to log in to buy the product.")
        return redirect('/account/')
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        # Get the address_id from the POST data
        address_id = request.POST.get('address')
        if not address_id:
            
            return redirect('place_order', product_id=product.id)

        # Validate that the address_id belongs to the current user
        address = get_object_or_404(Address, id=address_id, user=request.user)

        # Check if there is enough stock
        order_quantity = int(request.POST.get('quantity', 1))
        if product.stock < order_quantity:
            return JsonResponse({'error': 'Not enough stock available'}, status=400)

        # Create the order
        total_price = product.price * order_quantity
        order = Order.objects.create(
            user=request.user,
            product=product,
            address=address,  # Address field added
            quantity=order_quantity,
            total_price=total_price
        )

        # Update product stock
        product.stock -= order_quantity
        product.save()

        messages.success(request, f"Your order for {order.product.name} has been placed successfully!")
        return redirect('order_confirmation', order_id=order.id)

    # Handle GET request to display the page with the form
    addresses = Address.objects.filter(user=request.user)  # Only fetch addresses for the logged-in user
    return render(request, 'place_order.html', {'product': product, 'addresses': addresses})


@login_required
def place_order_all(request):
    user = request.user
    total_price = 0  # ✅ Ensure total_price is initialized at the beginning

    if request.method == "POST":
        print("POST Data:", request.POST)  # Debugging step

        cart_items = Cart.objects.filter(user=user)
        address_id = request.POST.get("address")

        if cart_items.exists():
            total_price = sum(item.product.price * item.quantity for item in cart_items)  # ✅ Calculate total

        if not address_id:
            messages.error(request, "Please select an address.")
            return redirect("place_order_all")

        address = get_object_or_404(Address, id=address_id, user=user)

        if not cart_items.exists():
            messages.error(request, "Your cart is empty.")
            return redirect("cart")  

        orders = []  # Store created orders
        out_of_stock_items = []  # Track out-of-stock products

        for cart_item in cart_items:
            
            # ✅ Get updated quantity from form
            quantity_key = f"quantity_{cart_item.id}"
            selected_quantity = int(request.POST.get(quantity_key, cart_item.quantity))
            
            # ✅ Update cart quantity
            cart_item.quantity = selected_quantity
            cart_item.save()

            product = cart_item.product  
            item_total_price = product.price * selected_quantity  # ✅ Calculate item price

            # ✅ Check stock availability
            if product.stock < selected_quantity:
                out_of_stock_items.append(product.name)
                continue  # Skip this product

            # ✅ Create the order
            order = Order.objects.create(
                user=user,
                address=address,
                product=product,
                quantity=selected_quantity,
                total_price=item_total_price,  # ✅ Use item_total_price
                status="Pending",
            )
            orders.append(order)  

            # ✅ Reduce stock
            product.stock -= selected_quantity
            product.save()
        
        # ✅ If any product is out of stock, show message
        if out_of_stock_items:
            messages.error(request, f"These items are out of stock: {', '.join(out_of_stock_items)}")
            return redirect("place_order_all")

        # ✅ If all orders are successfully placed
        if orders:
            order_ids = [order.id for order in orders]
            messages.success(request, "✅ Order placed successfully!")
            return redirect(f"{reverse('confirm_order_all')}?order_ids={','.join(map(str, order_ids))}")

        return redirect("place_order_all")
    
    # ✅ Handle GET request
    addresses = Address.objects.filter(user=user)
    cart_items = Cart.objects.filter(user=user)

    if cart_items.exists():
        total_price = sum(item.product.price * item.quantity for item in cart_items)  # ✅ Calculate total for GET request

    return render(request, 'place_order_all.html', {'cart_items': cart_items, 'addresses': addresses, "total_price": total_price})






def remove_from_order(request, cart_id):
    try:
        cart_item = Cart.objects.get(id=cart_id, user=request.user)
        cart_item.delete()
        messages.success(request, "Item removed from your cart.")
    except Cart.DoesNotExist:
        messages.error(request, "Cart item not found or already removed.")

    return redirect("place_order_all")



@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_confirmation.html', {'order': order})

@login_required
def confirm_order_all(request):
    order_ids = request.GET.get('order_ids')  # Fetch the order_ids as a comma-separated string
    order_ids = order_ids.split(',') if order_ids else []  # Split the comma-separated string into a list of ids
    
    orders = Order.objects.filter(id__in=order_ids)  # Filter orders based on the provided order_ids
    return render(request, 'confirm_order_all.html', {'orders': orders})



def get_cart_items(request):
    # Ensure this query returns valid Product instances with their IDs
    return Cart.objects.filter(user=request.user).select_related('product')

from datetime import timedelta
from django.utils.timezone import now
def clean_old_orders():
    seven_days_ago = now() - timedelta(days=7)
    Order.objects.filter(order_date__lt=seven_days_ago).delete()






