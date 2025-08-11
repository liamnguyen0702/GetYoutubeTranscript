import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="US Market Valuation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        color: #333333;
    }
    .metric-card h4 {
        color: #1f77b4;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    .metric-card h2 {
        color: #333333;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .metric-card p {
        color: #666666;
        margin: 0;
    }
    .risk-high {
        border-left-color: #ff4444 !important;
        background-color: #fff0f0;
    }
    .risk-high h4 {
        color: #ff4444 !important;
    }
    .risk-medium {
        border-left-color: #ffaa00 !important;
        background-color: #fff8e1;
    }
    .risk-medium h4 {
        color: #ffaa00 !important;
    }
    .risk-low {
        border-left-color: #00aa00 !important;
        background-color: #f0fff0;
    }
    .risk-low h4 {
        color: #00aa00 !important;
    }
</style>
""", unsafe_allow_html=True)

# Data generation functions
@st.cache_data
def generate_sample_data():
    """Generate sample data for all charts"""
    dates = pd.date_range(start='1990-01-01', end='2025-07-01', freq='Q')
    
    # Historical data with realistic trends
    np.random.seed(42)
    
    # Create more realistic trending data
    n_points = len(dates)
    time_trend = np.linspace(0, 1, n_points)
    
    # Market Cap/M2: Should show clear upward trend with bubbles
    market_cap_m2_base = 1.0 + time_trend * 1.5  # Base trend from 1.0 to 2.5
    market_cap_m2_noise = np.random.normal(0, 0.1, n_points)
    market_cap_m2 = market_cap_m2_base + market_cap_m2_noise
    
    # Add bubble periods
    bubble_1999_2001 = ((dates >= '1999-01-01') & (dates <= '2001-12-31'))
    bubble_2020_2022 = ((dates >= '2020-01-01') & (dates <= '2022-12-31'))
    
    market_cap_m2[bubble_1999_2001] *= 1.8  # Dot-com bubble
    market_cap_m2[bubble_2020_2022] *= 1.4  # COVID bubble
    
    data = {
        'date': dates,
        'market_cap_m2': np.clip(market_cap_m2, 0.5, 4.0),
        'us_global_share': np.clip(45 + time_trend * 20 + np.random.normal(0, 2, n_points), 30, 75),
        'earnings_yield': np.random.normal(4.5, 1.5, n_points),
        'bond_yield': np.random.normal(4.0, 2.0, n_points),
        'pe_ratio': np.clip(15 + time_trend * 10 + np.random.normal(0, 3, n_points), 8, 50),
        'corporate_profits_gdp': np.clip(8 + time_trend * 4 + np.random.normal(0, 1, n_points), 5, 15),
        'market_cap_gdp': np.clip(60 + time_trend * 120 + np.random.normal(0, 20, n_points), 50, 250),
        'pb_ratio': np.clip(2.0 + time_trend * 2.5 + np.random.normal(0, 0.5, n_points), 1.0, 6.0),
        'cape_ratio': np.clip(15 + time_trend * 20 + np.random.normal(0, 5, n_points), 10, 45)
    }
    
    df = pd.DataFrame(data)
    
    # Additional bubble effects for other metrics
    bubble_1999_2001 = (df['date'] >= '1999-01-01') & (df['date'] <= '2001-12-31')
    bubble_2020_2022 = (df['date'] >= '2020-01-01') & (df['date'] <= '2022-12-31')
    
    # Apply bubble effects
    df.loc[bubble_1999_2001, 'us_global_share'] += 8
    df.loc[bubble_1999_2001, 'pe_ratio'] *= 1.6
    df.loc[bubble_1999_2001, 'market_cap_gdp'] *= 1.4
    df.loc[bubble_1999_2001, 'pb_ratio'] *= 1.5
    df.loc[bubble_1999_2001, 'cape_ratio'] *= 1.4
    
    df.loc[bubble_2020_2022, 'us_global_share'] += 5
    df.loc[bubble_2020_2022, 'pe_ratio'] *= 1.3
    df.loc[bubble_2020_2022, 'market_cap_gdp'] *= 1.2
    df.loc[bubble_2020_2022, 'pb_ratio'] *= 1.3
    df.loc[bubble_2020_2022, 'cape_ratio'] *= 1.2
    
    # Final clipping to ensure realistic ranges
    df['us_global_share'] = np.clip(df['us_global_share'], 30, 75)
    df['pe_ratio'] = np.clip(df['pe_ratio'], 8, 50)
    df['corporate_profits_gdp'] = np.clip(df['corporate_profits_gdp'], 5, 15)
    df['market_cap_gdp'] = np.clip(df['market_cap_gdp'], 50, 250)
    df['pb_ratio'] = np.clip(df['pb_ratio'], 1.0, 6.0)
    df['cape_ratio'] = np.clip(df['cape_ratio'], 10, 45)
    
    return df

@st.cache_data
def get_current_metrics(df):
    """Get current metrics and risk levels"""
    latest = df.iloc[-1]
    
    metrics = {
        'Market Cap/M2': {
            'value': latest['market_cap_m2'],
            'format': '.2f',
            'benchmark': 3.2,  # Dot-com peak
            'risk_level': 'High' if latest['market_cap_m2'] > 2.8 else 'Medium' if latest['market_cap_m2'] > 2.0 else 'Low'
        },
        'US Global Share': {
            'value': latest['us_global_share'],
            'format': '.1f%',
            'benchmark': 55.0,  # Dot-com peak
            'risk_level': 'High' if latest['us_global_share'] > 65 else 'Medium' if latest['us_global_share'] > 55 else 'Low'
        },
        'P/E Ratio': {
            'value': latest['pe_ratio'],
            'format': '.1fx',
            'benchmark': 45.0,  # Dot-com peak
            'risk_level': 'High' if latest['pe_ratio'] > 35 else 'Medium' if latest['pe_ratio'] > 25 else 'Low'
        },
        'Market Cap/GDP': {
            'value': latest['market_cap_gdp'],
            'format': '.0f%',
            'benchmark': 140.0,  # Dot-com peak
            'risk_level': 'High' if latest['market_cap_gdp'] > 180 else 'Medium' if latest['market_cap_gdp'] > 120 else 'Low'
        },
        'P/B Ratio': {
            'value': latest['pb_ratio'],
            'format': '.1fx',
            'benchmark': 5.2,  # Dot-com peak
            'risk_level': 'High' if latest['pb_ratio'] > 4.5 else 'Medium' if latest['pb_ratio'] > 3.5 else 'Low'
        }
    }
    
    return metrics

def create_chart(df, y_col, title, y_title, benchmark=None, format_type='number'):
    """Create a standardized chart"""
    fig = go.Figure()
    
    # Add main line
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df[y_col],
        mode='lines',
        name='Current Value',
        line=dict(color='#1f77b4', width=2),
        hovertemplate=f'<b>Date:</b> %{{x}}<br><b>{y_title}:</b> %{{y}}<extra></extra>'
    ))
    
    # Add benchmark line if provided
    if benchmark:
        fig.add_hline(
            y=benchmark,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Dot-com Peak ({benchmark})",
            annotation_position="top right"
        )
    
    # Add current value annotation
    current_value = df[y_col].iloc[-1]
    fig.add_annotation(
        x=df['date'].iloc[-1],
        y=current_value,
        text=f"Current: {current_value:.1f}",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#1f77b4",
        bgcolor="white",
        bordercolor="#1f77b4"
    )
    
    fig.update_layout(
        title=dict(text=title, x=0.5, font=dict(size=16)),
        xaxis_title="Date",
        yaxis_title=y_title,
        hovermode='x unified',
        showlegend=False,
        height=400,
        margin=dict(l=50, r=50, t=50, b=50)
    )
    
    return fig

def create_yield_comparison_chart(df):
    """Create earnings yield vs bond yield comparison"""
    fig = go.Figure()
    
    # Add earnings yield line
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['earnings_yield'],
        mode='lines',
        name='Earnings Yield (S&P 500)',
        line=dict(color='#1f77b4', width=3),
        hovertemplate='<b>Date:</b> %{x}<br><b>Earnings Yield:</b> %{y:.2f}%<extra></extra>'
    ))
    
    # Add bond yield line
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['bond_yield'],
        mode='lines',
        name='10Y Treasury Yield',
        line=dict(color='#ff7f0e', width=3),
        hovertemplate='<b>Date:</b> %{x}<br><b>Bond Yield:</b> %{y:.2f}%<extra></extra>'
    ))
    
    # Add yield gap as filled area
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['earnings_yield'] - df['bond_yield'],
        mode='lines',
        name='Yield Gap (E.Y. - Bond)',
        line=dict(color='rgba(0,0,0,0)'),
        fill='tonexty',
        fillcolor='rgba(50, 205, 50, 0.3)',
        hovertemplate='<b>Date:</b> %{x}<br><b>Yield Gap:</b> %{y:.2f}%<extra></extra>'
    ))
    
    # Add zero line for yield gap reference
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray",
        line_width=1,
        annotation_text="Zero Gap",
        annotation_position="bottom right"
    )
    
    # Add current values annotations
    current_earnings_yield = df['earnings_yield'].iloc[-1]
    current_bond_yield = df['bond_yield'].iloc[-1]
    current_gap = current_earnings_yield - current_bond_yield
    
    fig.add_annotation(
        x=df['date'].iloc[-1],
        y=current_earnings_yield,
        text=f"E.Y.: {current_earnings_yield:.1f}%",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#1f77b4",
        bgcolor="white",
        bordercolor="#1f77b4",
        yshift=10
    )
    
    fig.add_annotation(
        x=df['date'].iloc[-1],
        y=current_bond_yield,
        text=f"Bond: {current_bond_yield:.1f}%",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#ff7f0e",
        bgcolor="white",
        bordercolor="#ff7f0e",
        yshift=-10
    )
    
    # Color-code the gap annotation
    gap_color = "red" if current_gap < 0 else "green"
    gap_text = f"Gap: {current_gap:+.1f}%"
    
    fig.add_annotation(
        x=df['date'].iloc[-5],  # Slightly to the left
        y=current_gap,
        text=gap_text,
        showarrow=True,
        arrowhead=2,
        arrowcolor=gap_color,
        bgcolor="white",
        bordercolor=gap_color,
        font=dict(color=gap_color, size=12)
    )
    
    fig.update_layout(
        title=dict(text="Earnings Yield vs Bond Yield Comparison", x=0.5, font=dict(size=16)),
        xaxis_title="Date",
        yaxis_title="Yield (%)",
        hovermode='x unified',
        height=400,
        margin=dict(l=50, r=50, t=50, b=50),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        showlegend=True
    )
    
    # Improve y-axis formatting
    fig.update_layout(yaxis=dict(tickformat='.1f', ticksuffix='%'))
    
    return fig

# Main dashboard
def main():
    # Header
    st.markdown('<h1 class="main-header">📊 US Market Valuation Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("*Based on analysis from Vietnamese Economic Roundtable Discussion*")
    
    # Load data
    df = generate_sample_data()
    current_metrics = get_current_metrics(df)
    
    # Sidebar controls
    st.sidebar.header("🎛️ Controls")
    
    # Date range selector
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(df['date'].min().date(), df['date'].max().date()),
        min_value=df['date'].min().date(),
        max_value=df['date'].max().date()
    )
    
    # Filter data based on date range
    if len(date_range) == 2:
        mask = (df['date'].dt.date >= date_range[0]) & (df['date'].dt.date <= date_range[1])
        df_filtered = df[mask].copy()
    else:
        df_filtered = df.copy()
    
    # Overview metrics
    st.header("🎯 Current Market Overview")
    
    cols = st.columns(5)
    for i, (metric_name, metric_data) in enumerate(current_metrics.items()):
        with cols[i]:
            risk_class = f"risk-{metric_data['risk_level'].lower()}"
            
            if metric_data['format'].endswith('%'):
                display_value = f"{metric_data['value']:.1f}%"
            elif metric_data['format'].endswith('x'):
                display_value = f"{metric_data['value']:.1f}x"
            else:
                display_value = f"{metric_data['value']:.2f}"
            
            st.markdown(f"""
            <div class="metric-card {risk_class}">
                <h4>{metric_name}</h4>
                <h2>{display_value}</h2>
                <p>Risk: <b>{metric_data['risk_level']}</b></p>
            </div>
            """, unsafe_allow_html=True)
    
    # Portfolio Allocation Charts
    st.header("📈 Portfolio Allocation Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig1 = create_chart(df_filtered, 'market_cap_m2', 'Market Cap / M2', 'Ratio', benchmark=3.2)
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        fig2 = create_chart(df_filtered, 'us_global_share', 'US Global Market Share', 'Percentage (%)', benchmark=55.0)
        st.plotly_chart(fig2, use_container_width=True)
    
    with col3:
        fig3 = create_yield_comparison_chart(df_filtered)
        st.plotly_chart(fig3, use_container_width=True)
    
    # Earnings-Based Metrics
    st.header("💰 Earnings-Based Metrics")
    col4, col5, col6 = st.columns(3)
    
    with col4:
        fig4 = create_chart(df_filtered, 'pe_ratio', 'S&P 500 P/E Ratio', 'P/E Ratio', benchmark=45.0)
        st.plotly_chart(fig4, use_container_width=True)
    
    with col5:
        fig5 = create_chart(df_filtered, 'corporate_profits_gdp', 'Corporate Profits / GDP', 'Percentage (%)', benchmark=11.5)
        st.plotly_chart(fig5, use_container_width=True)
    
    with col6:
        fig6 = create_chart(df_filtered, 'market_cap_gdp', 'Market Cap / GDP (Buffett Indicator)', 'Percentage (%)', benchmark=140.0)
        st.plotly_chart(fig6, use_container_width=True)
    
    # Book Value & Additional Metrics
    st.header("📊 Book Value & Additional Metrics")
    col7, col8, col9 = st.columns(3)
    
    with col7:
        fig7 = create_chart(df_filtered, 'pb_ratio', 'P/B Ratio', 'P/B Ratio', benchmark=5.2)
        st.plotly_chart(fig7, use_container_width=True)
    
    with col8:
        fig8 = create_chart(df_filtered, 'cape_ratio', 'CAPE Ratio (Shiller P/E)', 'CAPE Ratio', benchmark=44.0)
        st.plotly_chart(fig8, use_container_width=True)
    
    with col9:
        # Risk Assessment Chart
        risk_scores = []
        risk_labels = []
        
        for metric_name, metric_data in current_metrics.items():
            if metric_data['risk_level'] == 'High':
                risk_scores.append(3)
            elif metric_data['risk_level'] == 'Medium':
                risk_scores.append(2)
            else:
                risk_scores.append(1)
            risk_labels.append(metric_name)
        
        fig9 = go.Figure(data=go.Bar(
            x=risk_labels,
            y=risk_scores,
            marker_color=['red' if score == 3 else 'orange' if score == 2 else 'green' for score in risk_scores]
        ))
        
        fig9.update_layout(
            title=dict(text="Risk Assessment Summary", x=0.5, font=dict(size=16)),
            xaxis_title="Metrics",
            yaxis_title="Risk Level",
            yaxis=dict(tickmode='array', tickvals=[1, 2, 3], ticktext=['Low', 'Medium', 'High']),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        st.plotly_chart(fig9, use_container_width=True)
    
    # Analysis Summary
    st.header("📋 Analysis Summary")
    
    high_risk_count = sum(1 for m in current_metrics.values() if m['risk_level'] == 'High')
    medium_risk_count = sum(1 for m in current_metrics.values() if m['risk_level'] == 'Medium')
    
    if high_risk_count >= 3:
        overall_risk = "🔴 HIGH RISK"
        risk_message = "Market is significantly overvalued. Consider reducing exposure."
    elif high_risk_count + medium_risk_count >= 3:
        overall_risk = "🟡 MEDIUM RISK"
        risk_message = "Market shows elevated valuation levels. Exercise caution."
    else:
        overall_risk = "🟢 LOW RISK"
        risk_message = "Market valuation appears reasonable."
    
    st.markdown(f"""
    ### Overall Market Risk: {overall_risk}
    
    **Assessment**: {risk_message}
    
    **Key Findings**:
    - {high_risk_count} metrics at HIGH risk level
    - {medium_risk_count} metrics at MEDIUM risk level
    - {5 - high_risk_count - medium_risk_count} metrics at LOW risk level
    
    **Recommendation**: Based on the analysis from the Vietnamese Economic Roundtable, 
    the US market is showing signs of overvaluation similar to historical bubble periods. 
    Investors should consider taking profits and maintaining defensive positions.
    """)
    
    # Data export
    st.sidebar.header("📥 Export Data")
    if st.sidebar.button("Download Data as CSV"):
        csv = df_filtered.to_csv(index=False)
        st.sidebar.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"us_market_valuation_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    **Data Sources**: Sample data for demonstration purposes  
    **Last Updated**: {}  
    **Disclaimer**: This dashboard is for educational purposes only. Not financial advice.
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

if __name__ == "__main__":
    main()