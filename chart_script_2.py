# Create a simplified Phase 3 architecture diagram to avoid service issues
diagram_code = """
flowchart TD
    AI[AI Engine<br/>ML Correlation]
    WF[Workflow Engine<br/>480+ Tools]
    AUTH[Enterprise Auth<br/>SAML/OIDC]
    API[API Gateway<br/>REST API]
    CVE[CVE Automation<br/>Risk Scoring]
    OSINT[OSINT Framework<br/>Passive Recon]
    DB[Database Security<br/>Multi-DB Support]
    SIEM[SIEM Integration<br/>Splunk/Elastic]
    PROD[Production Mgr<br/>High Availability]
    MON[Monitoring<br/>Prometheus]
    
    AI --> WF
    AI --> CVE
    AI --> OSINT
    AI --> DB
    AUTH --> API
    API --> AI
    API --> WF
    CVE --> SIEM
    CVE --> AI
    OSINT --> AI
    PROD --> MON
    MON --> AI
    MON --> WF
    MON --> CVE
    SIEM --> CVE
    DB --> AI
    
    classDef core fill:#1FB8CD
    classDef security fill:#DB4545
    classDef intel fill:#2E8B57
    classDef ops fill:#D2BA4C
    classDef enterprise fill:#5D878F
    
    class AI,WF core
    class AUTH,API,DB security
    class CVE,OSINT intel
    class PROD,MON ops
    class SIEM enterprise
"""

# Try to create the simplified mermaid diagram
try:
    png_path, svg_path = create_mermaid_diagram(diagram_code, 'architecture.png', 'architecture.svg', width=1200, height=800)
    print(f"Architecture diagram saved as {png_path} and {svg_path}")
except Exception as e:
    print(f"Mermaid service failed: {e}")
    
    # Fallback: Create a Plotly network diagram
    import plotly.graph_objects as go
    import numpy as np
    
    # Define nodes and their positions
    nodes = [
        {'name': 'AI Engine', 'type': 'core', 'x': 0, 'y': 0},
        {'name': 'Workflow Engine', 'type': 'core', 'x': 2, 'y': 0},
        {'name': 'Enterprise Auth', 'type': 'security', 'x': -2, 'y': 2},
        {'name': 'API Gateway', 'type': 'security', 'x': 0, 'y': 2},
        {'name': 'CVE Automation', 'type': 'intel', 'x': -2, 'y': -2},
        {'name': 'OSINT Framework', 'type': 'intel', 'x': 2, 'y': -2},
        {'name': 'Database Security', 'type': 'security', 'x': 4, 'y': 0},
        {'name': 'SIEM Integration', 'type': 'enterprise', 'x': -4, 'y': -1},
        {'name': 'Production Mgr', 'type': 'ops', 'x': -1, 'y': -4},
        {'name': 'Monitoring', 'type': 'ops', 'x': 1, 'y': -4}
    ]
    
    # Define connections
    connections = [
        (0, 1), (0, 4), (0, 5), (0, 6),  # AI Engine connections
        (2, 3), (3, 0), (3, 1),  # Auth flow
        (4, 7), (4, 0), (5, 0),  # Intelligence flow
        (8, 9), (9, 0), (9, 1), (9, 4),  # Operations flow
        (7, 4), (6, 0)  # Enterprise integration
    ]
    
    # Color mapping
    colors = {'core': '#1FB8CD', 'security': '#DB4545', 'intel': '#2E8B57', 'ops': '#D2BA4C', 'enterprise': '#5D878F'}
    
    # Create edge traces
    edge_x, edge_y = [], []
    for conn in connections:
        x0, y0 = nodes[conn[0]]['x'], nodes[conn[0]]['y']
        x1, y1 = nodes[conn[1]]['x'], nodes[conn[1]]['y']
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(x=edge_x, y=edge_y, line=dict(width=2, color='#888'),
                           hoverinfo='none', mode='lines')
    
    # Create node trace
    node_x = [node['x'] for node in nodes]
    node_y = [node['y'] for node in nodes]
    node_colors = [colors[node['type']] for node in nodes]
    node_text = [node['name'] for node in nodes]
    
    node_trace = go.Scatter(x=node_x, y=node_y, mode='markers+text',
                           hoverinfo='text', text=node_text, textposition="middle center",
                           marker=dict(size=50, color=node_colors, line=dict(width=2, color='#13343B')),
                           textfont=dict(size=10, color='white'))
    
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(title='Phase 3 Architecture',
                     showlegend=False,
                     xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                     yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
    
    fig.write_image('architecture.png')
    fig.write_image('architecture.svg', format='svg')
    print("Plotly network diagram saved as architecture.png and architecture.svg")