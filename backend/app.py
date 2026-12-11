import json, os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .risk_engine import RiskConfig, validate_config, calculate_limits, evaluate_opportunity

ROOT=Path(__file__).resolve().parent.parent
DATA=Path(os.getenv("DATA_DIR",str(ROOT/"data")))
CONFIG=DATA/"risk_config.json"
DEFAULT=RiskConfig()
MODE_FILE=DATA/"execution_mode.json"
VALID_MODES={"paper","manual","auto"}
def load_mode():
    try:
        mode=json.loads(MODE_FILE.read_text()).get("mode","paper")
        return mode if mode in VALID_MODES else "paper"
    except Exception:
        return "paper"

def load_config():
    if CONFIG.exists():
        try: return validate_config(json.loads(CONFIG.read_text()))
        except Exception: pass
    return DEFAULT
def save_config(c):
    DATA.mkdir(parents=True,exist_ok=True)
    CONFIG.write_text(json.dumps(c.__dict__,indent=2))

app=FastAPI(title="Groww Trading Intelligence",version="2.0.0")
app.mount("/static",StaticFiles(directory=str(ROOT/"web")),name="static")
class ConfigInput(BaseModel):
    capital: float=Field(5000,gt=0)
    daily_loss_limit: float=Field(200,gt=0)
    daily_profit_target: float=Field(200,gt=0)
    risk_per_trade_pct: float=Field(1,ge=.1,le=5)
    max_entries_per_day: int=Field(2,ge=1,le=5)
    style: str="balanced"
    max_open_positions: int=1
    allow_averaging_down: bool=False

@app.get("/",response_class=HTMLResponse)
def home(): return (ROOT/"web"/"index.html").read_text()
@app.get("/api/health")
def health(): return {"status":"ok","version":app.version,"execution_mode":"paper"}
@app.get("/api/config")
def get_config():
    c=load_config()
    return {**c.__dict__,"calculated":calculate_limits(c)}
@app.put("/api/config")
def put_config(payload:ConfigInput):
    try:
        c=validate_config(payload.model_dump()); save_config(c)
        return {**c.__dict__,"calculated":calculate_limits(c)}
    except ValueError as e: raise HTTPException(status_code=422,detail=str(e))
class ModeInput(BaseModel):
    mode: str

@app.get("/api/execution-mode")
def get_execution_mode():
    return {"mode":load_mode(),"execution_available":False,"note":"Mode selection is a preference only; live order execution is not implemented."}

@app.put("/api/execution-mode")
def set_execution_mode(payload:ModeInput):
    mode=payload.mode.lower()
    if mode not in VALID_MODES:
        raise HTTPException(status_code=422,detail="Mode must be paper, manual or auto.")
    DATA.mkdir(parents=True,exist_ok=True)
    MODE_FILE.write_text(json.dumps({"mode":mode},indent=2))
    return {"mode":mode,"execution_available":False,"note":"Selection saved. No live orders can be placed in this build."}

@app.get("/api/market/status")
def market_status():
    configured = bool(os.getenv("GROWW_ACCESS_TOKEN"))
    return {
        "provider": "Groww",
        "configured": configured,
        "connected": False,
        "message": "Credentials are configured but live authentication has not yet been verified." if configured else "Groww access token is not configured on this server."
    }

@app.get("/api/opportunities")
def opportunities():
    c=load_config()
    return {"status":"NO TRADE","message":"No verified market-data adapter is connected. No signals or contracts are fabricated.","risk":calculate_limits(c),"items":[]}
@app.get("/api/strategy-preview")
def strategy_preview(): return evaluate_opportunity(load_config(),None)
