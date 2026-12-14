"""
Automated Unit Tests for Dynamic E-Commerce Cart
------------------------------------------------
Tests business logic, calculations, rounding rules, and receipt-saving
behaviour using Python's standard unittest framework.

Run with:
    python -m unittest -v test_main.py

The application module is expected to be named main.py.
"""

import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import (
    PRODUCTS,
    add_item,
    build_receipt,
    calculate_totals,
    checkout,
    format_money,
    normalize_product_id,
    remove_item,
    save_receipt,
    update_quantity,
)


class TestDynamicCart(unittest.TestCase):
    """Test cases covering cart operations and calculation requirements."""

    def setUp(self):
        """Create fresh cart and catalogue data for every test."""
        self.products = copy.deepcopy(PRODUCTS)
        self.cart = []

    # 1. Adding a new product
    def test_01_add_new_product(self):
        add_item(self.cart, self.products, "P101", 2)

        self.assertEqual(len(self.cart), 1)
        self.assertEqual(
            self.cart[0],
            {"product_id": "P101", "quantity": 2},
        )

    # 2. Adding the same product again merges quantities
    def test_02_add_same_product_merges_quantities(self):
        add_item(self.cart, self.products, "P101", 2)
        add_item(self.cart, self.products, "P101", 3)

        self.assertEqual(len(self.cart), 1)
        self.assertEqual(self.cart[0]["quantity"], 5)

    # 3. Adding an invalid product leaves the cart unchanged
    def test_03_add_invalid_product_leaves_cart_unchanged(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, self.products, "P999_NON_EXISTENT", 1)

        self.assertEqual(self.cart, [])

    # 4. Invalid quantities do not mutate the cart
    def test_04_invalid_quantities_do_not_mutate_cart(self):
        invalid_quantities = [0, -1, -5, "three", 2.5, None, True]

        for invalid_qty in invalid_quantities:
            with self.subTest(qty=invalid_qty):
                with self.assertRaises((ValueError, TypeError)):
                    add_item(self.cart, self.products, "P101", invalid_qty)

                self.assertEqual(self.cart, [])

    # 5. Updating quantity
    def test_05_update_quantity(self):
        add_item(self.cart, self.products, "P101", 2)
        update_quantity(self.cart, "P101", 7)

        self.assertEqual(self.cart[0]["quantity"], 7)

    # 6. Updating a missing product
    def test_06_update_missing_product(self):
        with self.assertRaises(ValueError):
            update_quantity(self.cart, "P101", 3)

        self.assertEqual(self.cart, [])

    # 7. Removing an existing product
    def test_07_remove_existing_product(self):
        add_item(self.cart, self.products, "P101", 2)
        add_item(self.cart, self.products, "P102", 1)

        remove_item(self.cart, "P101")

        self.assertEqual(len(self.cart), 1)
        self.assertEqual(self.cart[0]["product_id"], "P102")

    # 8. Removing a missing product
    def test_08_remove_missing_product(self):
        add_item(self.cart, self.products, "P101", 2)

        with self.assertRaises(ValueError):
            remove_item(self.cart, "P102")

        self.assertEqual(len(self.cart), 1)
        self.assertEqual(self.cart[0]["product_id"], "P101")
        self.assertEqual(self.cart[0]["quantity"], 2)

    # 9. Empty-cart totals
    def test_09_empty_cart_totals(self):
        totals = calculate_totals([], self.products)

        self.assertEqual(totals["items"], [])
        self.assertEqual(totals["subtotal_paise"], 0)
        self.assertEqual(totals["tax_paise"], 0)
        self.assertEqual(totals["grand_total_paise"], 0)

    # 10. Correct line totals and subtotal
    def test_10_correct_line_totals_and_subtotal(self):
        # P101: Rs. 60.00 = 6000 paise; 6000 * 2 = 12000 paise.
        # P102: Rs. 10.00 = 1000 paise; 1000 * 3 = 3000 paise.
        add_item(self.cart, self.products, "P101", 2)
        add_item(self.cart, self.products, "P102", 3)

        totals = calculate_totals(self.cart, self.products)

        self.assertEqual(totals["items"][0]["line_total_paise"], 12000)
        self.assertEqual(totals["items"][1]["line_total_paise"], 3000)
        self.assertEqual(totals["subtotal_paise"], 15000)

    # 11. Correct tax and grand total
    def test_11_correct_tax_and_grand_total(self):
        add_item(self.cart, self.products, "P101", 2)
        add_item(self.cart, self.products, "P102", 3)

        totals = calculate_totals(self.cart, self.products, tax_rate=5)

        self.assertEqual(totals["tax_paise"], 750)
        self.assertEqual(totals["grand_total_paise"], 15750)

    # 12. Half-paise rounding
    def test_12_half_paise_rounding(self):
        # 10 paise * 5% = 0.5 paisa, rounded half-up to 1 paisa.
        dummy_catalog = {
            "T1": {"name": "Micro Item", "price_paise": 10}
        }
        dummy_cart = [{"product_id": "T1", "quantity": 1}]

        totals = calculate_totals(dummy_cart, dummy_catalog, tax_rate=5)

        self.assertEqual(totals["subtotal_paise"], 10)
        self.assertEqual(totals["tax_paise"], 1)
        self.assertEqual(totals["grand_total_paise"], 11)

    # 13. Money formatting
    def test_13_money_formatting(self):
        self.assertEqual(format_money(6000), "Rs. 60.00")
        self.assertEqual(format_money(1000), "Rs. 10.00")
        self.assertEqual(format_money(750), "Rs. 7.50")
        self.assertEqual(format_money(5), "Rs. 0.05")
        self.assertEqual(format_money(0), "Rs. 0.00")

    # 14. Product ID normalisation
    def test_14_product_id_normalisation(self):
        self.assertEqual(normalize_product_id("  p101  "), "P101")
        self.assertEqual(normalize_product_id("p102"), "P102")
        self.assertEqual(normalize_product_id("  P103\t\n"), "P103")

    # 15. Successful receipt creation and content
    def test_15_successful_receipt_creation_and_content(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_path = Path(tmp_dir)
            add_item(self.cart, self.products, "P101", 1)
            totals = calculate_totals(self.cart, self.products)

            receipt_id = "REC_TEST_001"
            receipt_text = build_receipt(
                totals,
                receipt_id,
                "2026-11-13 12:00:00",
            )
            saved_path = save_receipt(
                receipt_text,
                receipt_id,
                receipts_dir=temp_path,
            )

            self.assertTrue(saved_path.exists())
            content = saved_path.read_text(encoding="utf-8")
            self.assertIn("REC_TEST_001", content)
            self.assertIn("Rs. 60.00", content)
            self.assertIn("SIMULATION NOTICE", content)

            # Confirm this only if P101 is named "Ruled Notebook" in PRODUCTS.
            if self.products["P101"]["name"] == "Ruled Notebook":
                self.assertIn("Ruled Notebook", content)

    # 16. Checkout cancellation preserves the cart
    @patch("main.read_yes_no", return_value=False)
    def test_16_checkout_cancellation_preserves_cart(self, mock_confirm):
        add_item(self.cart, self.products, "P101", 2)
        initial_cart = copy.deepcopy(self.cart)

        success = checkout(self.cart, self.products)

        self.assertFalse(success)
        self.assertEqual(self.cart, initial_cart)

    # 17. Receipt-write failure preserves the cart
    @patch("main.read_yes_no", return_value=True)
    @patch("main.save_receipt", side_effect=IOError("Simulated disk error"))
    def test_17_receipt_write_failure_preserves_cart(
        self,
        mock_save,
        mock_confirm,
    ):
        add_item(self.cart, self.products, "P101", 2)
        initial_cart = copy.deepcopy(self.cart)

        success = checkout(self.cart, self.products)

        self.assertFalse(success)
        self.assertEqual(self.cart, initial_cart)
        mock_save.assert_called_once()

    # 18. Successful checkout clears the cart after saving the receipt
    @patch("main.read_yes_no", return_value=True)
    def test_18_successful_checkout_clears_cart_only_after_saving(
        self,
        mock_confirm,
    ):
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_path = Path(tmp_dir)
            add_item(self.cart, self.products, "P101", 2)

            success = checkout(
                self.cart,
                self.products,
                receipts_dir=temp_path,
            )

            self.assertTrue(success)
            self.assertEqual(self.cart, [])

            saved_files = list(temp_path.glob("*.txt"))
            self.assertEqual(len(saved_files), 1)

    # 19. No unintended modification of the catalogue
    def test_19_no_unintended_modification_of_catalogue(self):
        catalog_snapshot = copy.deepcopy(self.products)

        add_item(self.cart, self.products, "P101", 2)
        update_quantity(self.cart, "P101", 5)
        remove_item(self.cart, "P101")
        calculate_totals(self.cart, self.products)

        self.assertEqual(self.products, catalog_snapshot)


if __name__ == "__main__":
    unittest.main(verbosity=2)
