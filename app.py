from flask import Flask, request
from flask_restful import Resource, Api

app = Flask(__name__)
api = Api(app)

products = []
product_id = 1

def validate_product(data):
    name = data.get("name")
    price = data.get("price")
    in_stock = data.get("in_stock")

    if not name or price is None or in_stock is None:
        return "Fields 'name', 'price', and 'in_stock' are required"

    try:
        price = float(price)
        if price <= 0:
            return "Price must be a number greater than 0"
    except ValueError:
        return "Price must be a valid number"

    if not isinstance(in_stock, bool):
        return "'in_stock' must be true or false"

    return None

class ProductList(Resource):
    def get(self):
        return {"products": products}, 200

    def post(self):
        global product_id
        data = request.get_json(silent=True) or {}

        error = validate_product(data)
        if error:
            return {"error": error}, 400

        product = {
            "id": product_id,
            "name": data["name"],
            "price": float(data["price"]),
            "in_stock": data["in_stock"]
        }
        products.append(product)
        product_id += 1

        return {"message": "Product added successfully", "product": product}, 201

class Product(Resource):
    def get(self, product_id):
        for product in products:
            if product["id"] == product_id:
                return product, 200
        return {"error": "Product not found"}, 404

    def put(self, product_id):
        data = request.get_json(silent=True) or {}
        error = validate_product(data)
        if error:
            return {"error": error}, 400

        for product in products:
            if product["id"] == product_id:
                product["name"] = data["name"]
                product["price"] = float(data["price"])
                product["in_stock"] = data["in_stock"]
                return {"message": "Product updated successfully", "product": product}, 200

        return {"error": "Product not found"}, 404

    def delete(self, product_id):
        for product in products:
            if product["id"] == product_id:
                products.remove(product)
                return {"message": "Product deleted successfully"}, 200
        return {"error": "Product not found"}, 404

api.add_resource(ProductList, "/products")
api.add_resource(Product, "/products/<int:product_id>")

if __name__ == "__main__":
    app.run(debug=True)
