from django.contrib import admin
from .models import Category, Product, Order, OrderItem
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import UserProfile
from .models import Product, Purchase, Supplier


# Register y model

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)
admin.site.register(Category, CategoryAdmin)

# Register Product model
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'created_at', 'purchased_from')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'category__name')
    actions = ['restock_products']

    # Custom action: Restock selected products
    def restock_products(self, request, queryset):
        for product in queryset:
            product.stock += 10  # Example: Add 10 units
            product.save()
        self.message_user(request, "Selected products were restocked successfully!")
    restock_products.short_description = "Restock selected products by 10 units"


class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'product', 'supplier', 'quantity', 'purchase_price')
    search_fields = ('product_name', 'product__name')
    fields = ('product_name', 'product', 'supplier', 'quantity', 'purchase_price')


class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'contact_info')
    search_fields = ('name',)

admin.site.register(Purchase, PurchaseAdmin)
admin.site.register(Supplier, SupplierAdmin)



# Register Order model
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'status', 'ordered_at', 'total_price')
    list_filter = ('status', 'ordered_at')
    search_fields = ('user__username', 'product__name')
    actions = ['mark_as_completed']

    # Custom action: Mark selected orders as completed
    def mark_as_completed(self, request, queryset):
        queryset.update(status='Completed')
        self.message_user(request, "Selected orders were marked as completed!")
    mark_as_completed.short_description = "Mark selected orders as Completed"




class OrderItemInline(admin.TabularInline):  # Use StackedInline for a different layout
    model = OrderItem
    extra = 1  # Number of blank rows for adding new order items
    readonly_fields = ("total_price",)  # Make total_price read-only in admin


class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "date", "total_price")  # Display these fields in the admin list
    inlines = [OrderItemInline]

    def save_model(self, request, obj, form, change):
        """
        Recalculate total price for the order when saving.
        """
        super().save_model(request, obj, form, change)

        # Recalculate total price based on order items
        total_price = sum(item.total_price for item in obj.order_items.all())
        obj.total_price = total_price
        obj.save()



admin.site.register(UserProfile)

