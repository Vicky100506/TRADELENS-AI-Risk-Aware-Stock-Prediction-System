"""
Stock Universe Definition
Used for generalized model training
"""

# ==========================================================
# S&P 100 Style Universe
# ==========================================================

SP100_TICKERS = [
    "AAPL","MSFT","GOOGL","AMZN","META","NVDA","TSLA","BRK-B","JPM","V",
    "UNH","HD","PG","XOM","LLY","ABBV","AVGO","COST","KO","PEP",
    "MRK","WMT","CSCO","ACN","MCD","CRM","ADBE","NFLX","INTC","AMD",
    "ORCL","T","VZ","CMCSA","DIS","PFE","BAC","NKE","ABT","TXN",
    "QCOM","NEE","DHR","PM","LIN","UPS","RTX","HON","LOW","IBM",
    "GS","MS","CAT","BA","GE","SPGI","PLD","BKNG","DE","NOW",
    "BLK","AMAT","MDT","GILD","LMT","ISRG","SYK","CVX","C","AXP",
    "CB","TMO","SCHW","MMC","VRTX","ZTS","MO","INTU","CI","DUK",
    "SO","USB","PNC","BDX","EL","EW","ADI","APD","CL","FIS",
    "FISV","GM","ITW","HUM","ICE","CSX","NSC","AON","SHW"
]


# ==========================================================
# Helper
# ==========================================================

def get_stock_universe():
    """
    Returns list of tickers used for training
    """
    return SP100_TICKERS