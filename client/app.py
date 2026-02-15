"""
Gradio Client – Interactive UI for The Gadget Hub (Port 7860)
Provides a user-friendly interface to:
  - Select products and quantities
  - Place orders via the Order Service API
  - View order confirmation with distributor comparison results

Demonstrates consuming SOA services from a client application.
"""

import gradio as gr
import requests
import json

ORDER_SERVICE_URL = "http://localhost:5001"

# Available products (matching distributor inventory)
PRODUCTS = {
    "GADG-101 - Wireless Earbuds Pro (£49.99)": "GADG-101",
    "GADG-102 - Bluetooth Speaker X (£79.99)": "GADG-102",
    "GADG-103 - USB-C Hub Adapter (£29.99)": "GADG-103",
    "GADG-104 - Mechanical Keyboard RGB (£149.99)": "GADG-104",
    "GADG-205 - Smart Watch Ultra (£199.99)": "GADG-205",
    "GADG-206 - Fitness Tracker Band (£89.99)": "GADG-206",
    "GADG-301 - Portable Charger 20000mAh (£59.99)": "GADG-301",
}

PRODUCT_NAMES = {
    "GADG-101": "Wireless Earbuds Pro",
    "GADG-102": "Bluetooth Speaker X",
    "GADG-103": "USB-C Hub Adapter",
    "GADG-104": "Mechanical Keyboard RGB",
    "GADG-205": "Smart Watch Ultra",
    "GADG-206": "Fitness Tracker Band",
    "GADG-301": "Portable Charger 20000mAh",
}


def place_order(customer_name, customer_email, product1, qty1, product2, qty2, product3, qty3):
    """
    Places an order by calling the Order Service REST API.
    Called when the user clicks the 'Place Order' button.
    """
    if not customer_name or not customer_email:
        return "❌ Please enter customer name and email.", ""

    # Build items list from selected products
    items = []
    for product_label, qty in [(product1, qty1), (product2, qty2), (product3, qty3)]:
        if product_label and qty and qty > 0:
            product_id = PRODUCTS.get(product_label, "")
            if product_id:
                items.append({
                    "product_id": product_id,
                    "product_name": PRODUCT_NAMES.get(product_id, "Unknown"),
                    "quantity": int(qty),
                })

    if not items:
        return "❌ Please select at least one product.", ""

    # Call the Order Service API
    try:
        response = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json={
                "customer_name": customer_name,
                "customer_email": customer_email,
                "items": items,
            },
            timeout=30,
        )

        if response.status_code == 201:
            data = response.json()

            # Build confirmation message
            confirmation = f"""
## ✅ Order Confirmed!

**Order ID:** {data['order_id']}
**Customer:** {data['customer_name']} ({data['customer_email']})
**Total:** £{data['total_amount']:.2f}
**Selected Distributor:** 🏆 {data['selected_distributor']}
**Estimated Delivery:** {data['estimated_delivery_days']} day(s)
**Status:** {data['status']}

### 📦 Items Ordered:
"""
            for item in data['items']:
                confirmation += f"- {item['product_name']} x{item['quantity']}\n"

            # Build comparison table
            comparison = "## 📊 Distributor Comparison Results\n\n"
            comparison += "| Distributor | Price | Delivery | Availability | Score |\n"
            comparison += "|---|---|---|---|---|\n"

            if "comparison" in data and "all_quotations" in data["comparison"]:
                for q in data["comparison"]["all_quotations"]:
                    is_best = "🏆 " if q["distributor"] == data["selected_distributor"] else ""
                    comparison += (
                        f"| {is_best}{q['distributor']} "
                        f"| £{q['total_price']:.2f} "
                        f"| {q['estimated_delivery_days']} days "
                        f"| {q['available_items']}/{q['total_items']} "
                        f"| **{q['total_score']}** |\n"
                    )

                comparison += f"\n**Selection Reason:** {data['comparison']['selection_reason']}"

            return confirmation, comparison
        else:
            error = response.json().get("error", "Unknown error")
            return f"❌ Order failed: {error}", ""

    except requests.exceptions.ConnectionError:
        return (
            "❌ Cannot connect to Order Service.\n\n"
            "**Make sure all services are running!**\n"
            "Run: `python start_all.py`",
            "",
        )
    except Exception as e:
        return f"❌ Error: {str(e)}", ""


def view_orders():
    """Fetch and display all orders from the Order Service."""
    try:
        response = requests.get(f"{ORDER_SERVICE_URL}/orders", timeout=10)
        if response.status_code == 200:
            orders = response.json()
            if not orders:
                return "No orders found yet. Place your first order!"

            result = "## 📋 Order History\n\n"
            result += "| Order ID | Customer | Distributor | Total | Status | Date |\n"
            result += "|---|---|---|---|---|---|\n"
            for o in orders:
                result += (
                    f"| {o['id']} | {o['customer_name']} | {o.get('selected_distributor', 'N/A')} "
                    f"| £{o.get('total_amount', 0):.2f} | {o['status']} | {o['created_at'][:16]} |\n"
                )
            return result
        else:
            return f"Error: HTTP {response.status_code}"
    except requests.exceptions.ConnectionError:
        return "❌ Cannot connect to Order Service. Make sure all services are running."
    except Exception as e:
        return f"Error: {str(e)}"


# ──────────────────────────────────────────
# Gradio Interface
# ──────────────────────────────────────────
with gr.Blocks(
    title="The Gadget Hub – SOC Demo",
    theme=gr.themes.Soft(primary_hue="purple", secondary_hue="blue"),
) as demo:
    gr.Markdown(
        """
        # 🔌 The Gadget Hub
        ### Service-Oriented e-Commerce Platform
        **CSE5013 – Service Oriented Computing Demo**

        This Gradio client communicates with the Order Service (Flask API on port 5001),
        which orchestrates calls to the Quotation Service, 3 Distributors,
        and Notification Service.
        """
    )

    with gr.Tab("📦 Place Order"):
        with gr.Row():
            with gr.Column():
                customer_name = gr.Textbox(
                    label="Customer Name", value="Jane Doe", placeholder="Enter your name"
                )
                customer_email = gr.Textbox(
                    label="Email", value="jane@example.com", placeholder="Enter email"
                )

            with gr.Column():
                gr.Markdown("### Select Products")
                product1 = gr.Dropdown(
                    choices=list(PRODUCTS.keys()),
                    label="Product 1",
                    value="GADG-101 - Wireless Earbuds Pro (£49.99)",
                )
                qty1 = gr.Number(label="Quantity", value=2, minimum=0, maximum=50)
                product2 = gr.Dropdown(
                    choices=[""] + list(PRODUCTS.keys()),
                    label="Product 2 (optional)",
                    value="GADG-205 - Smart Watch Ultra (£199.99)",
                )
                qty2 = gr.Number(label="Quantity", value=1, minimum=0, maximum=50)
                product3 = gr.Dropdown(
                    choices=[""] + list(PRODUCTS.keys()),
                    label="Product 3 (optional)",
                    value="",
                )
                qty3 = gr.Number(label="Quantity", value=0, minimum=0, maximum=50)

        order_btn = gr.Button("🛒 Place Order & Compare Distributors", variant="primary", size="lg")

        with gr.Row():
            confirmation_output = gr.Markdown(label="Order Confirmation")
            comparison_output = gr.Markdown(label="Distributor Comparison")

        order_btn.click(
            fn=place_order,
            inputs=[customer_name, customer_email, product1, qty1, product2, qty2, product3, qty3],
            outputs=[confirmation_output, comparison_output],
        )

    with gr.Tab("📋 View Orders"):
        refresh_btn = gr.Button("🔄 Refresh Orders", variant="secondary")
        orders_output = gr.Markdown()
        refresh_btn.click(fn=view_orders, outputs=orders_output)

    gr.Markdown(
        """
        ---
        **Architecture:** Gradio Client → Order Service (:5001) → Quotation Service (:5002)
        → Distributors (:5003-5005) + Notification Service (:5006)

        _Built with Python + Flask + Gradio | CSE5013 SOC Assignment_
        """
    )

if __name__ == "__main__":
    print("[GadgetHub Client] Starting Gradio UI on http://localhost:7860 ...")
    demo.launch(server_port=7860, share=False)
