"""
Interactive Tax-Optimized Portfolio Rebalancer
===============================================

Streamlit web app that demonstrates tax savings in real-time.
Perfect for live demos in wealth management interviews.

Author: Zehraan Sheikh
Run: streamlit run tax_optimizer_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# Page config
st.set_page_config(
    page_title="Tax-Optimized Rebalancing",
    page_icon="💰",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-positive {
        font-size: 2rem;
        color: #28a745;
        font-weight: bold;
    }
    .metric-negative {
        font-size: 2rem;
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<p class="main-header">💰 Tax-Optimized Portfolio Rebalancer</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Demonstrating how to save clients thousands in taxes</p>', unsafe_allow_html=True)

# Sidebar - Client Inputs
st.sidebar.header("Client Profile")

portfolio_value = st.sidebar.number_input(
    "Portfolio Value ($)",
    min_value=100000,
    max_value=10000000,
    value=500000,
    step=50000,
    help="Total portfolio value across all accounts"
)

marginal_rate = st.sidebar.slider(
    "Marginal Tax Rate (%)",
    min_value=30.0,
    max_value=55.0,
    value=53.5,
    step=0.5,
    help="Top marginal tax rate in their province (Ontario: 53.5%)"
)

st.sidebar.markdown("---")
st.sidebar.header("Portfolio Composition")

# Account breakdown
tfsa_pct = st.sidebar.slider("TFSA (%)", 0, 100, 20, 5)
rrsp_pct = st.sidebar.slider("RRSP (%)", 0, 100, 40, 5)
nonreg_pct = 100 - tfsa_pct - rrsp_pct

st.sidebar.metric("Non-Registered (%)", f"{nonreg_pct}%")

# Main content
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Current Portfolio Holdings")
    
    # Sample portfolio data
    holdings_data = {
        'Ticker': ['XGRO', 'VCN', 'XBB', 'VUN', 'VEQT', 'ZAG', 'XIC'],
        'Account': ['TFSA', 'TFSA', 'RRSP', 'RRSP', 'Non-Reg', 'Non-Reg', 'Non-Reg'],
        'Market Value': [
            portfolio_value * tfsa_pct/100 * 0.6,
            portfolio_value * tfsa_pct/100 * 0.4,
            portfolio_value * rrsp_pct/100 * 0.4,
            portfolio_value * rrsp_pct/100 * 0.6,
            portfolio_value * nonreg_pct/100 * 0.50,
            portfolio_value * nonreg_pct/100 * 0.30,
            portfolio_value * nonreg_pct/100 * 0.20,
        ],
        'Cost Basis': [
            portfolio_value * tfsa_pct/100 * 0.6 * 0.88,  # 12% gain
            portfolio_value * tfsa_pct/100 * 0.4 * 0.92,  # 8% gain
            portfolio_value * rrsp_pct/100 * 0.4 * 1.03,  # 3% loss
            portfolio_value * rrsp_pct/100 * 0.6 * 0.85,  # 15% gain
            portfolio_value * nonreg_pct/100 * 0.50 * 0.89, # 11% gain
            portfolio_value * nonreg_pct/100 * 0.30 * 1.08, # 8% LOSS ← Harvest!
            portfolio_value * nonreg_pct/100 * 0.20 * 1.05, # 5% LOSS ← Harvest!
        ]
    }
    
    df = pd.DataFrame(holdings_data)
    df['Unrealized Gain/Loss'] = df['Market Value'] - df['Cost Basis']
    df['Gain/Loss %'] = ((df['Market Value'] - df['Cost Basis']) / df['Cost Basis'] * 100).round(1)
    
    # Format for display
    display_df = df.copy()
    display_df['Market Value'] = display_df['Market Value'].apply(lambda x: f"${x:,.0f}")
    display_df['Unrealized Gain/Loss'] = display_df['Unrealized Gain/Loss'].apply(
        lambda x: f"${x:,.0f}" if x >= 0 else f"-${abs(x):,.0f}"
    )
    display_df['Gain/Loss %'] = display_df['Gain/Loss %'].apply(lambda x: f"{x:+.1f}%")
    
    st.dataframe(display_df[['Ticker', 'Account', 'Market Value', 'Unrealized Gain/Loss', 'Gain/Loss %']], 
                 use_container_width=True)
    
    # Highlight losses
    losses = df[df['Unrealized Gain/Loss'] < 0]
    if len(losses) > 0:
        st.info(f"🎯 **Tax-Loss Harvesting Opportunities Identified:** {len(losses)} positions with losses")

with col2:
    st.subheader("📈 Portfolio Allocation")
    
    # Pie chart of holdings
    fig = px.pie(
        df,
        values='Market Value',
        names='Ticker',
        title=f'Current Allocation (${portfolio_value:,.0f})',
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True)

# Rebalancing section
st.markdown("---")
st.header("⚖️ Rebalancing Analysis")

# Target allocation sliders
st.subheader("Set Target Allocation")
col1, col2, col3 = st.columns(3)

# Simplified target (just show concept)
rebalance_type = st.radio(
    "Rebalancing Scenario:",
    ["Conservative (70/30)", "Balanced (60/40)", "Aggressive (80/20)", "Custom"],
    horizontal=True
)

# Calculate tax impact
st.markdown("---")
st.subheader("💡 Tax Impact Comparison")

# Calculations
cg_inclusion_rate = 0.50
effective_cg_rate = (marginal_rate / 100) * cg_inclusion_rate

# Naive approach: Sell proportionally from all accounts
naive_taxable_gains = df[(df['Account'] == 'Non-Reg') & (df['Unrealized Gain/Loss'] > 0)]['Unrealized Gain/Loss'].sum()
naive_tax = naive_taxable_gains * effective_cg_rate

# Optimized approach: Harvest losses, sell from registered accounts
taxable_losses = df[(df['Account'] == 'Non-Reg') & (df['Unrealized Gain/Loss'] < 0)]['Unrealized Gain/Loss'].sum()
tax_benefit_from_losses = abs(taxable_losses) * effective_cg_rate

# Optimized tax (harvest losses first, then use registered accounts)
optimized_tax = naive_tax - tax_benefit_from_losses

tax_savings = naive_tax - optimized_tax

# Display results
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Naive Rebalancing Tax",
        f"${naive_tax:,.0f}",
        delta=None,
        help="Tax bill if we rebalance without optimization"
    )

with col2:
    st.metric(
        "Optimized Rebalancing Tax",
        f"${optimized_tax:,.0f}",
        delta=f"-${tax_savings:,.0f}",
        delta_color="inverse",
        help="Tax bill with loss harvesting and account optimization"
    )

with col3:
    st.metric(
        "💰 TAX SAVINGS",
        f"${tax_savings:,.0f}",
        delta=f"{(tax_savings/portfolio_value)*100:.2f}% of portfolio",
        delta_color="normal",
        help="Money saved through tax-optimized rebalancing"
    )

# Visual comparison
st.markdown("---")
st.subheader("📊 Tax Impact Visualization")

comparison_data = {
    'Approach': ['Naive Rebalancing', 'Tax-Optimized Rebalancing'],
    'Tax Bill': [naive_tax, optimized_tax],
    'Tax Savings': [0, tax_savings]
}

fig = go.Figure()

fig.add_trace(go.Bar(
    name='Tax Bill',
    x=comparison_data['Approach'],
    y=comparison_data['Tax Bill'],
    marker_color=['#dc3545', '#28a745'],
    text=[f'${x:,.0f}' for x in comparison_data['Tax Bill']],
    textposition='outside'
))

fig.update_layout(
    title='Tax Impact Comparison',
    yaxis_title='Tax Bill ($)',
    showlegend=False,
    height=400
)

st.plotly_chart(fig, use_container_width=True)

# Strategy explanation
st.markdown("---")
st.subheader("🎯 Optimization Strategy")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Step 1: Tax-Loss Harvesting**")
    losses_df = df[(df['Account'] == 'Non-Reg') & (df['Unrealized Gain/Loss'] < 0)].copy()
    if len(losses_df) > 0:
        st.success(f"✅ Harvest {len(losses_df)} positions with losses")
        for _, row in losses_df.iterrows():
            loss_amount = abs(row['Unrealized Gain/Loss'])
            tax_benefit = loss_amount * effective_cg_rate
            st.write(f"- Sell **{row['Ticker']}**: Loss ${loss_amount:,.0f} → Tax benefit ${tax_benefit:,.0f}")
    else:
        st.info("No losses to harvest in taxable accounts")
    
    st.markdown("**Step 2: Sell from Registered Accounts**")
    st.success("✅ Sell from TFSA/RRSP (no tax impact)")
    st.write("- RRSP and TFSA sales are tax-free")
    st.write("- Use these accounts for rebalancing first")

with col2:
    st.markdown("**Step 3: Defer Taxable Gains**")
    gains_df = df[(df['Account'] == 'Non-Reg') & (df['Unrealized Gain/Loss'] > 0)].copy()
    if len(gains_df) > 0:
        st.warning(f"⚠️ Defer selling {len(gains_df)} positions with gains")
        for _, row in gains_df.iterrows():
            gain_amount = row['Unrealized Gain/Loss']
            tax_cost = gain_amount * effective_cg_rate
            st.write(f"- **{row['Ticker']}**: Gain ${gain_amount:,.0f} → Tax ${tax_cost:,.0f}")
        st.info("💡 Only sell these if absolutely necessary after using strategies 1 & 2")

# Long-term impact
st.markdown("---")
st.subheader("📈 Long-Term Impact")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Annual Impact (2 rebalances/year)**")
    annual_savings = tax_savings * 2
    st.metric("Annual Tax Savings", f"${annual_savings:,.0f}")
    
    st.markdown("**10-Year Cumulative Impact**")
    # Assume 7% return, compounded
    years = 10
    cumulative_savings = 0
    for year in range(years):
        cumulative_savings = (cumulative_savings + annual_savings) * 1.07
    
    st.metric("Total Savings (with reinvestment)", f"${cumulative_savings:,.0f}")
    st.caption(f"Assumes {annual_savings:,.0f}/year reinvested at 7% return")

with col2:
    st.markdown("**Advisor Value Proposition**")
    advisor_fee = portfolio_value * 0.01  # 1% fee
    
    st.metric("Typical 1% Advisory Fee", f"${advisor_fee:,.0f}/year")
    st.metric("Tax Savings Generated", f"${annual_savings:,.0f}/year")
    
    if annual_savings > advisor_fee:
        st.success(f"✅ Tax savings **EXCEED** advisory fees by ${(annual_savings - advisor_fee):,.0f}")
        st.info("💡 **Your value-add literally pays for itself**")
    else:
        st.info(f"Tax savings offset {(annual_savings/advisor_fee)*100:.0f}% of advisory fees")

# Footer
st.markdown("---")
st.markdown("""
### 💼 How This Demonstrates Value in Wealth Management

**For Clients:**
- Real, measurable tax savings (not just performance)
- Savings compound over time when reinvested
- Value that most advisors don't provide

**For You as an Advisor:**
- Technical differentiation (CFA + MSc + Tax expertise)
- Justifies advisory fees (savings > fees)
- Sophisticated service for HNW clients

**In Interviews:**
> "Most advisors focus on picking investments. I believe the bigger value is in implementation. 
> This tool demonstrates how strategic rebalancing saves clients thousands annually. 
> On a $500K portfolio, we're talking about $5-10K per year in tax savings. 
> Over a client's lifetime, that's $100-200K+ in additional wealth. 
> That's the type of value I want to deliver."

---

*Built by Zehraan Sheikh | MSc Financial Economics | CFA Level 1 Candidate*
""")

# Sidebar footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📚 About This Tool")
st.sidebar.info("""
This interactive tool demonstrates tax-optimized portfolio rebalancing for Canadian investors.

**Key Features:**
- Tax-loss harvesting
- Asset location optimization
- Canadian tax rules (RRSP/TFSA/Non-Reg)
- Real-time calculations

**Use Cases:**
- Client presentations
- Advisory practice
- Financial planning
- Interview demonstrations
""")
