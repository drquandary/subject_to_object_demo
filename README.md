# Subject-to-Object Knowledge Graph Demo

Analyze unstructured text with Claude to extract conceptual relationships, build knowledge graphs, and explore network metrics.

## Features

- **Qualitative Coding**: Extract themes and conceptual relationships from text
- **8 Analysis Types**: Conceptual, Emotional, Power dynamics, Temporal, Causal, Thematic, Actor-Action-Object, Problem-Solution
- **Large Text Processing**: Smart chunking with sentence-boundary awareness for documents of any size
- **File Upload**: Support for .txt, .md, and .csv files
- **Interactive Graphs**: Visualize relationships with interactive network graphs (weighted edges show relationship frequency)
- **Network Analysis**: Degree centrality, PageRank, clustering coefficients
- **AI Interpretation**: Plain English explanations of network patterns and insights
- **Human-in-the-Loop**: Edit extractions and rebuild graphs
- **Export**: Download relationships and metrics as JSON

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Claude API** (see [SETUP.md](SETUP.md) for details):
   - Option A: Use [anthropic-claude-max-proxy](https://github.com/Pimzino/anthropic-claude-max-proxy) with Claude Pro/Max subscription
   - Option B: Use Anthropic API key from console.anthropic.com

3. **Test your setup**:
   ```bash
   python test_anthropic_extraction.py
   ```

4. **Run the app**:
   ```bash
   streamlit run demo_subject_to_object.py
   ```

## How It Works

1. Paste text into the app
2. Claude extracts conceptual relationships as structured data
3. Relationships are converted to a directed graph
4. Network metrics reveal key concepts and patterns
5. Interactive visualization lets you explore connections

## Architecture

- **Anthropic SDK**: Direct API calls for reliable JSON extraction
- **Claude Agent SDK**: Advanced features (file I/O, tools, MCP integration)
- **NetworkX**: Graph construction and analysis
- **Pyvis**: Interactive HTML visualization
- **Streamlit**: Web-based user interface

## Documentation

- **[SETUP.md](SETUP.md)**: Complete installation and configuration guide
- **[.env.example](.env.example)**: Configuration template

## Example

**Input**:
> "People on the forum praised the museum installation, saying the warm light made them feel calm and focused..."

**Extracted Relationships**:
- warm light → calm and focused (evokes)
- narrow corridor → unease (triggers)
- gentle airflow → forest (reminds of)
- forest → hope (inspires)

**Network Metrics**: Identifies "warm light" and "hope" as central concepts

## Credits

Built with Claude 3.5 Sonnet • Uses Claude Agent SDK • Proxy support via anthropic-claude-max-proxy
