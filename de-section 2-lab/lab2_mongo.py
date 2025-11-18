from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient(
    "mongodb+srv://eyorokorumodicksonemmanuel_db_user:d5o49dGV3N4N0ZQY@cluster0.fw0y2b2.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
)

db = client["store_db"]

customers = db["customers"]
orders = db["orders"]

# reset collections
customers.drop()
orders.drop()

# insert customers
customers.insert_many([
    {"_id": 1, "name": "Alice", "email": "alice@email.com"},
    {"_id": 2, "name": "Bob", "email": "bob@email.com"},
])

# insert orders
orders.insert_many([
    {"_id": 1, "customer_id": 1,
     "items": [{"product": "Laptop", "qty": 1, "price": 999.0}]},
    {"_id": 2, "customer_id": 2,
     "items": [{"product": "Mouse", "qty": 2, "price": 25.5}]},
])

print("\nFind one customer:")
print(customers.find_one({"name": "Alice"}))

print("\nOrders for Bob:")
for o in orders.find({"customer_id": 2}):
    print(o)

print("\nAggregate total revenue per customer:")
pipeline = [
    {"$unwind": "$items"},
    {"$group": {
        "_id": "$customer_id",
        "total_spent": {"$sum": {"$multiply": ["$items.qty", "$items.price"]}}
    }}
]

for res in orders.aggregate(pipeline):
    print(res)
