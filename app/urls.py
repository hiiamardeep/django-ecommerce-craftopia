from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path
from . import views 
 # Import your views here

urlpatterns = [
    path('admin/', admin.site.urls),  # Default Django admin
    path('', views.home, name="home"),
    path('products/', views.product_list, name='product'),
    path('account/', views.account_page, name='account'),
    path('about/', views.about, name='about'),
    path('cart/', views.cart_view, name='cart'),  # Cart page URL
    path('logout/', views.logout_view, name='logout'),  # URL for logging out
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('product_details/<int:id>/', views.product_details, name='product_details'), 
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),   
    path('buy/<int:product_id>/', views.buy_product, name='buy_product'),
    path('profile/', views.profile_view, name='profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('category/', views.category_view, name='category'),
    path('edit_address/<int:address_id>/', views.edit_address, name='edit_address'),
    path('address/', views.address_view, name='address'),
    path('place_order/<int:product_id>', views.place_order, name='place_order'),
    path('categories/<int:category_id>/', views.category_products, name='categories'),
    path('orders/', views.order_view, name='orders'),
    path('cancel_order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('delete_order/<int:order_id>/', views.delete_order, name='delete_order'),
    path('add_address/', views.add_address, name='add_address'),
    path('address/delete/<int:id>/', views.delete_address, name='delete_address'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('submit-rating/<int:product_id>/', views.submit_rating, name='submit_rating'),
    path('place-order-all/', views.place_order_all, name='place_order_all'),
    path('confirm-order-all/', views.confirm_order_all, name='confirm_order_all'),

    path("remove-from-order/<int:cart_id>/", views.remove_from_order, name="remove_from_order"),
]
