# Schema Design — SQL vs NoSQL

## Relational SQL Schema (Normalized)

### Customers
- customer_id (PK)
- name
- email (unique)

### Products
- product_id (PK)
- name
- price

### Orders
- order_id (PK)
- customer_id (FK → customers.customer_id)
- order_date

### OrderItems
- order_id (FK → orders.order_id)
- product_id (FK → products.product_id)
- qty
- unit_price


## NoSQL MongoDB Schema (Embedded Documents)

{
  "_id": 101,
  "customer": { "id": 1, "name": "Alice" },
  "order_date": "2024-01-01",
  "items": [
    { "product": "Laptop", "qty": 1, "price": 999.0 },
    { "product": "Mouse", "qty": 1, "price": 25.5 }
  ]
}

## Comparison

### SQL
- Normalized
- Requires joins
- Great for analytics and reporting

### NoSQL
- Embedded
- No joins
- Great for scaling web apps and high-speed reads
