from django.db import models
from django.contrib.auth.models import User  # Use Django's built-in User model
from django.db.models.signals import post_save
from django.dispatch import receiver


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='category/', blank=True, null=True)
    def __str__(self):
        return self.name
    


class Supplier(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    contact_info = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    quantity_in_stock = models.IntegerField(default=0)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products", default=1)
    image = models.ImageField(upload_to='products/', blank=True, null=True)  # Optional image
    is_featured = models.BooleanField(default=False)  # Flag for featured products
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    rating = models.FloatField(default=0, max_length=5)  # Add this field
    purchased_from = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return self.name
    



class Purchase(models.Model):
    product_name = models.CharField(max_length=255)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    quantity_purchased = models.PositiveIntegerField()
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Purchase of {self.quantity_purchased} {self.product.name} from {self.supplier.name}"

    def save(self, *args, **kwargs):
        if self.quantity is None:
            self.quantity = 0  # Default to 0 if None
        super().save(*args, **kwargs)







    
class CancelationReason(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='cancelation_reasons')
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order.id} - {self.reason}"


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    pincode = models.CharField(max_length=6)
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.full_name}, {self.phone}, {self.address} {self.city}, {self.state}, {self.pincode}"


class Order(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    ordered_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)


    

    
    def save(self, *args, **kwargs):
        # Automatically calculate the total price
        self.total_price = self.quantity * self.product.price
        super().save(*args, **kwargs)
    
    def save(self, *args, **kwargs):
        if not self.product_id:  # Use `product_id` to avoid triggering a query
            raise ValueError("Order must have a product.")
        super().save(*args, **kwargs)




    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"
    def __str__(self):
        return f"{self.quantity} of {self.product.name} for {self.user.username}"
    

class OrderItem(models.Model):
    order = models.ForeignKey('Order', related_name='order_items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=False)
    quantity = models.PositiveIntegerField(default=1) 
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.IntegerField() 
    added_at = models.DateTimeField(auto_now_add=True)
    
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)
    quantity = models.PositiveIntegerField(default=1)
    

    def __str__(self):
        return f"{self.user} - {self.product}"




class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    phone_number = models.CharField(max_length=10, blank=True, null=True)
    address = models.TextField(null=True, blank=True)  # Add address field
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    full_name = models.CharField(max_length=511, blank=True)




    def __str__(self):
        return self.user.username
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    



    
    



































