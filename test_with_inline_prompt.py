#!/usr/bin/env python3
"""Test with inline system instructions in the prompt."""

import asyncio
import json
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

async def test_inline_prompt():
    """Test with system instructions included in the prompt."""
    text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

    max_n = 5
    model = "claude-3-5-sonnet-latest"

    # Include system instructions directly in the prompt
    prompt = f"""You analyze free-form text to extract conceptual relationships.
Return only JSON. Use this schema:

[
  {{
    "Context": "<full original passage>",
    "node_1": "<canonical concept>",
    "node_2": "<canonical concept>",
    "edge": "<short relationship label>"
  }}
]

Guidelines:
- Concepts capture themes, meanings, interpretations, cultural references, or symbolic ideas.
- Edge labels are concise verbs or verb phrases like "evokes", "represents", "connects", "questions".
- Reuse canonical concept wording when possible (e.g., "memory", "identity", "tradition").
- Include the full passage as Context for each object; if the input contains multiple sentences, include them all.
- Provide 1 to N records. N <= {max_n}.
- Ground each relationship in explicit or strongly implied language from the text.
- If no conceptual relationships exist, return a single object with Context populated and node_1, node_2, edge set to null.
- Output only JSON. No commentary, no reasoning.

TEXT:
{text}

TASK:
Extract up to {max_n} conceptual relationships following the schema.
Return JSON only. No commentary or code fences.
"""

    print("Testing with inline system instructions...")
    options = ClaudeAgentOptions(model=model)

    content_text = ""
    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        content_text += block.text

        print(f"Received {len(content_text)} characters")
        print(f"\nContent preview:\n{content_text[:500]}\n")

        # Try to extract JSON if wrapped in markdown
        content_clean = content_text.strip()
        if content_clean.startswith("```"):
            # Remove markdown code fences
            lines = content_clean.split('\n')
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            content_clean = '\n'.join(lines)

        data = json.loads(content_clean.strip())
        if isinstance(data, dict):
            data = [data]

        print(f"\nExtracted {len(data)} relationships:")
        for i, rel in enumerate(data, 1):
            print(f"  {i}. {rel.get('node_1')} -> {rel.get('node_2')}")
            print(f"     Edge: {rel.get('edge')}")

        return True

    except Exception as e:
        print(f"Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_inline_prompt())
    exit(0 if success else 1)
