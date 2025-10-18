#!/usr/bin/env python3
"""Test Agent SDK with strict configuration to prevent conversational behavior."""

import asyncio
import json
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

STRICT_SYSTEM_PROMPT = """You are a JSON extraction system. Your ONLY job is to analyze text and return valid JSON.

CRITICAL RULES:
1. Output ONLY valid JSON - no explanations, no markdown, no commentary
2. Do NOT use any tools
3. Do NOT ask questions or have conversations
4. Do NOT use TodoWrite or planning
5. Follow the extraction schema exactly

EXTRACTION SCHEMA:
[
  {
    "Context": "<full original passage>",
    "node_1": "<canonical concept>",
    "node_2": "<canonical concept>",
    "edge": "<short relationship label>"
  }
]

EXTRACTION GUIDELINES:
- Concepts capture themes, meanings, interpretations, cultural references, or symbolic ideas
- Edge labels are concise verbs or verb phrases like "evokes", "represents", "connects", "questions"
- Reuse canonical concept wording when possible (e.g., "memory", "identity", "tradition")
- Include the full passage as Context for each object
- Provide 1 to MAX_RELATIONSHIPS records
- Ground each relationship in explicit or strongly implied language from the text
- If no conceptual relationships exist, return [{"Context": "<text>", "node_1": null, "node_2": null, "edge": null}]

OUTPUT FORMAT: Return ONLY the JSON array. No code fences, no explanations, just the JSON."""

async def test_strict_extraction():
    """Test with strict Agent SDK configuration."""
    text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

    max_n = 5
    model = "claude-3-5-sonnet-latest"

    system_prompt = STRICT_SYSTEM_PROMPT.replace('MAX_RELATIONSHIPS', str(max_n))

    prompt = f"""TEXT:
{text}

Extract up to {max_n} conceptual relationships following the schema.
Return JSON only."""

    print("Configuring Agent SDK with strict settings...")
    print("  - allowed_tools: [] (no tools)")
    print("  - setting_sources: [] (no Claude Code settings)")
    print("  - Strict system prompt (no conversational behavior)")

    options = ClaudeAgentOptions(
        model=model,
        system_prompt=system_prompt,
        allowed_tools=[],  # Disable ALL tools including TodoWrite
        setting_sources=[],  # Don't load any Claude Code settings
    )

    print("\nCalling Claude Agent SDK...")
    content_text = ""
    message_count = 0

    try:
        async for message in query(prompt=prompt, options=options):
            message_count += 1
            print(f"  Message {message_count}: {type(message).__name__}")

            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        content_text += block.text

    except Exception as e:
        print(f"\n✗ Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    print(f"\n✓ Received {message_count} messages")
    print(f"✓ Content length: {len(content_text)} characters")

    # Show preview
    print(f"\nContent preview (first 200 chars):")
    print(content_text[:200])

    # Try to parse JSON
    try:
        # Clean up potential markdown code fences
        content_clean = content_text.strip()
        if content_clean.startswith("```"):
            lines = content_clean.split('\n')
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            content_clean = '\n'.join(lines).strip()

        # Try to find JSON array
        if not content_clean.startswith('['):
            start = content_clean.find('[')
            if start != -1:
                content_clean = content_clean[start:]
                end = content_clean.rfind(']')
                if end != -1:
                    content_clean = content_clean[:end+1]

        data = json.loads(content_clean)
        if isinstance(data, dict):
            data = [data]

        print(f"\n✓ Successfully parsed JSON with {len(data)} relationships:")
        for i, rel in enumerate(data, 1):
            print(f"\n  {i}. {rel.get('node_1')} -> {rel.get('node_2')}")
            print(f"     Edge: {rel.get('edge')}")

        return True

    except json.JSONDecodeError as e:
        print(f"\n✗ JSON parsing failed: {str(e)}")
        print(f"\nFull content:\n{content_text}")
        return False

async def main():
    print("=" * 70)
    print("Agent SDK Strict Configuration Test")
    print("=" * 70)

    success = await test_strict_extraction()

    print("\n" + "=" * 70)
    if success:
        print("✓ TEST PASSED - Agent SDK configured correctly!")
    else:
        print("✗ TEST FAILED - Agent still has conversational behavior")
    print("=" * 70)

    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
