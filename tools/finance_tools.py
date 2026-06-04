"""金融数据工具 — 美股 (akshare 新浪源) + 基金 + 自选股。"""
import os
import requests
import akshare as ak

# 尝试使用系统代理
PROXY_URL = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy") or None


US_INDICES = {
    "纳斯达克100": ".NDX",
    "标普500": ".INX",
}


def get_us_market() -> dict:
    """获取美股主要指数行情（新浪财经源）。"""
    try:
        result = {}
        for name, symbol in US_INDICES.items():
            df = ak.index_us_stock_sina(symbol)
            if df.empty:
                result[name] = {"error": "无数据"}
                continue
            latest = df.iloc[-1]
            prev_trade = df.iloc[-2] if len(df) > 1 else latest
            price = latest["close"]
            prev_close = prev_trade["close"]
            change_pct = ((price - prev_close) / prev_close * 100) if prev_close else 0
            result[name] = {
                "price": f"{price:.2f}",
                "date": str(latest["date"]),
                "prev_trade_price": f"{prev_close:.2f}",
                "prev_trade_date": str(prev_trade["date"]),
                "change_pct": f"{change_pct:+.2f}%",
            }
        return result
    except Exception as e:
        return {"error": f"美股数据获取失败: {e}"}


def get_funds(codes: list[str] | None = None) -> dict:
    """获取持仓基金净值，最新交易日 + 上一交易日，计算涨跌幅。"""
    import json
    import re
    from memory.user_prefs import prefs
    target = codes or prefs.get("funds")
    if not target:
        return {"message": "未配置基金"}
    headers = {"User-Agent": "Mozilla/5.0", "Referer": "https://fundf10.eastmoney.com/"}
    # 先从天天基金获取基金名称
    fund_names = {}
    for code in target:
        try:
            url = f"https://fundgz.1234567.com.cn/js/{code}.js"
            resp = requests.get(url, headers=headers, timeout=10)
            m = re.search(r"jsonpgz\((.+)\)", resp.text)
            if m:
                d = json.loads(m.group(1))
                if d.get("name"):
                    fund_names[code] = d["name"]
        except Exception:
            pass
    # akshare fallback for names
    missing_names = [c for c in target if c not in fund_names]
    if missing_names:
        try:
            df_all = ak.fund_open_fund_daily_em()
            df_all["基金代码"] = df_all["基金代码"].astype(str)
            for code in missing_names:
                rows = df_all[df_all["基金代码"] == code]
                if not rows.empty:
                    fund_names[code] = str(rows.iloc[-1].get("基金简称", code))
        except Exception:
            pass
    results = {}
    for code in target:
        name = fund_names.get(code, code)
        try:
            url = "https://api.fund.eastmoney.com/f10/lsjz"
            params = {"fundCode": code, "pageIndex": 1, "pageSize": 2}
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            data = resp.json()
            items = data["Data"]["LSJZList"]
            if len(items) >= 2:
                latest, prev_trade = items[0], items[1]
                change = (float(latest["DWJZ"]) - float(prev_trade["DWJZ"])) / float(prev_trade["DWJZ"]) * 100
                results[code] = {
                    "name": name,
                    "nav": latest["DWJZ"],
                    "date": latest["FSRQ"],
                    "prev_trade_nav": prev_trade["DWJZ"],
                    "prev_trade_date": prev_trade["FSRQ"],
                    "change_pct": f"{change:+.2f}%",
                }
            elif len(items) == 1:
                results[code] = {
                    "name": name,
                    "nav": items[0]["DWJZ"],
                    "date": items[0]["FSRQ"],
                }
            else:
                results[code] = {"error": "暂无数据", "name": code}
        except Exception as e:
            results[code] = {"error": str(e), "name": code}
    return results


def get_watchlist(codes: list[str] | None = None) -> dict:
    """获取自选股行情。"""
    if not codes:
        return {"message": "暂无自选股"}
    try:
        df = ak.stock_zh_a_spot_em()
        df["代码"] = df["代码"].astype(str)
        result = {}
        for code in codes:
            row = df[df["代码"] == code]
            if not row.empty:
                r = row.iloc[0]
                result[code] = {
                    "name": str(r.get("名称", "-")),
                    "price": str(r.get("最新价", "-")),
                    "prev_trade_price": str(r.get("昨收", "-")),
                    "change_pct": str(r.get("涨跌幅", "-")) + "%",
                    "link": f"https://stockpage.10jqka.com.cn/{code}/",
                }
            else:
                result[code] = {"error": "未找到"}
        return result
    except Exception as e:
        return {"error": f"自选股获取失败: {e}"}
