"""Unit tests for the e-commerce mini-store application."""

import os
import tempfile

import pytest

import database
import app as app_module


@pytest.fixture
def client():
    """Create a Flask test client backed by a temporary database."""
    db_fd, db_path = tempfile.mkstemp()

    database.DATABASE_PATH = db_path
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = "test-secret-key"

    database.init_db()

    with app_module.app.test_client() as test_client:
        yield test_client

    os.close(db_fd)
    os.unlink(db_path)


class TestDatabase:
    """Tests for functions in database.py."""

    def test_init_db_seeds_sample_products(self, client):
        products = database.get_all_products()
        assert len(products) == len(database.SAMPLE_PRODUCTS)

    def test_init_db_is_idempotent(self, client):
        database.init_db()
        products = database.get_all_products()
        assert len(products) == len(database.SAMPLE_PRODUCTS)

    def test_get_product_by_id_returns_correct_product(self, client):
        first_product = database.get_all_products()[0]
        fetched = database.get_product_by_id(first_product["id"])

        assert fetched is not None
        assert fetched["name"] == first_product["name"]
        assert fetched["price"] == first_product["price"]

    def test_get_product_by_id_returns_none_for_missing_id(self, client):
        result = database.get_product_by_id(99999)
        assert result is None


class TestCartCalculation:
    """Tests for calculate_cart_total()."""

    def test_empty_cart_has_zero_total(self, client):
        line_items, total = app_module.calculate_cart_total({})
        assert line_items == []
        assert total == 0.0

    def test_single_item_total_matches_price(self, client):
        product = database.get_all_products()[0]
        cart = {str(product["id"]): 1}

        line_items, total = app_module.calculate_cart_total(cart)

        assert len(line_items) == 1
        assert line_items[0]["quantity"] == 1
        assert total == pytest.approx(product["price"])

    def test_multiple_quantity_multiplies_subtotal(self, client):
        product = database.get_all_products()[0]
        cart = {str(product["id"]): 3}

        line_items, total = app_module.calculate_cart_total(cart)

        expected_subtotal = product["price"] * 3
        assert line_items[0]["subtotal"] == pytest.approx(expected_subtotal)
        assert total == pytest.approx(expected_subtotal)

    def test_invalid_product_id_is_skipped(self, client):
        cart = {"99999": 2}
        line_items, total = app_module.calculate_cart_total(cart)

        assert line_items == []
        assert total == 0.0


class TestRoutes:
    """Integration-style tests for Flask routes."""

    def test_index_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_lists_all_products(self, client):
        response = client.get("/")
        page_text = response.get_data(as_text=True)

        for name, _price, _desc in database.SAMPLE_PRODUCTS:
            assert name in page_text

    def test_add_to_cart_redirects_to_index(self, client):
        product = database.get_all_products()[0]
        response = client.post(f"/cart/add/{product['id']}")

        assert response.status_code == 302
        assert response.location.endswith("/")

    def test_add_to_cart_increments_quantity(self, client):
        product = database.get_all_products()[0]

        client.post(f"/cart/add/{product['id']}")
        client.post(f"/cart/add/{product['id']}")

        with client.session_transaction() as session:
            assert session["cart"][str(product["id"])] == 2

    def test_view_cart_shows_added_product(self, client):
        product = database.get_all_products()[0]
        client.post(f"/cart/add/{product['id']}")

        response = client.get("/cart")
        page_text = response.get_data(as_text=True)

        assert product["name"] in page_text

    def test_view_cart_empty_shows_empty_message(self, client):
        response = client.get("/cart")
        page_text = response.get_data(as_text=True)
        assert "Your cart is empty" in page_text

    def test_remove_from_cart_deletes_item(self, client):
        product = database.get_all_products()[0]
        client.post(f"/cart/add/{product['id']}")
        client.post(f"/cart/remove/{product['id']}")

        with client.session_transaction() as session:
            assert str(product["id"]) not in session["cart"]

    def test_checkout_redirects_when_cart_empty(self, client):
        response = client.get("/checkout")
        assert response.status_code == 302
        assert response.location.endswith("/")

    def test_checkout_get_shows_order_summary(self, client):
        product = database.get_all_products()[0]
        client.post(f"/cart/add/{product['id']}")

        response = client.get("/checkout")
        page_text = response.get_data(as_text=True)

        assert product["name"] in page_text
        assert "Place Order" in page_text

    def test_checkout_post_places_order_and_clears_cart(self, client):
        product = database.get_all_products()[0]
        client.post(f"/cart/add/{product['id']}")

        response = client.post("/checkout", data={"name": "Alice"})
        page_text = response.get_data(as_text=True)

        assert "Order Confirmed" in page_text
        assert "Alice" in page_text

        with client.session_transaction() as session:
            assert session["cart"] == {}

    def test_checkout_post_without_prior_cart_redirects(self, client):
        response = client.post("/checkout", data={"name": "Bob"})
        assert response.status_code == 302
