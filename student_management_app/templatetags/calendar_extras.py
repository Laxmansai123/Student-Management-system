from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Filter to access dictionary values by key in templates
    Usage: {{ my_dict|get_item:key_variable }}
    """
    if not dictionary:
        return None
    
    # Convert key to the correct type if it's a string containing a number
    if isinstance(key, str) and key.isdigit():
        key = int(key)
    
    try:
        return dictionary.get(key)
    except (KeyError, TypeError, AttributeError):
        return None
