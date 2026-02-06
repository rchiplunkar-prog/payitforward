from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import os

app = FastAPI(title="Sanskriti AI Data REST Server")

# Configuration for data location
DATA_PATH = os.getenv("DATA_PATH", "./data")

# Global data storage
DATA_CONTEXT = {}

@app.on_event("startup")
def load_data():
    """Reads data once during initialization."""
    try:
        DATA_CONTEXT['df_contacts'] = pd.read_csv(f"{DATA_PATH}/contacts.csv")
        DATA_CONTEXT['df_events'] = pd.read_csv(f"{DATA_PATH}/events.csv")
        DATA_CONTEXT['df_registrations'] = pd.read_csv(f"{DATA_PATH}/registrations.csv")

        print(f"Contacts: {DATA_CONTEXT['df_contacts']}")
        
        print(f"Data successfully loaded from {DATA_PATH}")
        
    except Exception as e:
        print(f"Startup Failure: {e}")

class PandasQuery(BaseModel):
    code: str

@app.post("/execute")
async def execute_query(query: PandasQuery):
    """Executes pandas syntax query string against the in-memory dataframes."""
    try:
        # Define the restricted environment for eval
        safe_env = {
            "df_contacts": DATA_CONTEXT['df_contacts'],
            "df_events": DATA_CONTEXT['df_events'],
            "df_registrations": DATA_CONTEXT['df_registrations'],
            "pd": pd
        }
        
        # Execute code string
        result = eval (query.code, {"__builtins__": {}}, safe_env)
        
        # Format as TableResult JSON
        if isinstance(result, (pd.DataFrame, pd.Series)):
            if isinstance(result, pd.Series):
                result = result.to_frame()
                
            return {
                "type": "table",
                "columns": [{"name": col, "dtype": str(result[col].dtype)} for col in result.columns],
                "rows": result.values.tolist(),
                "row_count": len(result),
                "truncated": False
            }
        else:
            return {"type": "scalar", "value": str(result)}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
