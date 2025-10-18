#!/usr/bin/env python3
"""Test extraction using Anthropic SDK with proxy support."""

import json
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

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

def test_extraction():
    """Test Claude API extraction."""
    text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

    max_n = 5
    model = "claude-3-5-sonnet-latest"

    system_prompt = SYSTEM_INSTRUCTIONS.replace('MAX_RELATIONSHIPS', str(max_n))
    user_prompt = f"""TEXT:
{text}

TASK:
Extract up to {max_n} conceptual relationships following the schema.
Return JSON only. No commentary or code fences.
"""

    print("=" * 70)
    print("Testing Anthropic SDK Extraction")
    print("=" * 70)

    # Check configuration
    base_url = os.getenv('ANTHROPIC_BASE_URL')
    api_key = os.getenv('ANTHROPIC_API_KEY', 'not_set')

    print(f"\nConfiguration:")
    print(f"  Base URL: {base_url or 'default (https://api.anthropic.com)'}")
    print(f"  API Key: {'***' + api_key[-4:] if len(api_key) > 4 else 'set'}")
    print(f"  Model: {model}")
    print(f"  Text length: {len(text)} chars")
    print(f"  Max relationships: {max_n}")

    print("\nInitializing Anthropic client...")
    client_kwargs = {}
    if base_url:
        client_kwargs['base_url'] = base_url
    if api_key != 'not_set':
        client_kwargs['api_key'] = api_key

    client = Anthropic(**client_kwargs)

    print("Calling Claude API...")
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=[{"type": "text", "text": system_prompt}],  # System as list format
        messages=[{"role": "user", "content": user_prompt}]
    )

    # Extract text
    content_text = ""
    for block in response.content:
        if hasattr(block, 'text'):
            content_text += block.text

    print(f"Received {len(content_text)} characters")

    # Parse JSON
    try:
        # Try direct parsing first
        data = json.loads(content_text.strip())
        if isinstance(data, dict):
            data = [data]
    except json.JSONDecodeError:
        # Try to find JSON array
        start = content_text.find("[")
        end = content_text.rfind("]")
        if start != -1 and end != -1:
            data = json.loads(content_text[start:end+1])
            if isinstance(data, dict):
                data = [data]
        else:
            print("\nFailed to parse JSON!")
            print(f"Content:\n{content_text}")
            return False

    print(f"\n SUCCESS! Extracted {len(data)} relationships:")
    print("=" * 70)

    for i, rel in enumerate(data, 1):
        print(f"\n{i}. {rel.get('node_1')} --> {rel.get('node_2')}")
        print(f"   Relationship: {rel.get('edge')}")
        context = rel.get('Context', '')
        if context:
            preview = context[:100] + "..." if len(context) > 100 else context
            print(f"   Context: {preview}")

    print("\n" + "=" * 70)
    print(" TEST PASSED - Anthropic SDK working perfectly!")
    print("=" * 70)

    return True

if __name__ == "__main__":
    try:
        success = test_extraction()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
