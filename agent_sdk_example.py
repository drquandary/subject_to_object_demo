#!/usr/bin/env python3
"""
Example: Using Claude Agent SDK for advanced graph operations.

This demonstrates how to use Agent SDK features like:
- File I/O (saving/loading graphs)
- Bash execution (running analysis scripts)
- Tools integration

The Agent SDK is useful for workflows that need:
- Automated file operations
- Command execution
- Complex multi-step processes
- MCP tool integration
"""

import asyncio
import json
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ToolUseBlock

async def example_save_graph():
    """Example: Use Agent SDK to save a graph with file operations."""

    # Sample graph data
    graph_data = {
        "nodes": [
            {"id": "warm_light", "label": "warm light"},
            {"id": "calm", "label": "calm and focused"},
            {"id": "hope", "label": "hope"}
        ],
        "edges": [
            {"from": "warm_light", "to": "calm", "label": "evokes"},
            {"from": "warm_light", "to": "hope", "label": "inspires"}
        ]
    }

    prompt = f"""Save this graph data to a file called 'my_graph.json':

{json.dumps(graph_data, indent=2)}

Use the Write tool to create the file."""

    print("=" * 70)
    print("Agent SDK Example: Automated File Operations")
    print("=" * 70)

    options = ClaudeAgentOptions(
        model="claude-3-5-sonnet-latest",
        allowed_tools=["Write", "Read"],  # Enable file operations
        setting_sources=[]  # Don't load Claude Code settings
    )

    print("\nAsking Claude Agent to save graph data...")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"Agent: {block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"Tool used: {block.name}")

    print("\n" + "=" * 70)
    print("File operation complete!")
    print("=" * 70)


async def example_batch_analysis():
    """Example: Use Agent SDK to analyze multiple text files."""

    prompt = """I have several text files in the current directory ending in .txt.

For each file:
1. Read the file content
2. Extract the main themes (just list 3-5 key concepts)
3. Save a summary

Use the Glob tool to find .txt files, then Read tool to analyze them."""

    print("\n" + "=" * 70)
    print("Agent SDK Example: Batch File Analysis")
    print("=" * 70)

    options = ClaudeAgentOptions(
        model="claude-3-5-sonnet-latest",
        allowed_tools=["Read", "Write", "Glob"],  # Enable file operations
        setting_sources=[]
    )

    print("\nAsking Claude Agent to analyze text files...")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"Agent: {block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"Tool used: {block.name}")

    print("\n" + "=" * 70)
    print("Batch analysis complete!")
    print("=" * 70)


async def example_graph_metrics():
    """Example: Use Agent SDK with Bash to run custom NetworkX scripts."""

    prompt = """I have a graph stored in 'my_graph.json'.

Create a Python script that:
1. Loads the graph using NetworkX
2. Calculates betweenness centrality
3. Prints the top 3 nodes

Then execute the script using Bash."""

    print("\n" + "=" * 70)
    print("Agent SDK Example: Execute Custom Analysis")
    print("=" * 70)

    options = ClaudeAgentOptions(
        model="claude-3-5-sonnet-latest",
        allowed_tools=["Write", "Read", "Bash"],  # Enable Bash execution
        setting_sources=[]
    )

    print("\nAsking Claude Agent to create and run analysis script...")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"Agent: {block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"Tool used: {block.name}")

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


async def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print("Claude Agent SDK Feature Examples")
    print("=" * 70)
    print("\nThese examples show how the Agent SDK enables:")
    print("  - Automated file operations")
    print("  - Batch processing")
    print("  - Custom script execution")
    print("  - Multi-step workflows")
    print("\n" + "=" * 70)

    # Example 1: Save graph data
    await example_save_graph()

    # Example 2: Batch analysis (commented out - needs .txt files)
    # await example_batch_analysis()

    # Example 3: Custom metrics (commented out - needs graph file)
    # await example_graph_metrics()

    print("\n\nNOTE: Examples 2 and 3 are commented out.")
    print("Uncomment them in agent_sdk_example.py to try them!\n")


if __name__ == "__main__":
    asyncio.run(main())
