import pandas as pd
import numpy as np
from logger import get_logger

logger = get_logger(__name__)

def pips_to_price(symbol_info, pips: float) -> float:
    """Convert pips to price difference."""
    return pips * symbol_info.point * 10

def price_to_pips(symbol_info, price_diff: float) -> float:
    """Convert price difference to pips."""
    return price_diff / (symbol_info.point * 10)

def normalize(series: pd.Series) -> pd.Series:
    """Min-max normalize a series."""
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series(0.0, index=series.index)
    return (series - min_val) / (max_val - min_val)

def is_market_open(connector) -> bool:
    """Check if MT5 market is connected and ready."""
    try:
        info = connector.mt5.terminal_info()
        return info is not None and info.connected
    except Exception as e:
        logger.warning(f"Market open check failed: {e}")
        return False
