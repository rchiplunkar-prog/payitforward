from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import os
import ast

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
        #result = eval (query.code, {"__builtins__": {}}, safe_env)
        

        # 1. Parse the query into an Abstract Syntax Tree (AST)
        tree = ast.parse(query.code)

        # 2. Separate the last line from the rest of the code
        # If the last line is an expression (e.g., df.unique()), we want its result
        last_node = tree.body[-1]
        if isinstance(last_node, ast.Expr):
            # Extract the expression from the last line
            tree.body.pop()  # Remove it from the main execution block
    
            # Run everything EXCEPT the last line
            exec(compile(tree, filename="<ast>", mode="exec"), {"__builtins__": {}}, safe_env)
    
            # Run the last line using eval() to capture the return value
            result = eval(compile(ast.Expression(last_node.value), filename="<ast>", mode="eval"), {"__builtins__": {}}, safe_env)
        else:
            # If the last line is an assignment or something else, just exec the whole thing
            exec(compile(tree, filename="<ast>", mode="exec"), {"__builtins__": {}}, safe_env)
            result = "Code executed successfully (no return value)."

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
