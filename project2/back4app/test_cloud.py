"""
Тест вызовов Back4app Cloud Code (Parse Functions)
Использование:
    python test_cloud.py --app-id <APP_ID> --master-key <MASTER_KEY> [--order 1] [--courier-index 1]
Если ключи не переданы, будут запрошены интерактивно.
Нужен Master Key.
"""
import argparse
import json
import sys
from typing import Any, Dict

import requests

BASE = "https://parseapi.back4app.com/functions"


def call(func: str, app_id: str, master_key: str, payload: Dict[str, Any]):
    headers = {
        "X-Parse-Application-Id": app_id,
        "Content-Type": "application/json",
    }
    if master_key:
        headers["X-Parse-Master-Key"] = master_key

    url = f"{BASE}/{func}"
    resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=20)
    try:
        data = resp.json()
    except Exception:
        data = {"raw": resp.text}
    return resp.status_code, data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-id", dest="app_id")
    parser.add_argument("--master-key", dest="master_key")
    parser.add_argument("--order", type=int, default=1)
    parser.add_argument("--courier-index", type=int, default=1)
    args = parser.parse_args()

    # Default credentials if not provided
    app_id = args.app_id or 't790mwq7Bz53DeujHaRF4yfWRO0wScyQhZXwbt7b'
    master_key = args.master_key or 'ygLz5OIbAd6IzyeZtqnrVVNREB1sH46ZD400rq24'

    if not master_key:
        print("Нужен Master Key")
        return

    # Updated to match deployed Cloud Code function names
    tests = [
        ("query1_courierOrders", {"courierId": "KfHkUfAeSN"}),
        ("query2_routesLoad", {}),
        ("query3_deliveryPricing", {}),
        ("query4_courierPerformance", {}),
        ("query5_deliveryHistory", {}),
        ("query6_listOrders", {}),
        ("query7_listCouriers", {}),
    ]

    for func, payload in tests:
        code, data = call(func, app_id, master_key, payload)
        results = data.get("result", data)
        if isinstance(results, dict):
            count = 1
        elif isinstance(results, list):
            count = len(results)
        else:
            count = 0
        print(f"\n=== {func} -> HTTP {code}, items: {count}")
        # Показать до 2 элементов
        if isinstance(results, list):
            preview = results[:2]
        else:
            preview = [results]
        print(json.dumps(preview, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
