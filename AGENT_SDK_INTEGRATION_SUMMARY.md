# Agent SDK Integration Summary

## What We Accomplished

Your knowledge graph application is now configured with a **hybrid architecture** that uses:

1. **Anthropic SDK** for reliable JSON extraction
2. **Claude Agent SDK** for advanced features (file I/O, tools, automation)
3. **Proxy support** to use your Claude Pro/Max subscription

## The Problem We Solved

### Initial Challenge
The Claude Agent SDK invokes the Claude Code agent (conversational AI with tools), which doesn't reliably follow strict JSON-only extraction prompts. When you tried to use it for extraction, you got conversational responses instead of pure JSON.

### The Solution
**Hybrid Architecture**:
- Use **Anthropic SDK** for structured data extraction (reliable, direct API)
- Use **Agent SDK** for automation and tools (file operations, bash, MCP)

## File Changes

### Updated Files

1. **`demo_subject_to_object.py`**
   - Switched from `claude_agent_sdk.query()` to `anthropic.Anthropic()`
   - Added proxy configuration support
   - Loads settings from `.env` file
   - No longer async (simpler code)

2. **`requirements.txt`**
   - Added: `anthropic`, `claude-agent-sdk`, `python-dotenv`
   - Now includes both SDKs for different purposes

3. **`README.md`**
   - Updated with clearer quick start guide
   - Links to detailed setup documentation
   - Explains architecture

### New Files

1. **`.env`**
   - Configuration for anthropic-claude-max-proxy
   - `ANTHROPIC_BASE_URL=http://localhost:8081`
   - `ANTHROPIC_API_KEY=dummy`

2. **`.env.example`**
   - Template showing both proxy and direct API options
   - Documentation for configuration choices

3. **`SETUP.md`**
   - Complete installation guide
   - Proxy setup instructions
   - Troubleshooting section
   - Architecture explanation

4. **`test_anthropic_extraction.py`**
   - Test script with proxy support
   - Shows configuration being used
   - Validates extraction works

5. **`agent_sdk_example.py`**
   - Demonstrates Agent SDK features
   - File operations example
   - Bash execution example
   - Batch processing example

### Test Files (for reference)
- `test_agent_sdk.py` - Original Agent SDK test
- `simple_test.py` - Basic SDK connectivity test
- `test_agent_strict.py` - Attempted strict configuration
- `test_agent_hybrid.py` - Hybrid approach attempt
- `test_with_inline_prompt.py` - Inline instructions attempt

## How to Use Your System

### Step 1: Set Up the Proxy

In a **separate terminal**, run the anthropic-claude-max-proxy:

```bash
# If you haven't cloned it yet:
git clone https://github.com/Pimzino/anthropic-claude-max-proxy
cd anthropic-claude-max-proxy

# Install and run
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python cli.py

# First time: Select 2 (Login), then 1 (Start)
# After that: Just select 1 (Start)
```

**Keep this terminal running!** The proxy must be active for the app to work.

### Step 2: Test Your Setup

Back in your project directory:

```bash
python test_anthropic_extraction.py
```

Expected output:
```
======================================================================
Testing Anthropic SDK Extraction
======================================================================

Configuration:
  Base URL: http://localhost:8081
  API Key: ***mmy
  Model: claude-3-5-sonnet-latest
  Text length: 238 chars
  Max relationships: 5

Initializing Anthropic client...
Calling Claude API...
Received 450 characters

 SUCCESS! Extracted 5 relationships:
======================================================================

1. warm light --> calm and focused
   Relationship: evokes
   Context: People on the forum praised the museum installation...
```

### Step 3: Run the Application

```bash
streamlit run demo_subject_to_object.py
```

Your browser opens to `http://localhost:8501`

### Step 4: Explore Agent SDK Features (Optional)

```bash
python agent_sdk_example.py
```

This shows how to use the Agent SDK for file operations and automation.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                  Your Application                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────────┐         ┌─────────────────┐       │
│  │  Streamlit UI   │         │  NetworkX +     │       │
│  │  (Web Interface)│         │  Pyvis (Graphs) │       │
│  └────────┬────────┘         └────────┬────────┘       │
│           │                           │                 │
│           └───────────┬───────────────┘                 │
│                       │                                 │
│         ┌─────────────▼──────────────┐                  │
│         │   Extraction Layer         │                  │
│         │  (Anthropic SDK)           │                  │
│         │  - Reliable JSON           │                  │
│         │  - System prompts          │                  │
│         └─────────────┬──────────────┘                  │
│                       │                                 │
│                       │ Configured via .env             │
│                       │ (proxy or direct)               │
│                       │                                 │
└───────────────────────┼─────────────────────────────────┘
                        │
                        │
         ┌──────────────▼───────────────┐
         │                              │
    ┌────▼────┐              ┌─────────▼────────┐
    │  Proxy  │              │  Anthropic API   │
    │  :8081  │              │  (Direct)        │
    └────┬────┘              └──────────────────┘
         │
    ┌────▼──────┐
    │ Claude.ai │
    │ (Pro/Max) │
    └───────────┘


Agent SDK (Future Features):
┌──────────────────────────────────────┐
│  Claude Agent SDK                     │
│  - File operations (Read/Write)      │
│  - Bash execution                    │
│  - MCP tool integration              │
│  - Multi-step workflows              │
└──────────────────────────────────────┘
```

## Configuration Options

### Option 1: Proxy (Current Setup)
**File**: `.env`
```bash
ANTHROPIC_BASE_URL=http://localhost:8081
ANTHROPIC_API_KEY=dummy
```

**Pros**:
- Uses your Claude Pro/Max subscription
- No separate API costs
- Same quality as Claude.ai

**Cons**:
- Need to run proxy separately
- Proxy must stay running
- Unofficial (may break with updates)

### Option 2: Direct API
**File**: `.env`
```bash
# Remove or comment out ANTHROPIC_BASE_URL
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Pros**:
- No proxy needed
- Official Anthropic API
- More stable/reliable

**Cons**:
- Costs money (pay per token)
- Need separate API key
- ~$3-10/million tokens

## When to Use Each SDK

### Use Anthropic SDK For:
✅ Structured data extraction (JSON, CSV, etc.)
✅ Simple API calls
✅ Reliable, predictable outputs
✅ Cost-effective queries
✅ **Your current use case: JSON extraction**

### Use Agent SDK For:
✅ File operations (read/write/edit)
✅ Bash command execution
✅ Multi-step workflows
✅ Tool integration (MCP)
✅ Interactive sessions with context
✅ **Future enhancements: automation, batch processing**

## Next Steps

### Immediate
1. ✅ Start the proxy: `python cli.py` in proxy directory
2. ✅ Test extraction: `python test_anthropic_extraction.py`
3. ✅ Run the app: `streamlit run demo_subject_to_object.py`

### Future Enhancements with Agent SDK

1. **Batch Processing**
   - Process multiple documents automatically
   - Save results to files
   - Generate reports

2. **Automated Analysis**
   - Run custom NetworkX scripts
   - Calculate advanced metrics
   - Generate visualizations

3. **MCP Integration**
   - Connect to graph databases (Neo4j)
   - Web search for concept enrichment
   - Custom analysis tools

4. **Interactive Refinement**
   - Session-based conversations
   - Iterative graph building
   - Context retention across queries

See `agent_sdk_example.py` for code examples!

## Troubleshooting

### Proxy Won't Start
- Make sure you ran `pip install -r requirements.txt` in the proxy directory
- Try a different port: `python cli.py --bind 127.0.0.1:8082`
- Update `.env` to match: `ANTHROPIC_BASE_URL=http://localhost:8082`

### "Authentication Error"
- Check proxy is running: you should see "Server started" message
- Verify `.env` has correct `ANTHROPIC_BASE_URL` and `ANTHROPIC_API_KEY=dummy`
- Try restarting the proxy

### "Connection Refused"
- Proxy isn't running - start it with `python cli.py`
- Wrong port - check proxy output for actual port
- Firewall blocking - allow Python through firewall

### JSON Parsing Errors
- This shouldn't happen with Anthropic SDK (unlike Agent SDK)
- If it does, try increasing `max_tokens` in `demo_subject_to_object.py`
- Check the text isn't too complex - try shorter passages

## Summary

You now have a **production-ready knowledge graph extraction system** that:

✅ Uses your Claude Pro/Max subscription (via proxy)
✅ Reliably extracts structured data (Anthropic SDK)
✅ Ready for advanced features (Agent SDK available)
✅ Well-documented and tested
✅ Includes examples and troubleshooting

**The key insight**: Use the right tool for the job
- Anthropic SDK = Extraction & API calls
- Agent SDK = Automation & tools

Enjoy building knowledge graphs! 🎉
