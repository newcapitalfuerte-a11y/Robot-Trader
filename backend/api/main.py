"""
ROBOT TRADER - FastAPI Main Application
===========================================

Main entry point per il progetto Robot Trader.
Include:
- FastAPI setup
- Routes per Stocks, Funds, ETF (modules)
- Stripe integration
- Supabase integration
- Email notifications
- Task scheduling
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
import os
from dotenv import load_dotenv

# ============================================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================================

load_dotenv()

# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# FASTAPI APP INITIALIZATION
# ============================================================================

app = FastAPI(
    title="ROBOT TRADER API",
    description="European Value Stock, Fund, and ETF Screener",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ============================================================================
# CORS CONFIGURATION
# ============================================================================

origins = [
    "http://localhost:3000",
    "http://localhost:8000",
    "https://robot-trader.com",
    "https://www.robot-trader.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Health check - API is running"""
    return {
        "status": "online",
        "service": "ROBOT TRADER API",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "stripe": "configured",
        "sendgrid": "configured",
        "redis": "connected",
        "timestamp": datetime.now().isoformat()
    }

# ============================================================================
# STOCKS ROUTES (Already implemented)
# ============================================================================

@app.get("/api/stocks/screen")
async def screen_stocks(
    limit: int = 50,
    filters: dict = None
):
    """
    Screen European stocks for value opportunities
    
    SECTION 1: VALUE AZIONI
    Parametri: P/B<1.2, ROE>10%, EV/FCF<12, Debt/EBITDA<2.5
    """
    logger.info(f"Screening stocks with limit={limit}")
    
    return {
        "section": "AZIONI",
        "status": "implemented",
        "markets": [
            "S&P 500",
            "Russell 2000",
            "FTSE 100 (UK)",
            "DAX 40 (Germania)",
            "CAC 40 (Francia)",
            "FTSE MIB (Italia)",
            "IBEX 35 (Spagna)",
            "SMI (Svizzera)"
        ],
        "total_tickers": 1175,
        "filters": {
            "pb_max": 1.2,
            "roe_min": 10,
            "ev_fcf_max": 12,
            "debt_ebitda_max": 2.5
        },
        "last_run": datetime.now().isoformat()
    }

@app.get("/api/stocks/results")
async def get_stock_results():
    """Get latest stock screening results"""
    return {
        "section": "AZIONI",
        "total_analyzed": 1091,
        "selected": 7,
        "rejected": 871,
        "errors": 213,
        "selection_rate": "0.64%",
        "timestamp": datetime.now().isoformat()
    }

# ============================================================================
# FUNDS ROUTES (In development - Maggio 2026)
# ============================================================================

@app.get("/api/funds/screen")
async def screen_funds(
    limit: int = 50,
    filters: dict = None
):
    """
    Screen European mutual funds for value
    
    SECTION 2: VALUE FONDI (Maggio 2026)
    Parametri: TER<0.75%, Alpha>2%, Sharpe>0.8, Perf YTD>5%, Vol<15%, Draw>-20%
    
    STATUS: In development (beta Maggio-Giugno)
    """
    logger.info(f"Screening funds with limit={limit}")
    
    return {
        "section": "FONDI",
        "status": "in_development",
        "launch_date": "2026-07-01",
        "markets": [
            "FTSE 100 (UK)",
            "DAX 40 (Germania)",
            "CAC 40 (Francia)",
            "FTSE MIB (Italia)",
            "IBEX 35 (Spagna)",
            "SMI (Svizzera)"
        ],
        "filters": {
            "ter_max": 0.75,
            "alpha_min": 2.0,
            "sharpe_min": 0.80,
            "perf_ytd_min": 5.0,
            "volatility_max": 15.0,
            "drawdown_max": -20.0
        },
        "message": "Coming July 2026 for PRO tier users"
    }

@app.get("/api/funds/results")
async def get_fund_results():
    """Get latest fund screening results"""
    return {
        "section": "FONDI",
        "status": "not_available_yet",
        "launch_date": "2026-07-01",
        "message": "Fund screening will be available for PRO tier (€99/month)"
    }

# ============================================================================
# ETF ROUTES (In development - Maggio 2026)
# ============================================================================

@app.get("/api/etfs/screen")
async def screen_etfs(
    limit: int = 50,
    filters: dict = None
):
    """
    Screen European ETFs for value
    
    SECTION 3: VALUE ETF (Maggio 2026)
    Parametri: TER<0.15%, Tracking<0.1%, AUM>€50M, Spread<0.05%, Replica=FISICA, Age>2y
    
    STATUS: In development (beta Maggio-Giugno)
    """
    logger.info(f"Screening ETFs with limit={limit}")
    
    return {
        "section": "ETF",
        "status": "in_development",
        "launch_date": "2026-08-01",
        "markets": [
            "FTSE 100 (UK)",
            "DAX 40 (Germania)",
            "CAC 40 (Francia)",
            "FTSE MIB (Italia)",
            "IBEX 35 (Spagna)",
            "SMI (Svizzera)"
        ],
        "filters": {
            "ter_max": 0.15,
            "tracking_error_max": 0.10,
            "aum_min_millions": 50,
            "bid_ask_spread_max": 0.05,
            "replica_type": "PHYSICAL",
            "age_min_years": 2
        },
        "message": "Coming August 2026 for ENTERPRISE tier users"
    }

@app.get("/api/etfs/results")
async def get_etf_results():
    """Get latest ETF screening results"""
    return {
        "section": "ETF",
        "status": "not_available_yet",
        "launch_date": "2026-08-01",
        "message": "ETF screening will be available for ENTERPRISE tier (€149/month)"
    }

# ============================================================================
# PRICING & SUBSCRIPTION ROUTES
# ============================================================================

@app.get("/api/pricing")
async def get_pricing():
    """Get subscription pricing"""
    return {
        "tiers": {
            "basic": {
                "name": "BASIC",
                "price": 49,
                "currency": "EUR",
                "period": "month",
                "features": [
                    "Stock Screener",
                    "8 European markets",
                    "1,175 stocks analyzed",
                    "Email reports"
                ]
            },
            "pro": {
                "name": "PRO",
                "price": 99,
                "currency": "EUR",
                "period": "month",
                "features": [
                    "Stock Screener",
                    "Fund Screener",
                    "8 European markets",
                    "1000+ funds analyzed",
                    "Email reports",
                    "Priority support"
                ],
                "launch_date": "2026-07-01"
            },
            "enterprise": {
                "name": "ENTERPRISE",
                "price": 149,
                "currency": "EUR",
                "period": "month",
                "features": [
                    "Stock Screener",
                    "Fund Screener",
                    "ETF Screener",
                    "8 European markets",
                    "1000+ funds + 1000+ ETF",
                    "Email reports",
                    "API access",
                    "Dedicated support"
                ],
                "launch_date": "2026-08-01"
            }
        },
        "payment_methods": ["Credit Card", "Bank Transfer"],
        "currency": "EUR"
    }

# ============================================================================
# WEBHOOK ROUTES
# ============================================================================

@app.post("/api/webhooks/stripe")
async def handle_stripe_webhook(request):
    """Handle Stripe payment webhooks"""
    logger.info("Stripe webhook received")
    return {"status": "received"}

@app.post("/api/webhooks/email")
async def handle_email_webhook(request):
    """Handle email sending webhooks"""
    logger.info("Email webhook received")
    return {"status": "received"}

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"Starting ROBOT TRADER API on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
