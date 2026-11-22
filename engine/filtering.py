"""Shared typed filter values for row and vector execution."""
from datetime import date, datetime
import re
import pandas as pd
from canon.schema import DATES, NUMBERS
from .errors import Abstain


def filter_value(dim, value):
    if isinstance(value, list): return [filter_value(dim,v) for v in value]
    if value is None: return value
    if dim in DATES or dim in ('day','month','week'):
        if not isinstance(value,(date,datetime,str)) or isinstance(value,str) and not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:[ T].*)?',value):
            raise Abstain('Bộ lọc ngày cần ngày ISO', 'invalid_spec')
        try:
            parsed = pd.Timestamp(value)
            return parsed.to_pydatetime() if dim in ('order_ts','ts') else parsed.date()
        except (ValueError,TypeError): raise Abstain('Bộ lọc ngày không hợp lệ','invalid_spec')
    if dim in NUMBERS or dim in ('hour','weekday'):
        try: return float(value)
        except (ValueError,TypeError): raise Abstain('Bộ lọc số không hợp lệ','invalid_spec')
    return value
