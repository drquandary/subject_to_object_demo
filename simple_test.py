#!/usr/bin/env python3
"""Simple test to verify Claude Agent SDK can connect."""

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def simple_test():
    """Test basic connection."""
    print("Testing Claude Agent SDK...")

    try:
        options = ClaudeAgentOptions(
            model="claude-3-5-sonnet-latest"
        )

        content = ""
        async for message in query(
            prompt="Say 'Hello from Claude Agent SDK!' and nothing else.",
            options=options
        ):
            print(f"Received message: {type(message).__name__}")
            if hasattr(message, 'content'):
                for block in message.content:
                    if hasattr(block, 'text'):
                        content += block.text
                        print(f"Text: {block.text}")

        print(f"\nFinal content: {content}")
        return True

    except Exception as e:
        print(f"Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(simple_test())
    exit(0 if success else 1)
