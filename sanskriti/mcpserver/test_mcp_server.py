import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_tests():
    server_params = StdioServerParameters(command="python", args=["mcp_server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Test structured TableResult
            print("\nTesting TableResult Output...")
            
            # List the first row of contacts data frame
            #query = "df_contacts.head(1)"

	    # Number of tickets sold for event_type Samvaad
            #query = "pd.merge(df_events[df_events['event_type'] == 'Samvaad'], df_registrations, on='event_id')['num_tickets'].sum()"
            
            # List of events attended by Amit Sharma
            #query = "df_contacts[(df_contacts['first_name'] == 'Amit') & (df_contacts['last_name'] == 'Sharma')].merge(df_registrations, on='contact_id').merge(df_events, on='event_id')"
            query = """contact_id_amit = df_contacts[(df_contacts['first_name'] == 'Amit') & (df_contacts['last_name'] == 'Sharma')]['contact_id']
event_ids_amit = df_registrations[df_registrations['contact_id'].isin(contact_id_amit)]['event_id']
df_events[df_events['event_id'].isin(event_ids_amit)]['event_name'].unique()"""

            result = await session.call_tool("execute_pandas", arguments={"code": query})
            
            # The result is now a CallToolResult where content[0].text is the JSON string
            # or it might be in the structuredContent field depending on the client.
            print(f"Received Type: {type(result)}")
            print(f"Content: {result.content[0].text}") # type: ignore

if __name__ == "__main__":
    asyncio.run(run_tests())
