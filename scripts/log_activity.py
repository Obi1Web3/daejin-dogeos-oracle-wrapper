import json
import os
import re
from datetime import datetime, timezone
import requests

WALLETS = {
    "Primary": "0x49c6947a73eC61E787138Fa4C40Bf2D6a103992f",
    "Daejin_DogeOS": "0xC5C9680f24a7eC3E013B0918438338e29A67cF20",
}

NETWORKS = {
    "DogeOS_Testnet": "https://dogeos.com",
    "BNB_Smart_Chain": "https://binance.org",
}

def rpc_post(url: str, method: str, params: list):
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()
    if not resp.text.strip():
        raise ValueError("Empty response body from RPC endpoint")
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "Unknown RPC error"))
    return data.get("result")

def fetch_wallet_metrics():
    rows = []
    total_txs = 0
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    for label, addr in WALLETS.items():
        short_addr = f"{addr[:6]}...{addr[-4:]}"
        for net_name, rpc_url in NETWORKS.items():
            try:
                bal_hex = rpc_post(rpc_url, "eth_getBalance", [addr, "latest"])
                tx_hex = rpc_post(rpc_url, "eth_getTransactionCount", [addr, "latest"])
                bal = int(bal_hex, 16) / 1e18 if bal_hex else 0.0
                tx_count = int(tx_hex, 16) if tx_hex else 0
                total_txs += tx_count
                rows.append(
                    f"| {now_utc} | `{label}` (`{short_addr}`) | Nonce: `{tx_count}` | {net_name} (`{bal:.5f}`) | Active |"
                )
            except Exception as exc:
                print(f"Warning [{label} @ {net_name}]: {exc}")
                rows.append(
                    f"| {now_utc} | `{label}` (`{short_addr}`) | N/A | {net_name} | Error |"
                )
    return now_utc, total_txs, rows

def update_readme(now_utc: str, total_txs: int, rows: list):
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    content = content.replace("0x44a5...16E1", "0xC5C9...cF20")
    content = re.sub(
        r"\*\*Last Synced:\*\* .*? \| \*\*Total Tracked Txs:\*\* \d+",
        f"**Last Synced:** {now_utc} | **Total Tracked Txs:** {total_txs}",
        content,
    )

    table_header = "| Timestamp (UTC) | Wallet | Tx Hash / Nonce | To / Network | Status |\n| :--- | :--- | :--- | :--- | :--- |\n"
    new_table = table_header + "\n".join(rows) + "\n"

    if "| Timestamp (UTC) |" in content:
        content = re.sub(
            r"\| Timestamp \(UTC\).*?(?=\n## |\Z)",
            new_table,
            content,
            flags=re.DOTALL,
        )

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)

if __name__ == "__main__":
    ts, total, table_rows = fetch_wallet_metrics()
    update_readme(ts, total, table_rows)
    print(f"[OK] Synced {len(table_rows)} network rows at {ts} (Total Nonces: {total})")
