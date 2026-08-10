"""E-commerce mini-store with session-based cart and mock checkout."""

import os

from flask import Flask, render_template, request, redirect, url_for, session

from database import init_db, get_all_products, get_product_by_id


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-fallback-key-change-me")

# Runs on import, so it works both under `python app.py` and under a
# production server like Gunicorn (which never calls app.run()).
init_db()


def get_cart():
    """Return the current session cart, creating one if it doesn't exist.

    The cart is stored as a dict mapping product_id (as a string) to
    the quantity ordered.
    """
    if "cart" not in session:
        session["cart"] = {}
    return session["cart"]


def calculate_cart_total(cart):
    """Calculate line items and total price for the given cart.

    Args:
        cart: Dict mapping product_id (str) to quantity.

    Returns:
        A tuple of (line_items, total) where line_items is a list of
        dicts with product info, quantity, and subtotal.
    """
    line_items = []
    total = 0.0

    for product_id, quantity in cart.items():
        product = get_product_by_id(int(product_id))
        if product is None:
            continue

        subtotal = product["price"] * quantity
        total += subtotal

        line_items.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return line_items, total


@app.route("/")
def index():
    """Display the product catalog."""
    products = get_all_products()
    return render_template("index.html", products=products)


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    """Add one unit of a product to the cart, or increment if present."""
    cart = get_cart()
    product_key = str(product_id)

    cart[product_key] = cart.get(product_key, 0) + 1
    session["cart"] = cart
    session.modified = True

    return redirect(url_for("index"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    """Remove a product entirely from the cart."""
    cart = get_cart()
    product_key = str(product_id)

    if product_key in cart:
        del cart[product_key]
        session["cart"] = cart
        session.modified = True

    return redirect(url_for("view_cart"))


@app.route("/cart")
def view_cart():
    """Display the current cart contents and total."""
    cart = get_cart()
    line_items, total = calculate_cart_total(cart)
    return render_template("cart.html", line_items=line_items, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    """Handle the mock checkout flow."""
    cart = get_cart()
    line_items, total = calculate_cart_total(cart)

    if not line_items:
        return redirect(url_for("index"))

    order_placed = False

    if request.method == "POST":
        # Mock payment processing — in a real app this would call a
        # payment gateway (Stripe, PayPal, etc.) and validate the card.
        customer_name = request.form.get("name", "Customer")
        order_placed = True
        session["cart"] = {}
        session.modified = True

        return render_template(
            "checkout.html",
            order_placed=True,
            customer_name=customer_name,
            total=total,
        )

    return render_template(
        "checkout.html",
        order_placed=order_placed,
        line_items=line_items,
        total=total,
    )


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode)
