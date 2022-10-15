import numpy as np
from scipy.stats import norm

def optimize_inventory(skus, service_level=0.95):
    """Multi-SKU inventory optimization with service-level constraints."""
    z = norm.ppf(service_level)
    results = []
    for sku in skus:
        mu = sku["daily_demand"]; sig = sku.get("demand_std", mu*0.2)
        lt = sku["lead_time"]; cost = sku.get("unit_cost", 10)
        ss = z * sig * np.sqrt(lt)
        rop = mu * lt + ss
        eoq = np.sqrt(2 * mu * 365 * sku.get("order_cost", 50) / (cost * sku.get("hold_pct", 0.25)))
        avg_inv = eoq / 2 + ss
        turns = mu * 365 / max(avg_inv, 1)
        wc = avg_inv * cost
        results.append({
            "sku": sku["name"], "safety_stock": round(ss, 0),
            "reorder_point": round(rop, 0), "eoq": round(eoq, 0),
            "avg_inventory": round(avg_inv, 0), "turns": round(turns, 1),
            "working_capital": round(wc, 0), "service_level": service_level
        })
    total_wc = sum(r["working_capital"] for r in results)
    return {"skus": results, "total_working_capital": round(total_wc, 0)}

if __name__ == "__main__":
    skus = [
        {"name": "SKU-A", "daily_demand": 50, "demand_std": 12, "lead_time": 7, "unit_cost": 25},
        {"name": "SKU-B", "daily_demand": 200, "demand_std": 40, "lead_time": 14, "unit_cost": 5},
        {"name": "SKU-C", "daily_demand": 15, "demand_std": 8, "lead_time": 21, "unit_cost": 100},
    ]
    result = optimize_inventory(skus)
    print(f"Total Working Capital: ${result['total_working_capital']:,}")
    for s in result["skus"]:
        print(f"  {s['sku']}: SS={s['safety_stock']}, ROP={s['reorder_point']}, EOQ={s['eoq']}, Turns={s['turns']}x")
