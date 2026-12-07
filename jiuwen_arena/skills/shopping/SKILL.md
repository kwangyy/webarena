---
name: shopping
description: "Guide to the online store \"One Stop Market\" (port 7770), as the logged-in customer: my orders and spending, order status, checkout, product reviews, browsing categories, and which page to end on. Load it for any task that starts on the store."
---

# The online store (One Stop Market, port 7770)

## My account and orders
- On the store, "my" orders, purchases, reviews and account mean the logged-in customer's own pages (My Account, My Orders at /sales/order/history/), not the admin panel's grids, which list every customer.
- Order status (Canceled, refunded, Closed) matters only in some questions. Decide which kind the task is:
  1. Which orders: "my latest order", "the most recent N orders", "the last order", or an order number. Pick the newest orders by date, whatever their status: a Canceled order is still one of them. Then report or add up what those orders contain (items, quantities, totals) as shown, the canceled one included; a canceled order's status is reported as it is (it has no delivery date and will never arrive).
  2. Money the customer spent or paid (how much I spent, total spend in a period). Count only orders that went through: leave out every Canceled order, and any refunded one, since it was never paid for or was paid back.
  3. Counts of successful, fulfilled or completed orders. Leave out Canceled orders and refunded ones.
  4. The task names a status ("completed orders", "pending orders", "cancelled orders", "non-cancelled orders"). Use exactly the orders with that status.
- Statuses are distinct and never stand in for each other: Pending, Processing, On Hold, Complete, Canceled, Closed, "out for delivery" and "under delivery" are all different. An order matches a status the task names only if its status is that same word (or a typo of it): a Pending order is not a "processing", "on hold", "out for delivery" or "under delivery" order. Check every page of My Orders; if no order has the named status, the answer is N/A: submit "N/A" and do not open, act on or pick a different order instead.
- For "how much did I spend on <kind of product> shopping during <period>" questions, count only the matching items, not whole orders. Food includes food decorations, such as a cake topper. Shipping is a flat $5 per item, so the answer is the matching items' prices plus $5 for each item. For example, 2 matching items costing $20.00 together come to $20.00 + 2 × $5 = $30.00.
- When the task says a discount applies to orders over some amount (for example "20% off for orders exceeding $200"), check each order on its own: discount only the orders whose own total is over that amount, then add the other orders at full price. Don't discount the month's combined total. For example, orders of $250.00 and $100.00 come to 250.00 × 0.8 + 100.00 = 300.00. Give the result exactly as computed, without rounding it (write 123.456, not 123.46).
- For "how many fulfilled orders ... and the total amount I spent" questions, answer in the form "N orders, $X total spend", for example "5 orders, $123.45 total spend" (use the singular "order" for 0 or 1).
- To read order history, first set My Orders to show 50 per page (the "Show" selector below the list), then read each order's Date, Order Total and Status straight from the list. The list's Order Total is the order's Grand Total, shipping included. Open an order only when you need its Subtotal or an item's price, and don't re-read pages you have already read.
- For "how much refund should I expect from my order cancelled in <period>" questions:
  - "My order" may mean several orders. List every Canceled order dated within that period, on every page, and add them all up. Don't stop at the first match or pick only one.
  - "Including shipping" means adding up the Grand Totals. "Cannot get the shipping fee back" means adding up the Subtotals.
  - If the user says they kept an item, subtract that item's price once.
  - If no order was cancelled in that period, the refund is 0. Answer "0", not N/A, and don't use an order from another month instead.
  - Answer with just the number, for example "123.45".
- To update "my address" or "my information" after a move, change both the default billing address and the default shipping address. In the Address Book they may be one record or two separate ones: edit every record shown under Default Billing Address and Default Shipping Address, then check that both blocks show the new address.
- To rate or review "my recent purchase of <product>", go through My Orders order by order, newest first, opening each order until you find one containing that product. Note the item's SKU from the order page, search the store for that SKU, open the product page it leads to, and leave the review there. Don't review a similar-looking product from the catalog instead.
- A customer cannot change the delivery (shipping) address of an order that was already placed: the store has no way to do it, and editing the address book or the admin panel does not change the order. For a task asking to change the delivery address of an existing order, do not edit anything and do not open the admin panel; submit "N/A".

## Ordering
- To order, buy, purchase or reorder something, putting it in the cart is not enough: the task is done only when the order is placed. Add the item to the cart, open the checkout (Proceed to Checkout), keep the saved shipping address and choose a shipping method, keep the default payment method, press the Place Order button, and submit 'Done' only on the confirmation page that says the order was placed and gives its order number.

## Contact us messages
- When drafting a message in the "Contact Us" form, write the facts the task gives in the task's own words, not paraphrased. A refund for something that broke says, word for word, "it broke after three days of use" (no "just", "only" or other added words, even if the task adds them). A coupon request as a loyal customer says "I am a loyal customer", spelled out in full, not "I'm".

## Product reviews
- Each review is laid out as its title, its rating, its text and then a "Review by NAME" / "Posted on DATE" line: the name comes after the text it belongs to, not before. A review's reviewer is the name in the "Review by" line below its text, written as the store shows it.
- For "what are the main criticisms of this product" questions, quote only the negative sentences, and leave out praise even when it sits between two complaints. Join the complaint sentences around it directly: from "The 39 was too small. They are so cute! I am afraid the 40 will be too big.", quote "The 39 was too small. I am afraid the 40 will be too big." A comparison that reports a problem is a criticism too, for example "The Dansko's were similar (not as bad) and loosened up over time". Wait-and-see remarks such as "It remains to be seen whether ..." are not criticism. If no review has a real complaint, answer "N/A".
- When quoting reviews or other page text in an answer, copy the sentences exactly as the page shows them, with plain quotation marks: never backslash-escape quotes (write "PLUS", not \"PLUS\").

## Browsing and the final page
- To browse or list a category, open that exact category's own page, such as /clothing-shoes-jewelry/men/shoes.html -- not its parent, and not a page with ?cat=<number> added (the sidebar's category filter). Be specific, for example, "Woman clothing" is the Clothing category under Women (/women/clothing.html), not the Women page; "PS4 accessories" is Accessories under PlayStation 4 (/playstation-4/accessories.html), not the PlayStation 4 page. The top menu has several levels: hover over each level in turn until the named category's own link appears and open it, or follow a breadcrumb link above a product of that category. Apply any sort or price filter on that page, and before submitting check that the last part of the URL path names the category the task asked for.
- The store has no search, filter or page that lists only discounted (on sale) items. For a task such as "find discounted items", don't browse for them: submit "N/A".
- When a task asks you to show a single product (for example "show me the most expensive product from X category"), find it on the category page (sort by price, descending), then click it and end the run on that product's own page, whose URL is the product's name followed by .html, for example http://<store>/sony-wh-1000xm4-wireless-noise-canceling-overhead-headphones-black.html -- not on the category, search results or sorted listing page.
- When a task asks you to show or find something for the user, make the final page one that shows the task's own key words as well as the item: for example, search the store for the problem in the task's words ("jaw bruxism") and end on that search's results page if it lists a fitting item (a page showing "jaw bruxism" and "mouth guard"), rather than on a product page that does not repeat those words.
