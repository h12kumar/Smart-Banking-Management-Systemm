def fmt(number):
    """Show 500.0 as '500' and 12.5 as '12.5', without losing large values."""
    text = f"{number:.10f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text
