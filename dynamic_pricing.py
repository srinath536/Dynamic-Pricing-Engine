import csv
import os
import random


unit_cost = 20.0
target_margin = 0.4
ALPHA_EMA = 0.2
MAX_DAILY_CHANGE = 0.03
DATA_FILE = "data.csv"
DAYS = 30
ideal_stock = 130


def base_price(unit_cost, target_margin):
    return unit_cost / (1 - target_margin)


def demand_ratio(current_demand, ema_demand):
    return current_demand / ema_demand if ema_demand > 0 else 1

def supply_ratio(stocks_left, ideal_stock):
    return stocks_left / ideal_stock


def demand_factor(d_ratio, alpha=0.1, min_f=0.95, max_f=1.05):
    raw = 1 + alpha * (d_ratio - 1)
    return max(min_f, min(max_f, raw))

def supply_factor(s_ratio, beta=0.1, min_f=0.95, max_f=1.05):
    raw = 1 + beta * (1 - s_ratio)
    return max(min_f, min(max_f, raw))


def target_price_calc(base_price, d_ratio, s_ratio):
    return round(base_price * demand_factor(d_ratio) * supply_factor(s_ratio), 2)

def apply_daily_limit(yesterday_price, target_price):
    upper = yesterday_price * (1 + MAX_DAILY_CHANGE)
    lower = yesterday_price * (1 - MAX_DAILY_CHANGE)
    return round(min(upper, max(lower, target_price)), 2)


def update_ema(today_demand, yesterday_ema):
    return round(ALPHA_EMA * today_demand + (1 - ALPHA_EMA) * yesterday_ema, 2)


def reset_csv(filename):
    if os.path.exists(filename):
        os.remove(filename)

def append_row(filename, row):
    file_exists = os.path.exists(filename)
    with open(filename, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


if __name__ == "__main__":

    reset_csv(DATA_FILE)

    base = round(base_price(unit_cost, target_margin), 2)

    
    ema_demand = 100
    yesterday_price = base
    stock = ideal_stock

    total_static_revenue = 0
    total_dynamic_revenue = 0

    for day in range(1, DAYS + 1):

        
        current_demand = random.randint(60, 160)

        
        ema_demand = update_ema(current_demand, ema_demand)

        
        d_ratio = demand_ratio(current_demand, ema_demand)
        s_ratio = supply_ratio(stock, ideal_stock)

       
        target_price = target_price_calc(base, d_ratio, s_ratio)
        final_price = apply_daily_limit(yesterday_price, target_price)

        
        static_rev = round(base * current_demand, 2)
        dynamic_rev = round(final_price * current_demand, 2)

        total_static_revenue += static_rev
        total_dynamic_revenue += dynamic_rev

        
        append_row(DATA_FILE, {
            "day": day,
            "demand": current_demand,
            "ema_demand": ema_demand,
            "stock": stock,
            "base_price": base,
            "final_price": final_price,
            "static_revenue": static_rev,
            "dynamic_revenue": dynamic_rev
        })

        
        yesterday_price = final_price
        stock = max(0, stock - current_demand)

    
    revenue_diff = round(total_dynamic_revenue - total_static_revenue, 2)
    revenue_lift_pct = round((revenue_diff / total_static_revenue) * 100, 2)

    
    print(f"Total Static Revenue:   ${total_static_revenue}")
    print(f"Total Dynamic Revenue: ${total_dynamic_revenue}")
    print(f"Revenue Difference:    ${revenue_diff}")
    print(f"Revenue Lift (%):      {revenue_lift_pct}%")
    print(f"the new price is ${final_price}")
