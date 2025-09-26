import plotly.graph_objects as go
import pandas as pd

# Load the data
data = [
  {"Component": "QA Test Results", "Status": "Operational", "Score": 92.5, "Tests_Passed": 1847, "Tests_Failed": 153, "Coverage": "85%", "Last_Update": "2025-09-26 09:16"},
  {"Component": "Continuous Updates", "Status": "Active", "Score": 98.2, "CVE_Updates": 2341, "Exploit_Updates": 892, "AI_Model_Refresh": "6h ago", "Plugin_Updates": 127},
  {"Component": "User Feedback", "Status": "Collecting", "Score": 87.3, "Active_Users": 1250, "Satisfaction": "4.6/5", "Bug_Reports": 23, "Feature_Requests": 78},
  {"Component": "Plugin Marketplace", "Status": "Growing", "Score": 94.1, "Total_Plugins": 480, "Community_Plugins": 127, "Downloads": 15680, "New_Submissions": 12},
  {"Component": "Operational Excellence", "Status": "Optimizing", "Score": 89.7, "Uptime": "99.94%", "Response_Time": "1.2s", "Error_Rate": "0.06%", "Resources": "Optimal"},
  {"Component": "Security Posture", "Status": "Hardened", "Score": 96.8, "Vulnerabilities": 3, "Patches_Applied": 127, "Compliance": "100%", "Incidents": 0},
  {"Component": "Performance Metrics", "Status": "Excellent", "Score": 91.4, "CPU_Usage": "68%", "Memory_Usage": "72%", "Disk_Usage": "58%", "Network": "Stable"},
  {"Component": "Training System", "Status": "Active", "Score": 88.9, "Active_Learners": 340, "Modules_Complete": 1520, "Certifications": 89, "Progress": "Tracked"}
]

df = pd.DataFrame(data)

# Abbreviate component names to fit 15 character limit
component_abbrev = {
    "QA Test Results": "QA Tests",
    "Continuous Updates": "Updates", 
    "User Feedback": "User Feedback",
    "Plugin Marketplace": "Plugins",
    "Operational Excellence": "Operations",
    "Security Posture": "Security",
    "Performance Metrics": "Performance", 
    "Training System": "Training"
}

df['Component_Short'] = df['Component'].map(component_abbrev)

# Sort by score for better visualization
df_sorted = df.sort_values('Score', ascending=True)

# Create custom hover text with operational details
hover_texts = []
for _, row in df_sorted.iterrows():
    component = row['Component']
    if component == "QA Test Results":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Tests Passed: {row['Tests_Passed']:,}<br>Tests Failed: {row['Tests_Failed']}<br>Coverage: {row['Coverage']}"
    elif component == "Continuous Updates":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>CVE Updates: {row['CVE_Updates']:,}<br>Exploit Updates: {row['Exploit_Updates']}<br>Plugin Updates: {row['Plugin_Updates']}"
    elif component == "User Feedback":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Active Users: {row['Active_Users']:,}<br>Satisfaction: {row['Satisfaction']}<br>Bug Reports: {row['Bug_Reports']}"
    elif component == "Plugin Marketplace":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Total Plugins: {row['Total_Plugins']}<br>Downloads: {row['Downloads']:,}<br>New Submissions: {row['New_Submissions']}"
    elif component == "Operational Excellence":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Uptime: {row['Uptime']}<br>Response Time: {row['Response_Time']}<br>Error Rate: {row['Error_Rate']}"
    elif component == "Security Posture":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Vulnerabilities: {row['Vulnerabilities']}<br>Patches Applied: {row['Patches_Applied']}<br>Compliance: {row['Compliance']}"
    elif component == "Performance Metrics":
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>CPU Usage: {row['CPU_Usage']}<br>Memory Usage: {row['Memory_Usage']}<br>Disk Usage: {row['Disk_Usage']}"
    else:  # Training System
        hover_text = f"<b>{component}</b><br>Score: {row['Score']}%<br>Status: {row['Status']}<br>Active Learners: {row['Active_Learners']}<br>Modules Complete: {row['Modules_Complete']:,}<br>Certifications: {row['Certifications']}"
    
    hover_texts.append(hover_text)

# Define colors and categories for legend
score_categories = []
colors = []
for score in df_sorted['Score']:
    if score >= 95:
        colors.append('#2E8B57')  # Green for excellent (95+)
        score_categories.append('Excellent (95+)')
    elif score >= 90:
        colors.append('#1FB8CD')  # Cyan for good (90-94.9)
        score_categories.append('Good (90-94)')
    elif score >= 85:
        colors.append('#D2BA4C')  # Yellow for fair (85-89.9)
        score_categories.append('Fair (85-89)')
    else:
        colors.append('#DB4545')  # Red for needs attention (<85)
        score_categories.append('Needs Attention (<85)')

# Create horizontal bar chart
fig = go.Figure()

fig.add_trace(go.Bar(
    y=df_sorted['Component_Short'],
    x=df_sorted['Score'],
    orientation='h',
    marker_color=colors,
    text=[f"{score}%" for score in df_sorted['Score']],
    textposition='inside',
    textfont=dict(color='white', size=14, family='Arial Black'),
    hovertemplate='%{customdata}<extra></extra>',
    customdata=hover_texts
))

# Add dummy traces for legend
legend_items = ['Excellent (95+)', 'Good (90-94)', 'Fair (85-89)', 'Needs Attention (<85)']
legend_colors = ['#2E8B57', '#1FB8CD', '#D2BA4C', '#DB4545']

for i, (item, color) in enumerate(zip(legend_items, legend_colors)):
    fig.add_trace(go.Scatter(
        x=[None], y=[None],
        mode='markers',
        marker=dict(size=10, color=color),
        name=item,
        showlegend=True
    ))

fig.update_layout(
    title="Phase 3+ Operations Dashboard",
    xaxis_title="Score (%)",
    yaxis_title="System Component",
    xaxis=dict(range=[0, 100], dtick=10),
    yaxis=dict(tickfont=dict(size=12, family='Arial', color='black')),
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    legend=dict(
        orientation='h',
        yanchor='bottom',
        y=1.05,
        xanchor='center',
        x=0.5
    )
)

fig.update_traces(cliponaxis=False, selector=dict(type='bar'))

# Save as both PNG and SVG
fig.write_image("dashboard.png")
fig.write_image("dashboard.svg", format="svg")