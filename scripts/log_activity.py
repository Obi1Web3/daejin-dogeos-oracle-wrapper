import os
import requests
from datetime import datetime, timezone

WALLETS = {
    "0x49c6947a73ec61e787138fa4c40bf2d6a103992f": "Primary (0x49c6...992f)",
    "0x44a5F86d3d7117702dc3161FcdCbDccEEe3816E1": "Creator (0x44a5...16E1)",
}

EXPLORER_API = os.getenv("EXPLORER_API_URL", "https://dogeos.com")

def fetch_all_txs():
    merged_txs = []
    for address, label in WALLETS.items():
        params = {
            "module": "account",
            "action": "txlist",
            "address": address,
            "startblock": 0,
            "endblock": 99999999,
            "sort": "desc",
        }
        try:
            res = requests.get(EXPLORER_API, params=params, timeout=15)
            res.raise_for_status()
            data = res.json()
            results = data.get("result", [])
            if isinstance(results, list):
                for tx in results:
                    tx["_wallet_label"] = label
                    merged_txs.append(tx)
        except Exception as e:
            print(f"Error fetching transactions for {label}: {e}")

    merged_txs.sort(key=lambda x: int(x.get("timeStamp", 0)), reverse=True)
    return merged_txs

def update_readme(txs):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Daejin & DogeOS Multi-Wallet Market Ledger",
        "![DogeOS](https://shields.io) ![TypeScript](https://shields.io) ![Python](https://shields.io)\n",
        "**Builder:** `@Obi1Web3` | **Tracked Wallets:** `0x49c6...992f`, `0x44a5...16E1`  ",
        f"**Last Synced:** `{now}` | **Total Tracked Txs:** `{len(txs)}`\n",
        "| Timestamp (UTC) | Wallet | Tx Hash | To / Contract | Status |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for tx in txs[:40]:
        ts = datetime.fromtimestamp(int(tx.get("timeStamp", 0)), tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        label = tx.get("_wallet_label", "Unknown")
        h = tx.get("hash", "")[:12] + "..."
        to_addr = (tx.get("to") or "Contract Creation")[:14] + "..."
        status = "Success" if tx.get("isError") == "0" else "Failed"
        lines.append(f"| {ts} | `{label}` | `{h}` | `{to_addr}` | {status} |")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    update_readme(fetch_all_txs())
