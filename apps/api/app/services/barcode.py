def build_barcode(product_type: str, product_name: str, serial_number: str) -> str:
    return f"{product_type}{product_name}{serial_number}"