from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio

async def main():

    client = MultiServerMCPClient(
        {
            "expense": {
                "transport": "streamable_http",
                "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
            }
        }
    )

    tools = await client.get_tools()

    print("\nTOOLS:\n")

    for tool in tools:
        print(tool)
        print("NAME =", tool.name)
        print("DESCRIPTION =", tool.description)
        print("-" * 50)

asyncio.run(main())