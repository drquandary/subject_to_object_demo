#!/usr/bin/env python3
"""Test Agent SDK with SHORT system prompt and detailed instructions in user prompt."""

import asyncio
import json
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

async def test_hybrid_approach():
    """Test with short system prompt and detailed instructions in user message."""
    text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

    max_n = 5
    model = "claude-3-5-sonnet-latest"

    # SHORT system prompt to avoid command-line length issues
    short_system_prompt = "You are a JSON extraction system. Return ONLY valid JSON with no explanations or markdown."

    # Detailed instructions in the USER prompt
    user_prompt = f"""TASK: Extract conceptual relationships from text and return as JSON array.

SCHEMA:
[
  {{
    "Context": "<full original passage>",
    "node_1": "<canonical concept>",
    "node_2": "<canonical concept>",
    "edge": "<short relationship label>"
  }}
]

RULES:
- Concepts capture themes, meanings, interpretations, cultural references, or symbolic ideas
- Edge labels are concise verbs like "evokes", "represents", "connects"
- Reuse canonical concept wording (e.g., "memory", "identity")
- Include full passage as Context
- Extract up to {max_n} relationships
- Output ONLY the JSON array - no code fences, no explanations

TEXT:
{text}

Return the JSON array now:"""

    print("Testing hybrid approach...")
    print(f"  - Short system prompt: {len(short_system_prompt)} chars")
    print(f"  - Detailed user prompt: {len(user_prompt)} chars")
    print("  - allowed_tools: []")
    print("  - setting_sources: []")

    options = ClaudeAgentOptions(
        model=model,
        system_prompt=short_system_prompt,
        allowed_tools=[],
        setting_sources=[]
    )

    print("\nCalling Agent SDK...")
    content_text = ""

    try:
        async for message in query(prompt=user_prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        content_text += block.text

        print(f"Received {len(content_text)} characters")

        # Clean and parse JSON
        content_clean = content_text.strip()

        # Remove markdown code fences if present
        if "```" in content_clean:
            start = content_clean.find('[')
            end = content_clean.rfind(']')
            if start != -1 and end != -1:
                content_clean = content_clean[start:end+1]

        # Try to find JSON array
        if not content_clean.startswith('['):
            start = content_clean.find('[')
            if start != -1:
                content_clean = content_clean[start:]

        if ']' in content_clean:
            end = content_clean.rfind(']')
            content_clean = content_clean[:end+1]

        print(f"\nCleaned content preview:")
        print(content_clean[:300])

        data = json.loads(content_clean)
        if isinstance(data, dict):
            data = [data]

        print(f"\n✓ Successfully extracted {len(data)} relationships:")
        for i, rel in enumerate(data, 1):
            print(f"  {i}. {rel.get('node_1')} -> {rel.get('node_2')}")
            print(f"     Edge: {rel.get('edge')}")

        return True

    except Exception as e:
        print(f"\nError: {type(e).__name__}: {str(e)}")
        print(f"\nReceived content:\n{content_text}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    print("=" * 70)
    print("Agent SDK Hybrid Approach Test")
    print("(Short system prompt + detailed user prompt)")
    print("=" * 70 + "\n")

    success = await test_hybrid_approach()

    print("\n" + "=" * 70)
    print("PASSED - Hybrid approach works!" if success else "FAILED")
    print("=" * 70)

    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
