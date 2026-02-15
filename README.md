# The Gadget Hub – SOC Application (Python + Flask + Gradio)

**Module:** CSE5013 – Service Oriented Computing  
**Technology:** Python 3 + Flask + Gradio + SQLite

## Architecture

This project implements a **Service-Oriented Architecture (SOA)** using separate Flask microservices:

```
Gradio UI (:7860) → Order Service (:5001) → Quotation Service (:5002) → 3 Distributors (:5003-5005)
                          ↓                                                  ├── TechWorld
                     SQLite DB                                               ├── ElectroCom
                          ↓                                                  └── Gadget Central
                  Notification Service (:5006)
```

## Quick Start

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Start all services (one command)
```bash
python start_all.py
```

### 3. Open the app
Open **http://localhost:7860** in your browser.

### 4. Run tests
```bash
pytest tests/test_comparison.py -v       # Unit tests (no services needed)
pytest tests/test_integration.py -v      # Integration tests (services must be running)
```

## Services

| Service | Port | Description |
|---|---|---|
| Order Service | 5001 | Main orchestrator – receives orders, coordinates workflow |
| Quotation Service | 5002 | Aggregates quotes from all 3 distributors concurrently |
| TechWorld | 5003 | Cheapest prices, slower delivery |
| ElectroCom | 5004 | Mid-priced, fastest delivery (1-2 days) |
| Gadget Central | 5005 | Highest stock, moderate prices |
| Notification Service | 5006 | Simulates customer email notifications |
| Gradio Client | 7860 | User interface for placing orders |

## Database (SQLite)

Tables: `products`, `orders`, `order_items`, `distributor_inventory`, `notifications`

## Order Flow

1. Customer selects products in Gradio UI
2. Order Service receives order → calls Quotation Service
3. Quotation Service calls all 3 distributors concurrently
4. Order Service compares quotes (Price 50%, Delivery 30%, Availability 20%)
5. Best distributor selected → order placed with them
6. Order saved to SQLite database
7. Notification Service sends confirmation
