"""
Streamlit Frontend for Personal Financial AI Assistant.
"""
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Optional

# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"

# Page configuration
st.set_page_config(
    page_title="Personal Finance AI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful design
st.markdown("""
<style>
    /* Main theme */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    }
    
    /* Cards */
    .metric-card {
        background: linear-gradient(145deg, #1e3a5f, #0d2137);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d9ff, #00ff88);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        color: #8892b0;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Insight cards */
    .insight-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
        border-left: 4px solid #00d9ff;
    }
    
    .insight-warning {
        border-left-color: #ff6b6b;
    }
    
    .insight-achievement {
        border-left-color: #00ff88;
    }
    
    /* Chat interface */
    .chat-message {
        padding: 12px 16px;
        border-radius: 12px;
        margin: 8px 0;
        max-width: 80%;
    }
    
    .user-message {
        background: linear-gradient(135deg, #0077b6, #0096c7);
        margin-left: auto;
        color: white;
    }
    
    .assistant-message {
        background: rgba(255, 255, 255, 0.1);
        color: white;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #00d9ff, #0077b6);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(0, 217, 255, 0.4);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1b2a 0%, #1b263b 100%);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #e0e0e0 !important;
    }
</style>
""", unsafe_allow_html=True)


# API Helper functions
def api_get(endpoint: str, params: dict = None):
    """Make GET request to API."""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}", params=params, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


def api_post(endpoint: str, data: dict):
    """Make POST request to API."""
    try:
        response = requests.post(f"{API_BASE_URL}{endpoint}", json=data, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


def api_delete(endpoint: str):
    """Make DELETE request to API."""
    try:
        response = requests.delete(f"{API_BASE_URL}{endpoint}", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


# Sidebar navigation
st.sidebar.title("💰 Finance AI")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "💳 Transactions", "📊 Budgets", "🎯 Goals", "💬 Chat", "💡 Insights", "📋 Reports", "⚙️ Settings"],
    label_visibility="collapsed"
)


# Dashboard Page
if page == "🏠 Dashboard":
    st.title("📊 Financial Dashboard")
    st.markdown("---")
    
    # Get summary data and settings
    summary = api_get("/transactions/summary", {"period": "month"})
    user_settings = api_get("/settings/")
    
    # Use monthly_income from settings if set, otherwise use transaction income
    monthly_income = 0
    if user_settings and user_settings.get('monthly_income', 0) > 0:
        monthly_income = user_settings['monthly_income']
    elif summary:
        monthly_income = summary.get('total_income', 0)
    
    if summary:
        total_expenses = summary['total_expenses']
        net_savings = monthly_income - total_expenses
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="💵 Monthly Income",
                value=f"₹{monthly_income:,.0f}",
                delta="Set in Settings" if monthly_income == 0 else None
            )
        
        with col2:
            st.metric(
                label="💸 Expenses",
                value=f"₹{total_expenses:,.0f}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="💰 Net Savings",
                value=f"₹{net_savings:,.0f}",
                delta=f"{'↑' if net_savings > 0 else '↓'} {abs(net_savings/monthly_income*100):.1f}%" if monthly_income > 0 else None
            )
        
        with col4:
            savings_rate = (net_savings / monthly_income * 100) if monthly_income > 0 else 0
            st.metric(
                label="📈 Savings Rate",
                value=f"{savings_rate:.1f}%",
                delta="Good!" if savings_rate >= 20 else "Needs work"
            )
        
        st.markdown("---")
        
        # Charts row
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Spending by Category")
            if summary['category_breakdown']:
                df = pd.DataFrame([
                    {"Category": k, "Amount": v}
                    for k, v in summary['category_breakdown'].items()
                ])
                fig = px.pie(
                    df, values='Amount', names='Category',
                    color_discrete_sequence=px.colors.sequential.Plasma,
                    hole=0.4
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white'
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No spending data yet. Add some transactions!")
        
        with col2:
            st.subheader("Income vs Expenses")
            fig = go.Figure(data=[
                go.Bar(name='Income', x=['This Month'], y=[summary['total_income']], marker_color='#00ff88'),
                go.Bar(name='Expenses', x=['This Month'], y=[summary['total_expenses']], marker_color='#ff6b6b')
            ])
            fig.update_layout(
                barmode='group',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Quick insights
    st.markdown("---")
    st.subheader("💡 Quick Insights")
    
    insights = api_get("/insights", {"period": "month"})
    if insights and insights.get('insights'):
        for insight in insights['insights'][:3]:
            icon = "⚠️" if insight['type'] == 'warning' else "🎉" if insight['type'] == 'achievement' else "💡"
            st.markdown(f"""
            <div class="insight-card {'insight-warning' if insight['type'] == 'warning' else 'insight-achievement' if insight['type'] == 'achievement' else ''}">
                <strong>{icon} {insight['title']}</strong><br>
                {insight['description']}<br>
                <small style="color: #8892b0;">💡 {insight.get('recommendation', '')}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Add more transactions to generate insights!")


# Transactions Page
elif page == "💳 Transactions":
    st.title("💳 Transactions")
    st.markdown("---")
    
    # Add transaction form
    with st.expander("➕ Add New Transaction", expanded=False):
        with st.form("add_transaction"):
            col1, col2 = st.columns(2)
            
            with col1:
                amount = st.number_input("Amount (₹)", min_value=0.01, step=100.0)
                tx_type = st.selectbox("Type", ["debit", "credit"])
            
            with col2:
                description = st.text_input("Description")
                category = st.selectbox(
                    "Category (leave blank for AI classification)",
                    [""] + [
                        "Food & Dining", "Transport", "Shopping", "Bills & Utilities",
                        "Entertainment", "Healthcare", "Education", "Travel",
                        "Groceries", "Personal Care", "Investments", "Income", "Other"
                    ]
                )
            
            submitted = st.form_submit_button("Add Transaction")
            
            if submitted:
                # Validate required fields
                if not description or not description.strip():
                    st.error("Please enter a description")
                elif amount <= 0:
                    st.error("Amount must be greater than 0")
                else:
                    data = {
                        "amount": amount,
                        "description": description.strip(),
                        "transaction_type": tx_type,
                        "category": category if category else None,
                        "transaction_date": datetime.utcnow().isoformat()
                    }
                    result = api_post("/transactions/", data)
                    if result:
                        st.success(f"Transaction added! Category: {result['category']} (Confidence: {result.get('classification_confidence', 'N/A')})")
                        st.rerun()
    
    # Transaction list
    st.subheader("Recent Transactions")
    
    transactions = api_get("/transactions/", {"limit": 20})
    
    if transactions:
        for tx in transactions:
            col1, col2, col3, col4, col5 = st.columns([2, 3, 2, 2, 1])
            
            with col1:
                date_str = tx['transaction_date'][:10] if tx.get('transaction_date') else 'N/A'
                st.text(date_str)
            
            with col2:
                st.text(tx['description'][:30])
            
            with col3:
                st.text(tx.get('category', 'Uncategorized'))
            
            with col4:
                color = "green" if tx['transaction_type'] == 'credit' else "red"
                sign = "+" if tx['transaction_type'] == 'credit' else "-"
                st.markdown(f"<span style='color:{color}'>{sign}₹{tx['amount']:,.0f}</span>", unsafe_allow_html=True)
            
            with col5:
                if st.button("🗑️", key=f"del_{tx['id']}"):
                    api_delete(f"/transactions/{tx['id']}")
                    st.rerun()
    else:
        st.info("No transactions yet. Add your first transaction above!")


# Budgets Page
elif page == "📊 Budgets":
    st.title("📊 Budget Management")
    st.markdown("---")
    
    # Get budget overview
    overview = api_get("/budgets/overview")
    
    if overview:
        # Summary metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Allocated", f"₹{overview['total_allocated']:,.0f}")
        with col2:
            st.metric("Total Spent", f"₹{overview['total_spent']:,.0f}")
        with col3:
            remaining = overview['total_remaining']
            st.metric("Remaining", f"₹{remaining:,.0f}",
                     delta="On track" if remaining > 0 else "Over budget")
        
        st.markdown("---")
        
        # Budget bars
        st.subheader("Budget Status")
        
        for budget in overview.get('budgets', []):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                progress = min(budget['spent_amount'] / budget['allocated_amount'], 1.0) if budget['allocated_amount'] > 0 else 0
                color = "#00ff88" if progress < 0.8 else "#ffcc00" if progress < 1 else "#ff6b6b"
                
                st.markdown(f"**{budget['category']}**")
                st.progress(progress, text=f"₹{budget['spent_amount']:,.0f} / ₹{budget['allocated_amount']:,.0f}")
            
            with col2:
                remaining = budget['allocated_amount'] - budget['spent_amount']
                if remaining >= 0:
                    st.markdown(f"<span style='color:#00ff88'>₹{remaining:,.0f} left</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<span style='color:#ff6b6b'>₹{abs(remaining):,.0f} over</span>", unsafe_allow_html=True)
    
    # Add budget form
    st.markdown("---")
    with st.expander("➕ Add New Budget", expanded=False):
        with st.form("add_budget"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                category = st.selectbox("Category", [
                    "Food & Dining", "Transport", "Shopping", "Bills & Utilities",
                    "Entertainment", "Healthcare", "Education", "Travel",
                    "Groceries", "Personal Care", "Other"
                ])
            
            with col2:
                allocated = st.number_input("Monthly Budget (₹)", min_value=100, step=500)
            
            with col3:
                period = datetime.utcnow().strftime("%Y-%m")
                st.text_input("Period", value=period, disabled=True)
            
            if st.form_submit_button("Create Budget"):
                result = api_post("/budgets/", {
                    "category": category,
                    "allocated_amount": allocated,
                    "period": period
                })
                if result:
                    st.success("Budget created!")
                    st.rerun()


# Goals Page
elif page == "🎯 Goals":
    st.title("🎯 Financial Goals")
    st.markdown("---")
    
    # Get goals
    goals = api_get("/goals/")
    
    if goals:
        for goal in goals:
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    st.markdown(f"### {goal['name']}")
                    progress = goal['progress_percentage'] / 100
                    st.progress(progress, text=f"₹{goal['current_amount']:,.0f} / ₹{goal['target_amount']:,.0f} ({goal['progress_percentage']:.1f}%)")
                    
                    if goal.get('target_date'):
                        days = goal.get('days_remaining')
                        st.caption(f"🗓️ Target: {goal['target_date'][:10]} ({days} days remaining)" if days else "")
                    
                    if goal.get('on_track') is not None:
                        status = "✅ On track" if goal['on_track'] else "⚠️ Behind schedule"
                        st.caption(status)
                
                with col2:
                    with st.form(f"contrib_{goal['id']}"):
                        amount = st.number_input("Add", min_value=0, step=100, key=f"amount_{goal['id']}")
                        if st.form_submit_button("💰"):
                            if amount > 0:
                                api_post(f"/goals/{goal['id']}/contribute", {"amount": amount})
                                st.rerun()
                
                st.markdown("---")
    else:
        st.info("No goals yet. Create your first goal!")
    
    # Add goal form
    with st.expander("➕ Create New Goal", expanded=False):
        with st.form("add_goal"):
            name = st.text_input("Goal Name (e.g., 'Emergency Fund', 'Vacation')")
            col1, col2 = st.columns(2)
            
            with col1:
                target = st.number_input("Target Amount (₹)", min_value=1000, step=5000)
                current = st.number_input("Starting Amount (₹)", min_value=0, step=1000)
            
            with col2:
                target_date = st.date_input("Target Date", value=datetime.now() + timedelta(days=365))
                description = st.text_area("Description (optional)")
            
            if st.form_submit_button("Create Goal"):
                result = api_post("/goals/", {
                    "name": name,
                    "target_amount": target,
                    "current_amount": current,
                    "target_date": datetime.combine(target_date, datetime.min.time()).isoformat(),
                    "description": description
                })
                if result:
                    st.success("Goal created!")
                    st.rerun()


# Chat Page
elif page == "💬 Chat":
    st.title("💬 Financial Assistant")
    st.markdown("Ask me anything about your finances!")
    st.markdown("---")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about your finances..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = api_post("/chat/", {"message": prompt})
                
                if response:
                    answer = response.get('response', 'Sorry, I could not process that.')
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                    # Show suggestions
                    if response.get('suggestions'):
                        st.markdown("---")
                        st.caption("Suggested questions:")
                        for suggestion in response['suggestions'][:3]:
                            st.caption(f"• {suggestion}")
                else:
                    st.error("Failed to get response. Please try again.")
    
    # Quick actions
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Quick Questions")
    quick_questions = [
        "How much did I spend this month?",
        "Am I on budget?",
        "What's my savings rate?",
        "Show spending by category"
    ]
    for q in quick_questions:
        if st.sidebar.button(q, key=f"quick_{q}"):
            st.session_state.messages.append({"role": "user", "content": q})
            st.rerun()


# Insights Page
elif page == "💡 Insights":
    st.title("💡 AI Insights")
    st.markdown("Personalized financial insights powered by AI")
    st.markdown("---")
    
    period = st.radio("Analysis Period", ["month", "week"], horizontal=True)
    
    insights = api_get("/insights/", {"period": period})
    
    if insights and insights.get('insights'):
        for insight in insights['insights']:
            icon_map = {
                "warning": "⚠️",
                "achievement": "🎉",
                "trend": "📈",
                "opportunity": "💡",
                "anomaly": "🔍"
            }
            icon = icon_map.get(insight['type'], "💡")
            
            with st.container():
                st.markdown(f"### {icon} {insight['title']}")
                st.markdown(insight['description'])
                
                col1, col2 = st.columns(2)
                with col1:
                    st.caption(f"📊 Impact Score: {insight['impact_score']}/10")
                with col2:
                    st.caption(f"🎯 Confidence: {insight['confidence']*100:.0f}%")
                
                if insight.get('recommendation'):
                    st.info(f"💡 **Recommendation:** {insight['recommendation']}")
                
                with st.expander("How did we derive this?"):
                    st.markdown(insight.get('explanation', 'Analysis based on your transaction data.'))
                
                st.markdown("---")
    else:
        st.info("Add more transactions to generate personalized insights!")
        st.markdown("""
        **Tips to get better insights:**
        - Add at least 10 transactions
        - Include transactions from different categories
        - Set up budgets for comparison
        """)

# Reports Page
elif page == "📋 Reports":
    st.title("📋 Financial Reports")
    st.markdown("Weekly reports, monthly analysis, and spending predictions")
    st.markdown("---")
    
    report_tab = st.radio("Report Type", ["📅 Weekly Report", "📆 Monthly Report", "🔮 Predictions"], horizontal=True)
    st.markdown("---")
    
    # ── Weekly Report ──
    if report_tab == "📅 Weekly Report":
        weekly = api_get("/reports/weekly")
        
        if weekly:
            # Header metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("💸 Total Spent", f"₹{weekly['total_spent']:,.0f}")
            with col2:
                st.metric("📉 Last Week", f"₹{weekly['prev_week_total']:,.0f}")
            with col3:
                delta_color = "inverse" if weekly['change_pct'] > 0 else "normal"
                st.metric("📈 Change", f"{weekly['change_pct']:+.1f}%", delta=f"vs last week", delta_color=delta_color)
            with col4:
                st.metric("📝 Transactions", weekly['transaction_count'])
            
            st.markdown("---")
            
            # Daily spending chart
            col_chart, col_cat = st.columns([3, 2])
            
            with col_chart:
                st.subheader("📊 Daily Spending")
                if weekly['daily_spending']:
                    daily_df = pd.DataFrame(
                        list(weekly['daily_spending'].items()),
                        columns=['Day', 'Amount']
                    )
                    fig = px.bar(
                        daily_df, x='Day', y='Amount',
                        title='Daily Spending (Last 7 Days)',
                        color='Amount',
                        color_continuous_scale='blues'
                    )
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='#e0e0e0'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with col_cat:
                st.subheader("🎯 By Category")
                if weekly['category_breakdown']:
                    cat_df = pd.DataFrame(
                        list(weekly['category_breakdown'].items()),
                        columns=['Category', 'Amount']
                    ).sort_values('Amount', ascending=False)
                    fig = px.pie(
                        cat_df, values='Amount', names='Category',
                        hole=0.4
                    )
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#e0e0e0',
                        showlegend=True
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            # Top expenses
            if weekly['top_expenses']:
                st.subheader("💰 Top Expenses This Week")
                for i, exp in enumerate(weekly['top_expenses'], 1):
                    st.markdown(f"**{i}.** {exp['description']} — ₹{exp['amount']:,.0f} ({exp['category']}) on {exp['date']}")
        else:
            st.info("No data for weekly report. Add some transactions first!")
    
    # ── Monthly Report ──
    elif report_tab == "📆 Monthly Report":
        monthly = api_get("/reports/monthly")
        
        if monthly:
            st.subheader(f"📆 {monthly['period']}")
            
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("💵 Income", f"₹{monthly['income']:,.0f}")
            with col2:
                st.metric("💸 Expenses", f"₹{monthly['expenses']:,.0f}")
            with col3:
                st.metric("💰 Savings", f"₹{monthly['savings']:,.0f}", delta=f"{monthly['savings_rate']:.1f}%")
            with col4:
                delta_color = "inverse" if monthly['expense_change_pct'] > 0 else "normal"
                st.metric("📈 vs Last Month", f"{monthly['expense_change_pct']:+.1f}%", delta_color=delta_color)
            
            st.markdown("---")
            
            # Category breakdown and comparison
            col_pie, col_compare = st.columns(2)
            
            with col_pie:
                st.subheader("🎯 Spending by Category")
                if monthly['category_breakdown']:
                    cat_df = pd.DataFrame(
                        list(monthly['category_breakdown'].items()),
                        columns=['Category', 'Amount']
                    ).sort_values('Amount', ascending=False)
                    fig = px.pie(cat_df, values='Amount', names='Category', hole=0.4)
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#e0e0e0'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with col_compare:
                st.subheader("📊 Month-over-Month Comparison")
                if monthly['category_comparison']:
                    comparison_data = []
                    for cat, vals in monthly['category_comparison'].items():
                        comparison_data.append({
                            'Category': cat,
                            'This Month': vals['current'],
                            'Last Month': vals['previous'],
                            'Change': f"{vals['change_pct']:+.1f}%"
                        })
                    comp_df = pd.DataFrame(comparison_data)
                    st.dataframe(comp_df, use_container_width=True, hide_index=True)
            
            # Top expenses
            if monthly['top_expenses']:
                st.markdown("---")
                st.subheader("💰 Top 5 Expenses")
                for i, exp in enumerate(monthly['top_expenses'], 1):
                    st.markdown(f"**{i}.** {exp['description']} — ₹{exp['amount']:,.0f} ({exp['category']}) on {exp['date']}")
            
            # Budget status
            if monthly['budget_status']:
                st.markdown("---")
                st.subheader("🎯 Budget Status")
                for b in monthly['budget_status']:
                    pct = min(b['utilization_pct'], 100)
                    color = "red" if pct > 100 else "orange" if pct > 80 else "green"
                    st.markdown(f"**{b['category']}**: ₹{b['spent']:,.0f} / ₹{b['allocated']:,.0f}")
                    st.progress(pct / 100, text=f"{pct:.0f}% used")
        else:
            st.info("No data for monthly report. Add some transactions first!")
    
    # ── Predictions ──
    elif report_tab == "🔮 Predictions":
        prediction = api_get("/reports/prediction")
        
        if prediction:
            st.subheader("🔮 Next Month Spending Forecast")
            
            # Total prediction metric
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("💸 Predicted Spending", f"₹{prediction['total_predicted']:,.0f}")
            with col2:
                if prediction.get('monthly_income', 0) > 0:
                    st.metric("💵 Monthly Income", f"₹{prediction['monthly_income']:,.0f}")
                else:
                    st.metric("💵 Monthly Income", "Not Set")
            with col3:
                if prediction.get('predicted_savings') is not None:
                    st.metric("💰 Predicted Savings", f"₹{prediction['predicted_savings']:,.0f}",
                             delta=f"{prediction.get('predicted_savings_rate', 0):.1f}%")
                else:
                    st.metric("💰 Predicted Savings", "Set income first")
            
            st.markdown("---")
            
            # AI Narrative
            if prediction.get('narrative'):
                st.info(f"🧠 **AI Analysis:** {prediction['narrative']}")
            
            # Alerts
            if prediction.get('alerts'):
                for alert in prediction['alerts']:
                    st.warning(f"⚠️ {alert}")
            
            # Per-category predictions table
            st.markdown("---")
            st.subheader("📊 Category-wise Forecast")
            
            if prediction.get('predictions'):
                pred_data = []
                trends = prediction.get('trends', {})
                for cat, pred in prediction['predictions'].items():
                    trend = trends.get(cat, {})
                    pred_data.append({
                        'Category': cat,
                        'Predicted': f"₹{pred['predicted_amount']:,.0f}",
                        'Last Month': f"₹{pred['last_month']:,.0f}",
                        'Average': f"₹{pred['avg_amount']:,.0f}",
                        'Trend': f"{trend.get('icon', '➡️')} {trend.get('direction', 'stable').title()}",
                        'Change': f"{pred['change_pct']:+.1f}%"
                    })
                
                pred_df = pd.DataFrame(pred_data)
                st.dataframe(pred_df, use_container_width=True, hide_index=True)
            
            # Historical trend chart
            if prediction.get('historical_data'):
                st.markdown("---")
                st.subheader("📈 Historical Spending Trend")
                
                hist_data = []
                for month_data in prediction['historical_data']:
                    hist_data.append({
                        'Month': month_data['month'],
                        'Total Expenses': month_data['total_expenses']
                    })
                
                hist_df = pd.DataFrame(hist_data)
                fig = px.line(
                    hist_df, x='Month', y='Total Expenses',
                    markers=True,
                    title='Monthly Spending Trend'
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#e0e0e0'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Tips
            if prediction.get('tips'):
                st.markdown("---")
                st.subheader("💡 Smart Tips")
                for tip in prediction['tips']:
                    st.success(f"✅ {tip}")
        else:
            st.info("Not enough data for predictions. Add transactions over multiple months!")


# Settings Page
elif page == "⚙️ Settings":
    st.title("⚙️ Settings")
    st.markdown("Configure your financial profile")
    st.markdown("---")
    
    # Get current settings
    current_settings = api_get("/settings/")
    
    st.subheader("💵 Income Settings")
    st.markdown("Set your monthly income to accurately track savings and spending ratios.")
    
    with st.form("income_settings"):
        current_income = current_settings.get('monthly_income', 0) if current_settings else 0
        
        monthly_income = st.number_input(
            "Monthly Income (₹)",
            min_value=0.0,
            value=float(current_income),
            step=5000.0,
            help="Your monthly salary or expected income"
        )
        
        if st.form_submit_button("💾 Save Income"):
            result = api_post("/settings/income", {"monthly_income": monthly_income})
            if result:
                st.success(f"✅ Monthly income updated to ₹{monthly_income:,.0f}")
                st.rerun()
    
    if current_income > 0:
        st.markdown("---")
        st.subheader("📊 Quick Stats")
        
        summary = api_get("/transactions/summary", {"period": "month"})
        if summary:
            expenses = summary['total_expenses']
            savings = current_income - expenses
            savings_rate = (savings / current_income * 100) if current_income > 0 else 0
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Monthly Income", f"₹{current_income:,.0f}")
            with col2:
                st.metric("Expenses This Month", f"₹{expenses:,.0f}")
            with col3:
                st.metric("Savings", f"₹{savings:,.0f}", delta=f"{savings_rate:.1f}%")
    
    st.markdown("---")
    st.info("💡 **Tip:** Setting your income helps the AI provide better insights about your spending patterns and savings goals.")


# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align: center; color: #8892b0; font-size: 0.8rem;'>
    Personal Finance AI<br>
    v1.0.0<br>
    🔒 Your data stays local
</div>
""", unsafe_allow_html=True)
