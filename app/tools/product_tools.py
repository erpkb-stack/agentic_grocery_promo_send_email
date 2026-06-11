"""
Product-related tools for the AI agent.
Each function is callable by Claude via Tool Use.
"""
from datetime import datetime, timedelta
from sqlalchemy import func
from app import db
from app.models import Product, Order


def get_low_stock_products(threshold: int = 20) -> list:
    """Returns products below stock threshold."""
    products = Product.query.filter(
        Product.stock_quantity <= threshold,
        Product.is_active == True
    ).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "stock_quantity": p.stock_quantity,
            "price": float(p.price),
            "threshold": threshold,
        }
        for p in products
    ]


def get_top_selling_products(days: int = 30, limit: int = 10) -> list:
    """Returns best-selling products in the given time window."""
    # Simulated — in production, join with order_items table
    products = Product.query.filter(
        Product.is_active == True,
        Product.stock_quantity > 0
    ).order_by(Product.stock_quantity.asc()).limit(limit).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": float(p.price),
            "stock": p.stock_quantity,
        }
        for p in products
    ]


def get_slow_moving_products(days: int = 45, min_stock: int = 30) -> list:
    """Returns overstocked slow-moving products needing promotion."""
    products = Product.query.filter(
        Product.stock_quantity >= min_stock,
        Product.is_active == True
    ).order_by(Product.stock_quantity.desc()).limit(15).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": float(p.price),
            "cost_price": float(p.cost_price) if p.cost_price else None,
            "stock_quantity": p.stock_quantity,
            "margin_pct": round(
                ((float(p.price) - float(p.cost_price)) / float(p.price)) * 100, 1
            ) if p.cost_price and float(p.price) > 0 else None,
        }
        for p in products
    ]


def get_products_by_category(category: str) -> list:
    """Returns all active products in a given category."""
    products = Product.query.filter(
        Product.category == category,
        Product.is_active == True,
        Product.stock_quantity > 0
    ).all()
    return [p.to_dict() for p in products]


# Tool definitions for Anthropic API
PRODUCT_TOOL_DEFINITIONS = [
    {
        "name": "get_low_stock_products",
        "description": "Returns products with stock below threshold. Use this to decide if an urgent promotion is needed to clear or move inventory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "threshold": {"type": "integer", "description": "Stock level below which a product is considered low stock", "default": 20}
            },
            "required": []
        }
    },
    {
        "name": "get_top_selling_products",
        "description": "Returns the best-selling products in the specified number of past days. Use to spotlight crowd favorites in campaigns.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {"type": "integer", "description": "Number of past days to analyze", "default": 30},
                "limit": {"type": "integer", "description": "Max number of products to return", "default": 10}
            },
            "required": []
        }
    },
    {
        "name": "get_slow_moving_products",
        "description": "Returns overstocked products that are not selling fast. Use to build clearance or bundle promotions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {"type": "integer", "default": 45},
                "min_stock": {"type": "integer", "description": "Minimum stock to qualify as overstocked", "default": 30}
            },
            "required": []
        }
    },
]

TOOL_FUNCTION_MAP = {
    "get_low_stock_products": get_low_stock_products,
    "get_top_selling_products": get_top_selling_products,
    "get_slow_moving_products": get_slow_moving_products,
    "get_products_by_category": get_products_by_category,
}
