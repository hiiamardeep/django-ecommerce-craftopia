from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0  # Return 0 in case of invalid inputs
   
@register.filter
def to(value):
    try:
        # Ensure value is an integer, even if it's a float
        return range(1, int(value) + 1)
    except TypeError:
        # Handle the case where value is not a number or is invalid
        return range(1, 0)
# app/templatetags/custom_filters.py




@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0
