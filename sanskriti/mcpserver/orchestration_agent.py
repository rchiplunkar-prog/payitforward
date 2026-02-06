import os
from fastapi import FastAPI
from pydantic import BaseModel
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp.client.stdio import stdio_client, StdioServerParameters
from strands.models.gemini import GeminiModel  # Import the specific provider

# Ensure the key is present in the environment
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your environment or .env file.")

# 1. Initialize the specific Gemini Model object
# Note: Strands' Gemini provider typically looks for 'GOOGLE_API_KEY' 
# but some versions may require 'GEMINI_API_KEY'.
gemini_model = GeminiModel(
    model_id="gemini-2.5-flash", # or "gemini-2.0-flash"
    client_args={
        "api_key": os.getenv("GOOGLE_API_KEY")
    }
)
app = FastAPI(title="Strands Relational Agent")

# Context Management: Schemas provided in System Prompt
SYSTEM_PROMPT = """
You are a relational data specialist. You analyze data across three tables:
- Contacts: [contact_id, first_name, last_name, email, member_status, is_member, city, state, zip]
- Events: [event_id,event_name,event_type,event_date,event_city,event_state,member_ticket_price,nonmember_ticket_price,volunteer_ticket_price,ec_ticket_price]
- Registrations: [contact_id, event_id, event_ticket_type, num_tickets]
- Event_Ticket_Type is an enumeration with the following valid values: Member, Non-Member, Volunteer, EC, VIP

Following is a mapping of the price of each event_ticket_type in table Events:
column member_ticket_price is the price for event_ticket_type: Member
column nonmember_ticket_price is the price for event_ticket_type: Non-Member
column ec_ticket_price is the price for event_ticket_type: EC
column volunteer_ticket_price is the price for event_ticket_type: Volunteer

Join Rules:
- Contacts joins Registrations on 'contact_id'.
- Events joins Registrations on 'event_id'.

You must translate natural language into Pandas code using DataFrames: 
df_contacts, df_events, df_registrations.
Always call the 'analyze_data' tool to get results.
"""

class UserQuery(BaseModel):
    prompt: str

@app.post("/query")
async def handle_query(query: UserQuery):
    # Setup MCP Client to communicate with our bridge
    mcp_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"]
    )
    
    mcp_client = MCPClient(lambda: stdio_client(mcp_params))

    # Strands uses a 'with' context for MCP lifecycle management
    with mcp_client:
        # Discover tools from the MCP server
        tools = mcp_client.list_tools_sync()
        
        # Initialize the Strands Agent
        agent = Agent(
            # Model identifier for Gemini 1.5 Pro or Flash
            model=gemini_model, 
            tools=tools,
            system_prompt=SYSTEM_PROMPT
        )
        # Run the agent (Strands handles the tool-calling loop automatically)
        result = agent(query.prompt)
        
        return {"response": str(result)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8020)
