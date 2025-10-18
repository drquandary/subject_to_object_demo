# Subject-to-Object Knowledge Graph Demo - Setup Guide

This application uses Claude to extract conceptual relationships from unstructured text and visualize them as interactive knowledge graphs with network analysis.

## Prerequisites

- Python 3.10+
- Claude Pro or Max subscription (for proxy method)
- OR Anthropic API key (for direct API method)

## Installation

### 1. Clone or Download This Project

```bash
cd subject_to_object_demo
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `streamlit` - Web UI framework
- `anthropic` - Claude API client
- `claude-agent-sdk` - For advanced agent features (file I/O, tools)
- `networkx` - Graph analysis
- `pyvis` - Interactive graph visualization
- `pandas` - Data manipulation
- `python-dotenv` - Environment variable management

## Claude API Configuration

You have TWO options for accessing Claude:

### Option 1: Using anthropic-claude-max-proxy (Recommended if you have Claude Pro/Max)

This method uses your existing Claude Pro or Max subscription instead of paying for separate API access.

#### A. Set up the proxy

1. Clone the proxy repository:
   ```bash
   git clone https://github.com/Pimzino/anthropic-claude-max-proxy
   cd anthropic-claude-max-proxy
   ```

2. Install proxy dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   pip install -r requirements.txt
   ```

3. Start the proxy:
   ```bash
   python cli.py
   ```

4. Login (first time only):
   - Select option 2 (Login)
   - Browser opens automatically
   - Login to claude.ai
   - Copy the authorization code
   - Paste it into the terminal

5. Start the proxy server:
   - Select option 1 (Start)
   - Proxy runs at `http://localhost:8081`

#### B. Configure this application

The `.env` file is already configured for the proxy:
```bash
ANTHROPIC_BASE_URL=http://localhost:8081
ANTHROPIC_API_KEY=dummy
```

**Note**: Keep the proxy running in a separate terminal while using the application.

### Option 2: Direct API Access (if you have an API key)

1. Get an API key from https://console.anthropic.com/
2. Update `.env` file:
   ```bash
   # Comment out or remove the proxy settings
   # ANTHROPIC_BASE_URL=http://localhost:8081

   # Add your API key
   ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
   ```

## Running the Application

### Test the Setup

First, verify your configuration works:

```bash
python test_anthropic_extraction.py
```

You should see output like:
```
======================================================================
Testing Anthropic SDK Extraction
======================================================================

Configuration:
  Base URL: http://localhost:8081
  API Key: ***mmy
  Model: claude-3-5-sonnet-latest
  ...

 SUCCESS! Extracted 5 relationships:
======================================================================

1. warm light --> calm and focused
   Relationship: evokes
   ...
```

### Run the Streamlit App

```bash
streamlit run demo_subject_to_object.py
```

The app opens in your browser at `http://localhost:8501`

## Using the Application

### Basic Workflow

1. **Enter or paste text** in the text area
2. **Configure settings** in the sidebar:
   - Model: Claude 3.5 Sonnet (recommended) or Claude 3 Opus
   - Max relationships: How many edges to extract (5-100)
   - Case-insensitive merge: Combine "Hope" and "hope"
   - Show edge labels: Display relationship types on graph
   - Graph physics: Enable interactive physics simulation

3. **Click "Analyze with Claude"**
   - Claude extracts conceptual relationships
   - Relationships appear in a table
   - Knowledge graph is visualized
   - Network metrics are calculated

4. **Refine results**:
   - Edit the relationships table if needed
   - Click "Rebuild graph from current table" to update

5. **Export data**:
   - Download relationships as JSON
   - Download metrics as JSON

### Example Use Cases

**Qualitative Research**: Analyze interview transcripts, field notes, or survey responses to identify themes and conceptual relationships

**Content Analysis**: Extract key concepts and their relationships from articles, documents, or social media posts

**Sense-making**: Visualize complex ideas and how they relate to each other

**Literature Review**: Map conceptual relationships across multiple sources

## Network Metrics Explained

- **Nodes**: Number of unique concepts extracted
- **Edges**: Number of relationships between concepts
- **Density**: How interconnected the graph is (0-1, higher = more connected)
- **Avg Clustering**: How concepts form clusters or communities
- **Top by Degree**: Most connected concepts
- **Top by PageRank**: Most "important" concepts (like Google's algorithm)
- **Top In-Degree**: Concepts that are most referenced
- **Top Out-Degree**: Concepts that reference others most

## Advanced Features with Agent SDK

The application is configured to use both the Anthropic SDK (for extraction) and the Agent SDK (for advanced features).

### Future Enhancements

The Agent SDK enables:
- **Automated file operations**: Save/load graphs, batch process documents
- **Bash execution**: Run custom NetworkX analysis scripts
- **Web search**: Enrich concepts with external data
- **MCP tools**: Connect to graph databases, APIs, or custom tools

See `examples/` directory for Agent SDK feature demonstrations (coming soon).

## Troubleshooting

### "Could not resolve authentication method"
- If using proxy: Make sure the proxy is running and `.env` has the correct `ANTHROPIC_BASE_URL`
- If using direct API: Make sure `ANTHROPIC_API_KEY` is set in `.env`

### "Connection refused" or proxy errors
- Verify the proxy is running: `python cli.py` in the proxy directory
- Check the proxy URL matches `.env`: default is `http://localhost:8081`
- Make sure you've logged in to the proxy (option 2, then option 1)

### No relationships extracted
- Try a longer or more complex text
- Increase "Max relationships" slider
- Make sure the text contains conceptual content (not just facts/data)

### Graph looks messy
- Disable "Graph physics" for a static layout
- Reduce "Max relationships" to focus on top connections
- Enable "Case-insensitive merge" to combine similar concepts

## Project Structure

```
subject_to_object_demo/
├── demo_subject_to_object.py      # Main Streamlit application
├── test_anthropic_extraction.py   # Test script for API setup
├── test_agent_sdk.py              # Agent SDK integration test
├── requirements.txt                # Python dependencies
├── .env                           # Configuration (you create this)
├── .env.example                   # Example configuration
├── SETUP.md                       # This file
└── README.md                      # Project overview
```

## Architecture

**Extraction Layer** (Anthropic SDK):
- Direct API calls to Claude
- Reliable JSON extraction
- System prompts for structured output

**Agent Layer** (Claude Agent SDK):
- File operations (Read, Write, Edit)
- Bash execution for analysis scripts
- MCP integration for custom tools
- Session management for complex workflows

**Visualization Layer** (NetworkX + Pyvis):
- Graph construction and analysis
- Interactive HTML visualization
- Network metrics calculation

## Credits

- Built with Claude 3.5 Sonnet
- Uses [anthropic-claude-max-proxy](https://github.com/Pimzino/anthropic-claude-max-proxy) for subscription-based access
- Powered by [Anthropic Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview)

## License

MIT License - feel free to modify and extend!
