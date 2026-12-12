
from fastmcp import FastMCP


# Create MCP server
mcp = FastMCP("stock-server")


# Supermarket products
STOCK = {
    "milk": {
        "size": "1 litre",
        "qty": 24,
        "price": 280
    },

    "rice": {
        "size": "5 kg",
        "qty": 0,
        "price": 1650
    },

    "eggs": {
        "size": "1 dozen",
        "qty": 40,
        "price": 420
    },

    "cooking oil": {
        "size": "1 litre",
        "qty": 15,
        "price": 610
    },

    "bread": {
        "size": "large loaf",
        "qty": 30,
        "price": 180
    },

    "tea": {
        "size": "500 g",
        "qty": 8,
        "price": 950
    }
}


# Product stock check karne ka tool
@mcp.tool
def check_stock(item: str) -> dict:
    """Check product availability and price."""

    item = item.lower().strip()

    for name, details in STOCK.items():

        if name in item:

            return {
                "item": name,
                "size": details["size"],
                "in_stock": details["qty"] > 0,
                "quantity": details["qty"],
                "price_rs": details["price"]
            }

    # Product na mile to available products show karo
    return {
        "error": "item not found",
        "available_items": list(STOCK.keys())
    }


# Start MCP server
if __name__ == "__main__":
    mcp.run()
