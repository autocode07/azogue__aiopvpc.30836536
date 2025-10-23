"""
Simple aio library to download Spanish electricity hourly prices.

* URL for JSON daily files
* Parser for the contents of the JSON files
"""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, Union

from aiopvpc.const import PRICE_PRECISION, REFERENCE_TZ, UTC_TZ, zoneinfo


def extract_pvpc_data(data: Dict[str, Any], key: Optional[str]=None, tz:
    zoneinfo.ZoneInfo=REFERENCE_TZ) ->Union[Dict[datetime, float], Dict[
    datetime, Dict[str, float]]]:
    """Parse the contents of a daily PVPC json file."""
    result = {}
    
    # Extract the PVPC data from the nested structure
    pvpc_data = data.get("PVPC", [])
    
    for hour_data in pvpc_data:
        # Parse the datetime - assuming format like "2023-01-01T00:00:00.000+01:00"
        dt_str = hour_data.get("Dia", "") + "T" + hour_data.get("Hora", "")
        
        # Remove timezone info from string and parse as naive datetime
        if "+" in dt_str:
            dt_str = dt_str.split("+")[0]
        elif dt_str.endswith("Z"):
            dt_str = dt_str[:-1]
            
        # Parse the datetime
        try:
            dt = datetime.fromisoformat(dt_str)
            # Assume the datetime is in UTC and convert to specified timezone
            dt_utc = dt.replace(tzinfo=UTC_TZ)
            dt_local = dt_utc.astimezone(tz)
        except (ValueError, AttributeError):
            continue
            
        # Extract price data
        prices = {}
        for price_key, price_value in hour_data.items():
            if price_key not in ["Dia", "Hora"] and isinstance(price_value, (int, float, str)):
                try:
                    price = float(str(price_value).replace(",", "."))
                    prices[price_key] = round(price, PRICE_PRECISION)
                except (ValueError, TypeError):
                    continue
        
        if prices:
            if key is not None:
                # Return only the specified key
                if key in prices:
                    result[dt_local] = prices[key]
            else:
                # Return all price data
                result[dt_local] = prices
    
    return result
