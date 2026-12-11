from dataclasses import dataclass
from typing import Any

@dataclass
class RiskConfig:
    capital: float = 5000
    daily_loss_limit: float = 200
    daily_profit_target: float = 200
    risk_per_trade_pct: float = 1.0
    max_entries_per_day: int = 2
    style: str = "balanced"
    max_open_positions: int = 1
    allow_averaging_down: bool = False

def validate_config(raw: dict[str, Any]) -> RiskConfig:
    c = RiskConfig(**raw)
    if c.capital <= 0: raise ValueError("Capital must be positive.")
    if not 0 < c.daily_loss_limit <= c.capital: raise ValueError("Daily loss limit must be positive and no greater than capital.")
    if c.daily_profit_target <= 0: raise ValueError("Daily profit target must be positive.")
    if not 0.1 <= c.risk_per_trade_pct <= 5: raise ValueError("Risk per trade must be 0.1%–5%.")
    if not 1 <= c.max_entries_per_day <= 5: raise ValueError("Maximum entries must be 1–5.")
    if c.style not in {"conservative", "balanced", "aggressive"}: raise ValueError("Invalid trading style.")
    if c.max_open_positions != 1 or c.allow_averaging_down: raise ValueError("One open position maximum; averaging down disabled.")
    return c

def calculate_limits(c: RiskConfig) -> dict:
    return {"risk_budget_per_trade": round(c.capital*c.risk_per_trade_pct/100,2),
            "daily_loss_limit": c.daily_loss_limit, "daily_profit_target": c.daily_profit_target,
            "max_entries_per_day": c.max_entries_per_day, "max_open_positions": 1,
            "averaging_down": "disabled", "style": c.style}

def evaluate_opportunity(c: RiskConfig, market_data: dict | None) -> dict:
    reason = "No verified market-data adapter is connected." if not market_data else (
        "Market data is stale." if market_data.get("stale") else
        "A validated strategy adapter is not enabled.")
    return {"decision":"NO TRADE","reason":reason,"risk":calculate_limits(c)}
