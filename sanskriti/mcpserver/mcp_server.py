import httpx
import logging
from typing import List, Union, Any, Optional
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-server")

# --- 1. Define TDD-Compliant Return Schemas ---

class ColumnSchema(BaseModel):
    name: str
    dtype: str

class TableResult(BaseModel):
    type: str = "table"
    columns: List[ColumnSchema]
    rows: List[List[Any]]
    row_count: int
    truncated: bool

class ScalarResult(BaseModel):
    type: str = "scalar"
    value: str

# --- 2. Initialize FastMCP Server ---

mcp = FastMCP("Sanskriti Data Agent")
REST_SERVER_URL = "http://localhost:8000/execute"

@mcp.tool()
async def execute_pandas(code: str) -> Union[TableResult, ScalarResult]:
    """
    Executes a pandas syntax query string against Contacts, Events, and Registration data.
    Delegates to the underlying REST Server and returns a structured TableResult or ScalarResult.
    """
    logger.info(f"Delegating query to REST Server: {code}")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                REST_SERVER_URL,
                json={"code": code},
                timeout=30.0
            )
            
            if response.status_code != 200:
                # Return scalar with error info if the REST server fails
                return ScalarResult(type="scalar", value=f"Error: {response.text}")

            data = response.json()
            
            # Polymorphic return based on the 'type' field from REST Server
            if data.get("type") == "table":
                return TableResult(**data)
            else:
                return ScalarResult(**data)
                
        except Exception as exc:
            logger.error(f"MCP Delegation failed: {exc}")
            return ScalarResult(type="scalar", value=f"Connection Error: {str(exc)}")

if __name__ == "__main__":
    mcp.run()