from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Purchase, Product

@receiver(post_save, sender=Purchase)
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