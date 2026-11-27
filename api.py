# SmartAgri REST API.  Run:  python -m uvicorn api:app --reload   (docs at /docs)
from functools import lru_cache
import numpy as np
from fastapi import FastAPI, HTTPException
from src import casestudy, config as C
from src.forecast import run_forecasts
from src.decision import recommend, HORIZONS

app = FastAPI(title="SmartAgri Market Intelligence API", version="1.0",
              description="Real mandi prices, calibrated forecasts and cost-aware selling advice.")

@lru_cache(maxsize=1)
def _S():
    return casestudy.setup()[0]

def _key(crop, market):
    S = _S()
    k = (crop, market)
    if k not in S:
        raise HTTPException(404, f"No data for {crop}/{market}")
    return S[k]

@app.get("/health")
def health():
    return {"status": "ok", "series": len(_S())}

@app.get("/commodities")
def commodities():
    return sorted({c for c, _ in _S()})

@app.get("/prices/{commodity}")
def prices(commodity: str, market: str, days: int = 30):
    s = _key(commodity, market).tail(days)
    return [{"date": str(i.date()), "modal_price": float(r.modal_price)} for i, r in s.iterrows()]

@app.get("/forecast/{crop}/{market}")
def forecast(crop: str, market: str, h: int = 7):
    if h not in HORIZONS:
        raise HTTPException(400, f"h must be one of {list(HORIZONS)}")
    s = _key(crop, market)
    r = run_forecasts(s, h)
    p0, lo, med, hi = r["last"]
    return {"crop": crop, "market": market, "horizon_days": h, "price_today": p0,
            "p10": lo, "median": med, "p90": hi, "interval": "80% conformal"}

@app.get("/recommend")
def advise(crop: str, quantity_qtl: float = 50, risk_aversion: float = 0.5):
    S = _S()
    mk = sorted(m for (c, m) in S if c == crop)
    if not mk:
        raise HTTPException(404, f"No data for {crop}")
    price_now, latest = {}, {}
    for m in mk:
        for h in HORIZONS:
            r = run_forecasts(S[(crop, m)], h)
            price_now[m] = r["last"][0]
            latest[(m, h)] = r["last"][1:]
    rec = recommend(crop, quantity_qtl, mk, price_now, latest, lam=risk_aversion)
    return rec.head(5).round(2).to_dict("records")
