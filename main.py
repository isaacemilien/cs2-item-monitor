import requests
import time
from urllib.parse import quote

ITEM_NAME   = "★ Hand Wraps | Duct Tape (Field-Tested)"
# 2 = GBP, 1 = USD, 3 = EUR
CURRENCY    = 2
# seconds between checks
POLL_INTERVAL = 30

MARKET_URL = (
    f"https://steamcommunity.com/market/listings/730/{quote(ITEM_NAME)}"
)
API_URL = (
    f"https://steamcommunity.com/market/listings/730/{quote(ITEM_NAME)}/render"
)
PARAMS = {
    "start":    0,
    "count":    10,
    "currency": CURRENCY,
    "format":   "json",
}

CURRENCY_SYMBOLS = {1: "$", 2: "£", 3: "€"}
SYMBOL = CURRENCY_SYMBOLS.get(CURRENCY, "£")

known_ids = set()
first_run = True


def fetch_listings():
    try:
        r = requests.get(API_URL, params=PARAMS, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        print(f"[ERROR] Failed to fetch listings: {e}")
        return None


def check_listings():
    global first_run

    data = fetch_listings()
    if not data:
        return

    listings = data.get("listinginfo", {})

    if first_run:
        known_ids.update(listings.keys())
        print(f"[INFO] Monitoring '{ITEM_NAME}' — {len(known_ids)} existing listing(s) seeded.")
        first_run = False
        return

    for lid, info in listings.items():
        if lid not in known_ids:
            price = info.get("converted_price", 0) / 100
            fee   = info.get("converted_fee",   0) / 100
            total = price + fee

            print(
                f"[NEW LISTING]\n"
                f"  ID:          {lid}\n"
                f"  Buyer pays:  {SYMBOL}{total:.2f}\n"
                f"  Before fee:  {SYMBOL}{price:.2f}\n"
                f"  Market page: {MARKET_URL}\n"
            )

    known_ids.update(listings.keys())


if __name__ == "__main__":
    print(f"[INFO] Starting monitor. Polling every {POLL_INTERVAL}s.")
    while True:
        check_listings()
        time.sleep(POLL_INTERVAL)

