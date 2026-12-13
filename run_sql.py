import sqlite3
import pandas as pd
from src.analytics import load
with sqlite3.connect(':memory:') as c:
    load('data/raw/Atlantic_Spain.csv').to_sql('chart',c,index=False)
    for q in open('analysis.sql').read().split(';'):
        if q.strip(): print(pd.read_sql_query(q,c).to_string(index=False))
