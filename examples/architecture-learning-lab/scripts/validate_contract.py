#!/usr/bin/env python3
"""Dependency-free structural validation for Architecture Learning Lab Phase 1."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ERRORS = []

def load_json(relative):
    try:
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        ERRORS.append(f"{relative}: {exc}")
        return {}

def require(condition, message):
    if not condition:
        ERRORS.append(message)

def main():
    api = load_json("contracts/openapi.json")
    scenarios = load_json("contracts/scenarios.json")
    products = load_json("fixtures/products.json")
    order = load_json("fixtures/create-order.valid.json")

    require(api.get("openapi") == "3.1.0", "OpenAPI must declare 3.1.0")
    paths = api.get("paths", {})
    required = ["/health", "/products", "/orders", "/orders/{orderId}",
        "/orders/{orderId}/authorize-payment", "/orders/{orderId}/capture-payment",
        "/orders/{orderId}/cancel", "/reports/sales"]
    for path in required:
        require(path in paths, f"Missing API path: {path}")

    cases = scenarios.get("scenarios", [])
    ids = [case.get("id") for case in cases]
    require(len(cases) >= 10, "At least 10 behavioral scenarios required")
    require(len(ids) == len(set(ids)), "Scenario IDs must be unique")
    for case in cases:
        require(bool(case.get("id") and case.get("given") and case.get("when") and case.get("then")),
            f"Incomplete scenario: {case.get('id')}")

    items = products.get("products", [])
    product_ids = [item.get("id") for item in items]
    require(bool(items), "At least one product fixture required")
    require(len(product_ids) == len(set(product_ids)), "Product IDs must be unique")
    for item in items:
        require(isinstance(item.get("unitPriceMinor"), int) and item["unitPriceMinor"] >= 0,
            f"{item.get('sku')}: price must be integer minor units")
        require(isinstance(item.get("onHand"), int) and isinstance(item.get("reserved"), int),
            f"{item.get('sku')}: inventory quantities must be integers")
        require(0 <= item.get("reserved", -1) <= item.get("onHand", -1),
            f"{item.get('sku')}: invalid inventory quantities")
        require(item.get("currency") == products.get("currency"),
            f"{item.get('sku')}: currency mismatch")

    require(bool(order.get("customerId") and order.get("lines")), "Order fixture needs customerId and lines")
    for line in order.get("lines", []):
        require(line.get("productId") in product_ids, "Order fixture references unknown product")
        require(isinstance(line.get("quantity"), int) and line.get("quantity", 0) > 0,
            "Order quantity must be a positive integer")

    if ERRORS:
        print("Architecture Learning Lab contract validation FAILED:")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print(f"Architecture Learning Lab contract validation PASSED ({len(paths)} API paths, {len(cases)} scenarios, {len(items)} products).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
