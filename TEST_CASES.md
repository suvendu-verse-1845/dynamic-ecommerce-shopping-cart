# Test Verification Matrix

This document records both the **Automated Unit Tests** and the **Manual Interactive Test Cases** for the Dynamic E-Commerce Cart application.

---

## 1. Automated Unit Tests (`test_cart.py`)

**Execution Command**:
```bash
python -m unittest -v test_cart.py
```
**Execution Date**: 2026-11-13  
**Environment**: Python 3.14 on Windows  
**Total Tests**: 19  
**Result**: 19 Passed, 0 Failed, 0 Errors  

| Test ID | Test Function Name | Focus / Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC-AUTO-01 | `test_01_add_new_product` | Add `P101`, qty `2` to empty cart | Cart length 1; `[{"product_id": "P101", "quantity": 2}]` | Cart contains exact item and quantity | Pass |
| TC-AUTO-02 | `test_02_add_same_product_merges_quantities` | Add `P101` qty `2`, then add `P101` qty `3` | Cart length remains 1; quantity updated to `5` | Single cart item with merged quantity `5` | Pass |
| TC-AUTO-03 | `test_03_add_invalid_product_leaves_cart_unchanged` | Add unknown product ID `P999_NON_EXISTENT` | Raises `ValueError`; cart remains empty | `ValueError` raised; cart length is `0` | Pass |
| TC-AUTO-04 | `test_04_invalid_quantities_do_not_mutate_cart` | Attempt adding quantities: `0`, `-1`, `-5`, `'three'`, `2.5`, `None` | Raises `ValueError` or `TypeError`; cart unaffected | Exceptions raised for all invalid inputs; cart empty | Pass |
| TC-AUTO-05 | `test_05_update_quantity` | Existing item `P101` (qty 2) updated to qty `7` | Item `P101` quantity set to `7` | Quantity updated to `7` | Pass |
| TC-AUTO-06 | `test_06_update_missing_product` | Update quantity for `P101` when cart is empty | Raises `ValueError` stating product not in cart | `ValueError` raised | Pass |
| TC-AUTO-07 | `test_07_remove_existing_product` | Cart with `P101` and `P102`; remove `P101` | Cart length becomes 1; only `P102` remains | `P101` removed cleanly; `P102` remains | Pass |
| TC-AUTO-08 | `test_08_remove_missing_product` | Remove `P102` when only `P101` is in cart | Raises `ValueError`; `P101` preserved | `ValueError` raised; `P101` intact | Pass |
| TC-AUTO-09 | `test_09_empty_cart_totals` | Calculate totals on `[]` | Subtotal `0`, Tax `0`, Grand Total `0`, items `[]` | All monetary amounts are `0` | Pass |
| TC-AUTO-10 | `test_10_correct_line_totals_and_subtotal` | 2 x Notebooks (6000p) + 3 x Pens (1000p) | Line totals 12000p and 3000p; Subtotal = 15000p | Line totals and subtotal match exactly | Pass |
| TC-AUTO-11 | `test_11_correct_tax_and_grand_total` | Subtotal 15000p at 5% tax rate | Tax = 750p (Rs. 7.50); Grand Total = 15750p (Rs. 157.50) | Tax = 750p; Grand Total = 15750p | Pass |
| TC-AUTO-12 | `test_12_half_paise_rounding` | Subtotal 10p, tax rate 5% | Tax = 1 paisa; Grand Total = 11p | Tax = 1 paisa; Grand Total = 11p | Pass |
| TC-AUTO-13 | `test_13_money_formatting` | Paise: `6000`, `1000`, `750`, `5`, `0` | `'Rs. 60.00'`, `'Rs. 10.00'`, `'Rs. 7.50'`, `'Rs. 0.05'`, `'Rs. 0.00'` | Exactly formatted strings | Pass |
| TC-AUTO-14 | `test_14_product_id_normalisation` | Raw inputs: `'  p101  '`, `'p102'`, `'  P103\t\n'` | Normalized to `'P101'`, `'P102'`, `'P103'` | Normalized strings match expected | Pass |
| TC-AUTO-15 | `test_15_successful_receipt_creation_and_content` | Save receipt for 1 x Notebook to temporary directory | File created; includes Receipt ID, product name, Rs. 60.00, and simulation notice | File written and verified in isolated temporary folder | Pass |
| TC-AUTO-16 | `test_16_checkout_cancellation_preserves_cart` | User responds 'n' to checkout confirmation prompt | Returns `False`; cart contents preserved | Returns `False`; cart remains unchanged | Pass |
| TC-AUTO-17 | `test_17_receipt_write_failure_preserves_cart` | User confirms checkout but disk write fails | Returns `False`; cart contents preserved | Error handled; cart items preserved | Pass |
| TC-AUTO-18 | `test_18_successful_checkout_clears_cart_only_after_saving` | User confirms checkout and file write succeeds | Returns `True`; receipt saved; cart is cleared | Receipt created; cart cleared | Pass |
| TC-AUTO-19 | `test_19_no_unintended_modification_of_catalogue` | Execute add, update, remove, and calculation operations | Catalogue dictionary identical before and after | Deepcopy snapshot comparison passes | Pass |

---

## 2. Manual Interactive Console Test Cases

> [!NOTE]
> The table below specifies interactive end-to-end tests for the live terminal menu. In accordance with strict academic guidelines, cases that have not yet been manually stepped through in a live interactive shell are marked as **Not run**.

| Test ID | Scenario / Action | Input Sequence | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC-MAN-01 | View catalogue table | Choose option `1` | Displays formatted table of 10 stationery items with IDs, names, and prices in `Rs. X.YY` format. | Not run | Not run |
| TC-MAN-02 | Add item with lowercase ID and whitespace | Choose `2`, enter `'  p101  '`, quantity `2` | Successfully normalizes ID to `P101`, validates quantity, adds to cart, and prints success message. | Not run | Not run |
| TC-MAN-03 | Add unknown product ID | Choose `2`, enter `X999` | Displays error message: `Product ID 'X999' does not exist in the catalogue.` Returns to menu without altering cart. | Not run | Not run |
| TC-MAN-04 | Add invalid quantity (negative / decimal) | Choose `2`, enter `P101`, enter `-3`, then `2.5`, then `2` | Prompts repeatedly with clear error messages until positive whole number `2` is supplied. | Not run | Not run |
| TC-MAN-05 | Add duplicate item to verify quantity merge | Choose `2`, enter `P101`, qty `3` (after TC-MAN-02) | Cart holds `P101` with merged quantity `5`. No duplicate rows. | Not run | Not run |
| TC-MAN-06 | View empty cart | Run option `3` immediately after launching program | Displays friendly info notice: `Your shopping cart is empty.` No crash or traceback. | Not run | Not run |
| TC-MAN-07 | View cart with items | Run option `3` after adding `2 x P101` and `3 x P102` | Displays table with line items (`Rs. 120.00` and `Rs. 30.00`), Subtotal `Rs. 150.00`, Demo Tax `Rs. 7.50`, Grand Total `Rs. 157.50`. | Not run | Not run |
| TC-MAN-08 | Update quantity of cart item | Choose `4`, enter `P101`, new quantity `4` | Updates `P101` quantity from `5` to `4`. Prints success message. | Not run | Not run |
| TC-MAN-09 | Update quantity with zero | Choose `4`, enter `P101`, enter `0` | Displays message directing user to option 5 (Remove Item). Does not remove item. | Not run | Not run |
| TC-MAN-10 | Remove item from cart | Choose `5`, enter `P101` | Removes `P101` completely from cart. View cart confirms it is gone. | Not run | Not run |
| TC-MAN-11 | Attempt checkout with empty cart | Choose `6` when cart has 0 items | Displays error: `Cannot checkout: Your cart is empty.` | Not run | Not run |
| TC-MAN-12 | Checkout cancellation | Choose `6` with items in cart, enter `n` when prompted | Prints cancellation notice; cart items remain intact. | Not run | Not run |
| TC-MAN-13 | Checkout confirmation | Choose `6` with items in cart, enter `y` when prompted | Saves text receipt file in `receipts/` directory, prints receipt ID, and clears cart. | Not run | Not run |
| TC-MAN-14 | Exit with items in cart | Choose `7` with items in cart | Prompts with warning about unsaved session data. Typing `n` cancels exit; typing `y` exits. | Not run | Not run |
| TC-MAN-15 | Keyboard interrupt (`Ctrl+C`) | Press `Ctrl+C` at any input prompt | Gracefully outputs `Session terminated by user. Goodbye!` and terminates without raw traceback. | Not run | Not run |
