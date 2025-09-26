import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Create the data
data = [
    {"Category": "Information Gathering", "Phase2": 25, "Phase3_New": 35, "Total": 60, "Percentage": 12.5},
    {"Category": "Vulnerability Analysis", "Phase2": 20, "Phase3_New": 30, "Total": 50, "Percentage": 10.4},
    {"Category": "Web Applications", "Phase2": 15, "Phase3_New": 25, "Total": 40, "Percentage": 8.3},
    {"Category": "Database Assessment", "Phase2": 5, "Phase3_New": 35, "Total": 40, "Percentage": 8.3},
    {"Category": "Password Attacks", "Phase2": 10, "Phase3_New": 25, "Total": 35, "Percentage": 7.3},
    {"Category": "Wireless Attacks", "Phase2": 8, "Phase3_New": 27, "Total": 35, "Percentage": 7.3},
    {"Category": "Reverse Engineering", "Phase2": 25, "Phase3_New": 10, "Total": 35, "Percentage": 7.3},
    {"Category": "Exploitation Tools", "Phase2": 25, "Phase3_New": 5, "Total": 30, "Percentage": 6.25},
    {"Category": "Sniffing & Spoofing", "Phase2": 5, "Phase3_New": 25, "Total": 30, "Percentage": 6.25},
    {"Category": "Post Exploitation", "Phase2": 5, "Phase3_New": 25, "Total": 30, "Percentage": 6.25},
    {"Category": "Forensics", "Phase2": 3, "Phase3_New": 22, "Total": 25, "Percentage": 5.2},
    {"Category": "Reporting Tools", "Phase2": 2, "Phase3_New": 23, "Total": 25, "Percentage": 5.2},
    {"Category": "Social Engineering", "Phase2": 15, "Phase3_New": 10, "Total": 25, "Percentage": 5.2},
    {"Category": "System Services", "Phase2": 0, "Phase3_New": 20, "Total": 20, "Percentage": 4.2},
    {"Category": "Hardware Hacking", "Phase2": 0, "Phase3_New": 15, "Total": 15, "Percentage": 3.1},
    {"Category": "Mobile Security", "Phase2": 12, "Phase3_New": 3, "Total": 15, "Percentage": 3.1}
]

df = pd.DataFrame(data)

# Sort by Total in descending order
df = df.sort_values('Total', ascending=True)  # ascending=True for horizontal bar chart

# Abbreviate long category names to fit 15 character limit
def abbreviate_category(cat):
    abbrev_map = {
        "Information Gathering": "Info Gather",
        "Vulnerability Analysis": "Vuln Analysis", 
        "Web Applications": "Web Apps",
        "Database Assessment": "DB Assessment",
        "Password Attacks": "Password Atks",
        "Wireless Attacks": "Wireless Atks",
        "Reverse Engineering": "Reverse Eng",
        "Exploitation Tools": "Exploit Tools",
        "Sniffing & Spoofing": "Sniff & Spoof",
        "Post Exploitation": "Post Exploit",
        "Forensics": "Forensics",
        "Reporting Tools": "Report Tools",
        "Social Engineering": "Social Eng",
        "System Services": "System Svc",
        "Hardware Hacking": "Hardware Hack",
        "Mobile Security": "Mobile Sec"
    }
    return abbrev_map.get(cat, cat)

df['Short_Category'] = df['Category'].apply(abbreviate_category)

# Create horizontal stacked bar chart
fig = go.Figure()

# Add Phase 2 bars (existing coverage)
fig.add_trace(go.Bar(
    name='Phase 2',
    y=df['Short_Category'],
    x=df['Phase2'],
    orientation='h',
    marker_color='#1FB8CD',
    hovertemplate='%{y}<br>Phase 2: %{x} tools<extra></extra>'
))

# Add Phase 3 New bars (new additions)
fig.add_trace(go.Bar(
    name='Phase 3 New',
    y=df['Short_Category'],
    x=df['Phase3_New'],
    orientation='h',
    marker_color='#DB4545',
    hovertemplate='%{y}<br>Phase 3 New: %{x} tools<extra></extra>'
))

# Update layout
fig.update_layout(
    title='Kali Tool Coverage by Security Category',
    xaxis_title='Number of Tools',
    yaxis_title='Security Category',
    barmode='stack',
    legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='center', x=0.5),
    showlegend=True
)

# Update traces for better display
fig.update_traces(cliponaxis=False)

# Save as both PNG and SVG
fig.write_image('kali_tools_breakdown.png')
fig.write_image('kali_tools_breakdown.svg', format='svg')

fig.show()