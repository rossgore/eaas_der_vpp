import pandas as pd
import plotly.graph_objects as go

# Create the data from the provided JSON
data = {
    "hour": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23], 
    "solar_power": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 5.9, 12.9, 11.9, 13.3, 12.9, 13.4, 19.2, 18.7, 17.9, 17.8, 14.7, 13.1, 5.7, 0.0, 0.0, 0.0, 0.0, 0.0], 
    "load_power": [3.3, 2.8, 2.6, 2.2, 2.1, 2.9, 4.5, 4.8, 6.6, 9.4, 9.0, 9.4, 11.0, 11.8, 11.8, 13.2, 15.9, 16.8, 14.5, 11.1, 8.4, 6.8, 4.9, 4.0],
    "battery_soc": [80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 80.0, 75.7, 67.8, 43.1, 21.7, 21.7, 21.7, 21.7, 21.7, 8.8, 8.8, 8.8, 8.8, 8.8, 8.8, 8.8, 8.8],
    "battery_power": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -2.7, -5.1, -15.0, -15.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "grid_power": [3.3, 2.8, 2.6, 2.2, 2.1, 2.9, -1.4, -8.1, -3.6, -0.8, 0.0, 0.0, -8.2, -6.9, -6.2, -4.6, 1.1, 3.7, 8.7, 11.1, 8.4, 6.8, 4.9, 4.0],
    "price_cents_kwh": [8.1, 8.8, 8.0, 8.3, 8.4, 7.3, 22.6, 20.0, 21.8, 20.3, 15.9, 14.5, 17.3, 17.8, 16.0, 16.1, 14.9, 20.3, 24.7, 20.9, 7.6, 8.4, 9.0, 8.0],
    "efficiency": [98.0, 98.0, 98.0, 98.0, 98.0, 98.0, 98.0, 98.0, 97.9, 97.8, 97.6, 97.5, 97.9, 97.9, 97.9, 97.9, 97.9, 97.9, 97.9, 98.0, 98.0, 98.0, 98.0, 98.0],
    "temperature": [35, 35, 35, 35, 35, 35, 35, 35, 36, 37, 39, 40, 38, 38, 38, 38, 38, 38, 38, 35, 35, 35, 35, 35]
}

df = pd.DataFrame(data)

# Create figure with secondary y-axis
fig = go.Figure()

# Add solar power trace
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['solar_power'],
    mode='lines+markers',
    name='Solar Gen',
    line=dict(color='#1FB8CD', width=3),
    marker=dict(size=6),
    hovertemplate='Solar: %{y:.1f}kW<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y'
))

# Add load demand trace
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['load_power'],
    mode='lines+markers',
    name='Load Demand',
    line=dict(color='#DB4545', width=3),
    marker=dict(size=6),
    hovertemplate='Load: %{y:.1f}kW<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y'
))

# Add grid power trace
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['grid_power'],
    mode='lines+markers',
    name='Grid Flow',
    line=dict(color='#2E8B57', width=3),
    marker=dict(size=6),
    hovertemplate='Grid: %{y:.1f}kW<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y'
))

# Add battery power trace
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['battery_power'],
    mode='lines+markers',
    name='Batt Power',
    line=dict(color='#5D878F', width=3),
    marker=dict(size=6),
    hovertemplate='Batt: %{y:.1f}kW<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y'
))

# Add battery SOC trace on secondary y-axis
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['battery_soc'],
    mode='lines+markers',
    name='Batt SOC',
    line=dict(color='#D2BA4C', width=2, dash='dash'),
    marker=dict(size=4),
    hovertemplate='SOC: %{y:.0f}%<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y2'
))

# Add electricity price trace on secondary y-axis
fig.add_trace(go.Scatter(
    x=df['hour'],
    y=df['price_cents_kwh'],
    mode='lines',
    name='Price',
    line=dict(color='#B4413C', width=2, dash='dot'),
    hovertemplate='Price: %{y:.1f}¢/kWh<br>Hour: %{x}<extra></extra>',
    cliponaxis=False,
    yaxis='y2'
))

# Update layout with secondary y-axis
fig.update_layout(
    title='EPICS VPP 24h Energy Optimization',
    xaxis_title='Hour of Day',
    yaxis=dict(
        title='Power (kW)',
        side='left',
        range=[-20, 25]
    ),
    yaxis2=dict(
        title='SOC (%) / Price (¢)',
        side='right',
        overlaying='y',
        range=[0, 100]
    )
)

# Update x-axis
fig.update_xaxes(
    tickmode='linear',
    tick0=0,
    dtick=4,
    range=[-0.5, 23.5]
)

# Add zero line for power axis
fig.add_hline(y=0, line_dash="solid", line_color="rgba(0,0,0,0.3)", line_width=1)

# Save the chart
fig.write_image("epics_vpp_optimization.png")