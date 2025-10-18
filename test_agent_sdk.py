#!/usr/bin/env python3
"""Test script for Claude Agent SDK integration."""

import asyncio
import json
import sys
import io

# Fix Windows encoding issues
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

SYSTEM_INSTRUCTIONS = """You analyze free-form text to extract conceptual relationships.
Return only JSON. Use this schema:

[
  {
    "Context": "<full original passage>",
    "node_1": "<canonical concept>",
    "node_2": "<canonical concept>",
    "edge": "<short relationship label>"
  }
]

Guidelines:
- Concepts capture themes, meanings, interpretations, cultural references, or symbolic ideas.
- Edge labels are concise verbs or verb phrases like "evokes", "represents", "connects", "questions".
- Reuse canonical concept wording when possible (e.g., "memory", "identity", "tradition").
- Include the full passage as Context for each object; if the input contains multiple sentences, include them all.
- Provide 1 to N records. N <= MAX_RELATIONSHIPS.
- Ground each relationship in explicit or strongly implied language from the text.
- If no conceptual relationships exist, return a single object with Context populated and node_1, node_2, edge set to null.
- Output only JSON. No commentary, no reasoning.
"""

async def test_agent_sdk():
    """Test basic Claude Agent SDK query."""
    text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

    max_n = 5
    model = "claude-3-5-sonnet-latest"

    prompt = f"""TEXT:
{text}

TASK:
Extract up to {max_n} conceptual relationships following the schema.
Return JSON only. No commentary or code fences.
"""

    system_prompt = SYSTEM_INSTRUCTIONS.replace('MAX_RELATIONSHIPS', str(max_n))

    print("Creating ClaudeAgentOptions...")
    options = ClaudeAgentOptions(
        model=model,
        system_prompt=system_prompt,
        setting_sources=[]  # Don't load filesystem settings
    )
    print(f"✓ Options created with model: {model}")

    print("\nCalling Claude Agent SDK query()...")
    content_text = ""
    message_count = 0

    try:
        async for message in query(prompt=prompt, options=options):
            message_count += 1
            print(f"  Message {message_count}: {type(message).__name__}")

            # Extract text from AssistantMessage
            if isinstance(message, AssistantMessage):
                print(f"    - AssistantMessage with {len(message.content)} content blocks")
                for block in message.content:
                    if isinstance(block, TextBlock):
                        content_text += block.text
                        print(f"    - TextBlock extracted ({len(block.text)} chars)")

    except Exception as e:
        print(f"\n✗ Error during query: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    print(f"\n✓ Received {message_count} messages")
    print(f"✓ Total content: {len(content_text)} characters")

    if not content_text.strip():
        print("\n✗ No content received from Claude!")
        return False

    print("\nParsing JSON response...")
    try:
        data = json.loads(content_text.strip())
        if isinstance(data, dict):
            data = [data]
        print(f"✓ Successfully parsed JSON with {len(data)} relationships")
        print("\nExtracted relationships:")
        for i, rel in enumerate(data, 1):
            print(f"\n  {i}. {rel.get('node_1')} -> {rel.get('node_2')}")
            print(f"     Edge: {rel.get('edge')}")
        return True
    except json.JSONDecodeError as e:
        print(f"\n✗ JSON parsing failed: {str(e)}")
        print(f"Content preview: {content_text[:200]}")
        return False

async def main():
    print("=" * 60)
    print("Claude Agent SDK Integration Test")
    print("=" * 60)

    success = await test_agent_sdk()

    print("\n" + "=" * 60)
    if success:
        print("✓ TEST PASSED - Agent SDK is working correctly!")
    else:
        print("✗ TEST FAILED - Check errors above")
    print("=" * 60)

    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
