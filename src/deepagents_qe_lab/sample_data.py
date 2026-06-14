"""Sample requirements used across the lessons."""

SAMPLE_REQUIREMENT = """
Feature: Express checkout

As a registered customer, I want to pay for items in my cart using a saved card
so that I can complete checkout quickly.

Acceptance criteria:
1. When the customer clicks Pay Now, the system validates the cart, shipping
   address, saved payment method, and promo code before creating an order.
2. If payment succeeds, the system creates an order, reduces inventory, and sends
   an email confirmation within 5 seconds.
3. If payment fails, the system shows a clear error message and allows retry.
4. If inventory changes during checkout, the system reserves available items and
   notifies the customer.
5. The feature must work on web and mobile.
""".strip()

