
import json
import time
import os
import re
from typing import List, Dict, Any
import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

try:
    from anthropic import Anthropic
except ImportError:
    st.error("Missing dependency: anthropic. Run 'pip install anthropic'.")
    st.stop()

st.set_page_config(page_title="Subject2Object Conceptual Graph", layout="wide")

st.title("Subject2Object Conceptual Graph Demo")
st.caption("Paste text. Extract conceptual relationships with Claude. Build a graph. Inspect metrics. Export.")

with st.sidebar:
    st.header("Settings")
    model = st.selectbox(
        "Claude model",
        ["claude-3-5-sonnet-latest", "claude-3-opus-latest"],
        index=0
    )

    # Analysis type selection
    analysis_type = st.selectbox(
        "Analysis type",
        [
            "Conceptual relationships (default)",
            "Emotional/Sentiment connections",
            "Power dynamics & hierarchies",
            "Temporal/Sequential flows",
            "Causal relationships (cause → effect)",
            "Thematic & symbolic associations",
            "Actor-Action-Object networks",
            "Problem-Solution mappings"
        ],
        index=0
    )

    max_relationships = st.slider("Max relationships", 5, 100, 30, 5)

    st.markdown("### Large Text Processing")
    enable_chunking = st.checkbox("Enable chunking for large texts", value=False, help="Split large texts into chunks for processing")

    if enable_chunking:
        chunk_size = st.slider("Chunk size (characters)", 500, 5000, 2000, 500, help="Size of each text chunk")
        chunk_overlap = st.slider("Chunk overlap (characters)", 0, 500, 200, 50, help="Overlap between chunks to preserve context")
    else:
        chunk_size = 2000
        chunk_overlap = 200

    st.markdown("---")
    merge_case = st.checkbox("Case-insensitive merge", value=True)
    show_labels = st.checkbox("Show edge labels", value=True)
    physics = st.checkbox("Graph physics", value=True)
    st.markdown("---")
    st.caption("Uses your Claude Code subscription credentials automatically.")

st.subheader("Input text")

# File upload option
uploaded_file = st.file_uploader(
    "Upload a text file (optional)",
    type=["txt", "md", "csv"],
    help="Upload a .txt, .md, or .csv file to analyze large documents"
)

if uploaded_file is not None:
    try:
        # Read uploaded file
        text_from_file = uploaded_file.read().decode("utf-8")
        st.info(f"Loaded {len(text_from_file)} characters from {uploaded_file.name}")
        default_text = text_from_file
    except Exception as e:
        st.error(f"Error reading file: {str(e)}")
        default_text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""
else:
    default_text = """People on the forum praised the museum installation, saying the warm light made them feel calm and focused. A few felt uneasy about the narrow corridor. One participant said the gentle airflow reminded them of a forest and gave them hope."""

text = st.text_area("Paste or type text here", value=default_text, height=180)

colA, colB = st.columns([1,1])
with colA:
    run_btn = st.button("Analyze with Claude")
with colB:
    clear_btn = st.button("Clear results")

if clear_btn:
    st.session_state.pop("relationships", None)
    st.session_state.pop("graph_metrics", None)
    st.session_state.pop("graph_html", None)

ANALYSIS_PROMPTS = {
    "Conceptual relationships (default)": """You analyze free-form text to extract conceptual relationships.
Return only JSON. Use this schema: [{"Context": "<full passage>", "node_1": "<concept>", "node_2": "<concept>", "edge": "<relationship>"}]

Guidelines:
- Concepts capture themes, meanings, interpretations, cultural references, or symbolic ideas.
- Edge labels are concise verbs like "evokes", "represents", "connects", "questions".
- Reuse canonical concept wording (e.g., "memory", "identity", "tradition").
- Include full passage as Context. Provide 1 to MAX_RELATIONSHIPS records.
- Ground each relationship in explicit or strongly implied language.
- Output only JSON. No commentary.""",

    "Emotional/Sentiment connections": """Extract emotional and sentiment relationships from text.
Return only JSON: [{"Context": "<full passage>", "node_1": "<emotion/feeling>", "node_2": "<emotion/feeling>", "edge": "<connection>"}]

Guidelines:
- Node_1 and node_2 are emotions, feelings, moods, or affective states.
- Edges describe how emotions relate: "triggers", "intensifies", "contrasts with", "leads to".
- Capture emotional journeys, conflicts, and progressions.
- Include both explicit emotions and implicit affective tones.
- MAX_RELATIONSHIPS records maximum. Output only JSON.""",

    "Power dynamics & hierarchies": """Extract power relationships, hierarchies, and authority structures.
Return only JSON: [{"Context": "<full passage>", "node_1": "<actor/entity>", "node_2": "<actor/entity>", "edge": "<power relation>"}]

Guidelines:
- Nodes are actors, entities, groups, or concepts with agency.
- Edges show power: "dominates", "controls", "defers to", "challenges", "empowers", "subordinates".
- Identify hierarchies, dependencies, authority, resistance, and influence.
- MAX_RELATIONSHIPS records. Output only JSON.""",

    "Temporal/Sequential flows": """Extract temporal sequences and time-based progressions.
Return only JSON: [{"Context": "<full passage>", "node_1": "<event/state>", "node_2": "<event/state>", "edge": "<temporal relation>"}]

Guidelines:
- Nodes are events, states, phases, or moments in time.
- Edges show temporal relations: "precedes", "follows", "happens during", "triggers next", "culminates in".
- Capture sequences, progressions, and time-based dependencies.
- MAX_RELATIONSHIPS records. Output only JSON.""",

    "Causal relationships (cause → effect)": """Extract causal relationships showing cause and effect.
Return only JSON: [{"Context": "<full passage>", "node_1": "<cause>", "node_2": "<effect>", "edge": "<causal type>"}]

Guidelines:
- Node_1 is the cause, node_2 is the effect.
- Edges specify causality: "causes", "enables", "prevents", "contributes to", "results in".
- Distinguish direct causation from indirect influences.
- MAX_RELATIONSHIPS records. Output only JSON.""",

    "Thematic & symbolic associations": """Extract symbolic meanings and thematic associations.
Return only JSON: [{"Context": "<full passage>", "node_1": "<symbol/theme>", "node_2": "<meaning/theme>", "edge": "<symbolic link>"}]

Guidelines:
- Nodes are symbols, metaphors, themes, archetypes, or cultural references.
- Edges show symbolic connections: "symbolizes", "represents", "alludes to", "echoes", "embodies".
- Capture layers of meaning and cultural significance.
- MAX_RELATIONSHIPS records. Output only JSON.""",

    "Actor-Action-Object networks": """Extract who does what to whom/what.
Return only JSON: [{"Context": "<full passage>", "node_1": "<actor>", "node_2": "<object/recipient>", "edge": "<action>"}]

Guidelines:
- Node_1 is the actor/agent performing action.
- Node_2 is the object/patient/recipient of action.
- Edge is the specific action or verb: "creates", "observes", "transforms", "experiences".
- MAX_RELATIONSHIPS records. Output only JSON.""",

    "Problem-Solution mappings": """Extract problems, solutions, and their relationships.
Return only JSON: [{"Context": "<full passage>", "node_1": "<problem/challenge>", "node_2": "<solution/response>", "edge": "<relationship>"}]

Guidelines:
- Node_1 is a problem, challenge, issue, or need.
- Node_2 is a solution, response, approach, or resolution.
- Edges: "solved by", "addressed by", "mitigated by", "worsened by", "requires".
- Include failed solutions and partial fixes.
- MAX_RELATIONSHIPS records. Output only JSON."""
}

def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Split text into overlapping chunks, preferring sentence boundaries."""
    if len(text) <= chunk_size:
        return [text]

    # Split by sentences
    sentence_endings = re.compile(r'([.!?]\s+)')
    parts = sentence_endings.split(text)

    # Reconstruct sentences with their punctuation
    sentences = []
    for i in range(0, len(parts) - 1, 2):
        if i + 1 < len(parts):
            sentences.append(parts[i] + parts[i + 1])
        else:
            sentences.append(parts[i])
    if len(parts) % 2 == 1:  # Last sentence without trailing punctuation
        sentences.append(parts[-1])

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        # If adding this sentence would exceed chunk_size, save current chunk
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Start new chunk with overlap from previous chunk
            if overlap > 0 and len(current_chunk) > overlap:
                current_chunk = current_chunk[-overlap:] + sentence
            else:
                current_chunk = sentence
        else:
            current_chunk += sentence

    # Add the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks if chunks else [text]

def build_prompt(user_text: str, max_n: int) -> str:
    return f"""
TEXT:
{user_text}

TASK:
Extract up to {max_n} conceptual relationships following the schema.
Return JSON only. No commentary or code fences.
"""

def call_claude(user_text: str, max_n: int, model: str, analysis_type: str) -> List[Dict[str, Any]]:
    """Call Claude via Anthropic SDK to extract relationships."""
    prompt = build_prompt(user_text, max_n)
    system_prompt = ANALYSIS_PROMPTS.get(analysis_type, ANALYSIS_PROMPTS["Conceptual relationships (default)"])
    system_prompt = system_prompt.replace('MAX_RELATIONSHIPS', str(max_n))

    # Initialize Anthropic client
    # Supports both direct API and proxy (anthropic-claude-max-proxy)
    client_kwargs = {}
    if os.getenv('ANTHROPIC_BASE_URL'):
        client_kwargs['base_url'] = os.getenv('ANTHROPIC_BASE_URL')
    if os.getenv('ANTHROPIC_API_KEY'):
        client_kwargs['api_key'] = os.getenv('ANTHROPIC_API_KEY')

    client = Anthropic(**client_kwargs)

    # Call Claude API
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=[{"type": "text", "text": system_prompt}],  # System as list format
        messages=[{
            "role": "user",
            "content": prompt
        }]
    )

    # Extract text content
    content_text = ""
    for block in response.content:
        if hasattr(block, 'text'):
            content_text += block.text

    # Parse JSON
    try:
        data = json.loads(content_text.strip())
        if isinstance(data, dict):
            data = [data]
        return data
    except Exception:
        # Try to extract JSON from markdown code fences or find JSON array
        start = content_text.find("[")
        end = content_text.rfind("]")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(content_text[start:end+1])
            except Exception:
                pass
        return []

def process_large_text(text: str, max_n: int, model: str, analysis_type: str,
                       chunk_size: int, overlap: int, enable_chunking: bool) -> List[Dict[str, Any]]:
    """Process large text by chunking and batch processing."""
    if not enable_chunking:
        # Single extraction for small text
        return call_claude(text, max_n, model, analysis_type)

    # Split into chunks
    chunks = chunk_text(text, chunk_size, overlap)

    if len(chunks) == 1:
        # Text is small enough to process in one go
        return call_claude(text, max_n, model, analysis_type)

    # Process each chunk with progress tracking
    all_relationships = []
    progress_bar = st.progress(0)
    status_text = st.empty()

    for i, chunk in enumerate(chunks):
        status_text.text(f"Processing chunk {i+1} of {len(chunks)}...")
        try:
            chunk_rels = call_claude(chunk, max_n, model, analysis_type)
            all_relationships.extend(chunk_rels)
        except Exception as e:
            st.warning(f"Error processing chunk {i+1}: {str(e)}")

        progress_bar.progress((i + 1) / len(chunks))

    progress_bar.empty()
    status_text.empty()

    return all_relationships

def generate_interpretation(relationships: List[Dict[str, Any]], metrics: Dict[str, Any], original_text: str) -> str:
    """Ask Claude to interpret the network analysis in plain English."""

    # Build summary of findings
    top_concepts = [node for node, _ in metrics.get("top_degree", [])[:3]]
    top_pagerank = [node for node, _ in metrics.get("top_pagerank", [])[:3]]

    interpretation_prompt = f"""You are analyzing a knowledge graph extracted from text. Explain the findings in plain English bullet points.

ORIGINAL TEXT:
{original_text}

EXTRACTED RELATIONSHIPS:
{json.dumps(relationships, indent=2)}

NETWORK METRICS:
- Total concepts (nodes): {metrics.get('nodes', 0)}
- Total relationships (edges): {metrics.get('edges', 0)}
- Network density: {metrics.get('density', 0)} (0=sparse, 1=fully connected)
- Clustering coefficient: {metrics.get('avg_clustering', 0)} (how concepts form groups)
- Most connected concepts: {', '.join(top_concepts)}
- Most influential concepts (PageRank): {', '.join(top_pagerank)}

TASK:
Provide 4-6 clear bullet points explaining:
1. What are the main themes or concepts in this text?
2. Which concepts are most central or important? Why?
3. How are concepts related to each other? Are there patterns?
4. What does the network structure tell us about the text's meaning?

Write in plain, accessible language. Use specific concept names from the graph.
Format as markdown bullet points starting with •"""

    # Call Claude for interpretation
    client_kwargs = {}
    if os.getenv('ANTHROPIC_BASE_URL'):
        client_kwargs['base_url'] = os.getenv('ANTHROPIC_BASE_URL')
    if os.getenv('ANTHROPIC_API_KEY'):
        client_kwargs['api_key'] = os.getenv('ANTHROPIC_API_KEY')

    client = Anthropic(**client_kwargs)

    response = client.messages.create(
        model="claude-3-5-sonnet-latest",
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": interpretation_prompt
        }]
    )

    # Extract text
    interpretation = ""
    for block in response.content:
        if hasattr(block, 'text'):
            interpretation += block.text

    return interpretation.strip()

def sanitize_concept(s: str, merge_case: bool) -> str:
    if not isinstance(s, str):
        return s
    s2 = s.strip()
    return s2.lower() if merge_case else s2

def relationships_to_graph(relationships: List[Dict[str, Any]], merge_case: bool) -> nx.DiGraph:
    G = nx.DiGraph()
    for rel in relationships:
        node1 = sanitize_concept(rel.get("node_1", ""), merge_case)
        node2 = sanitize_concept(rel.get("node_2", ""), merge_case)
        label = rel.get("edge", "").strip()
        ctx = (rel.get("Context") or "").strip()

        if not node1 or not node2:
            continue

        if not G.has_node(node1):
            G.add_node(node1, kind="concept")
        if not G.has_node(node2):
            G.add_node(node2, kind="concept")

        if G.has_edge(node1, node2):
            G[node1][node2]["weight"] += 1
            if label:
                G[node1][node2]["labels"].append(label)
            G[node1][node2]["contexts"].append(ctx)
        else:
            G.add_edge(
                node1,
                node2,
                weight=1,
                labels=[label] if label else [],
                contexts=[ctx]
            )
    return G

def compute_metrics(G: nx.DiGraph):
    if G.number_of_nodes() == 0:
        return {}
    und = G.to_undirected()
    deg = dict(G.degree())
    indeg = dict(G.in_degree())
    outdeg = dict(G.out_degree())
    pr = nx.pagerank(G, alpha=0.85) if G.number_of_nodes() > 0 else {}
    dens = nx.density(und)
    try:
        clust = nx.average_clustering(und)
    except Exception:
        clust = 0.0

    def top_items(d: dict, k: int = 5):
        return sorted(d.items(), key=lambda x: x[1], reverse=True)[:k]

    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "density": round(dens, 4),
        "avg_clustering": round(clust, 4),
        "top_degree": top_items(deg),
        "top_pagerank": top_items(pr),
        "top_in_degree": top_items(indeg),
        "top_out_degree": top_items(outdeg)
    }

def render_pyvis(G: nx.DiGraph, show_labels: bool, physics: bool) -> str:
    net = Network(height="700px", width="100%", directed=True, bgcolor="#ffffff", font_color="#222")
    net.toggle_physics(physics)

    deg = dict(G.degree())
    if deg:
        min_d, max_d = min(deg.values()), max(deg.values())
    else:
        min_d, max_d = 0, 1

    for n, data in G.nodes(data=True):
        size = 10
        if max_d > 0:
            size = 10 + 20 * ((deg.get(n, 0) - min_d) / max(1, max_d - min_d))
        net.add_node(n, label=n, title=f"{n}", size=size)

    for u, v, data in G.edges(data=True):
        label = ""
        if show_labels:
            labels = [l for l in data.get("labels", []) if l]
            if labels:
                common = sorted(
                    [(l, labels.count(l)) for l in set(labels)],
                    key=lambda x: x[1],
                    reverse=True
                )[0][0]
                label = common
        weight = max(1, int(round(data.get("weight", 1))))

        # Build rich tooltip with weight info
        tooltip_parts = [f"<b>Weight: {weight}</b> (mentioned {weight} time{'s' if weight > 1 else ''})"]
        if label:
            tooltip_parts.append(f"<b>Relationship:</b> {label}")
        contexts = [c for c in data.get("contexts", []) if c][:3]
        if contexts:
            tooltip_parts.append("<b>Contexts:</b>")
            tooltip_parts.extend(contexts)
        title = "<br>".join(tooltip_parts)

        # Thicker edges for higher weights (value parameter controls thickness)
        net.add_edge(u, v, label=label, value=weight*2, title=title, width=weight)

    # Generate HTML directly without saving to file
    import tempfile
    import os

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html', encoding='utf-8') as f:
        tmp_file = f.name

    net.save_graph(tmp_file)

    with open(tmp_file, "r", encoding="utf-8") as f:
        html = f.read()

    # Clean up temp file
    try:
        os.unlink(tmp_file)
    except:
        pass

    return html

if run_btn and text.strip():
    with st.spinner(f"Analyzing with {analysis_type}..."):
        try:
            relationships = process_large_text(
                text, max_relationships, model, analysis_type,
                chunk_size, chunk_overlap, enable_chunking
            )
            st.session_state["relationships"] = relationships
            st.session_state["analysis_type"] = analysis_type
            st.session_state["original_text"] = text
            G = relationships_to_graph(relationships, merge_case=merge_case)
            st.session_state["graph_metrics"] = compute_metrics(G)
            st.session_state["graph_html"] = render_pyvis(G, show_labels, physics)
            st.success(f"Analysis complete! Extracted {len(relationships)} relationships.")
        except Exception as e:
            st.error(f"Error calling Claude: {str(e)}")

if "relationships" in st.session_state:
    st.subheader("Extracted relationships")
    st.caption("Edit below for quick human-in-the-loop cleanup. Your edits will update the graph.")
    df = pd.DataFrame(st.session_state["relationships"])
    st.dataframe(df, use_container_width=True)
    if st.button("Rebuild graph from current table"):
        relationships = df.to_dict(orient="records")
        G = relationships_to_graph(relationships, merge_case=merge_case)
        st.session_state["graph_metrics"] = compute_metrics(G)
        st.session_state["graph_html"] = render_pyvis(G, show_labels, physics)

if "graph_html" in st.session_state:
    st.subheader("Knowledge graph")
    st.components.v1.html(st.session_state["graph_html"], height=720, scrolling=True)

if "graph_metrics" in st.session_state and st.session_state["graph_metrics"]:
    st.subheader("Metrics")
    m = st.session_state["graph_metrics"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nodes", m["nodes"])
    c2.metric("Edges", m["edges"])
    c3.metric("Density", m["density"])
    c4.metric("Avg clustering", m["avg_clustering"])

    st.markdown("**Top by degree**")
    st.table(pd.DataFrame(m["top_degree"], columns=["node", "degree"]))
    st.markdown("**Top by PageRank**")
    st.table(pd.DataFrame(m["top_pagerank"], columns=["node", "pagerank"]).round(6))

    # AI Interpretation
    if st.button("🤖 Explain what this means in plain English"):
        with st.spinner("Asking Claude to interpret the analysis..."):
            try:
                interpretation = generate_interpretation(
                    st.session_state["relationships"],
                    m,
                    st.session_state.get("original_text", text)
                )
                st.session_state["interpretation"] = interpretation
            except Exception as e:
                st.error(f"Error generating interpretation: {str(e)}")

if "interpretation" in st.session_state:
    st.subheader("📊 Plain English Interpretation")
    st.markdown(st.session_state["interpretation"])

st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    if "relationships" in st.session_state and st.session_state["relationships"]:
        st.download_button(
            "Download relationships JSON",
            data=json.dumps(st.session_state["relationships"], indent=2),
            file_name="relationships.json",
            mime="application/json"
        )
with col2:
    if "graph_metrics" in st.session_state and st.session_state["graph_metrics"]:
        st.download_button(
            "Download metrics JSON",
            data=json.dumps(st.session_state["graph_metrics"], indent=2),
            file_name="metrics.json",
            mime="application/json"
        )
with col3:
    st.caption("Provenance: model, timestamp, and prompt are defined in code.")
