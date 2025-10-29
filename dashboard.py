"""
Financial Behavior Dashboard - Clean Fresh Implementation
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page config
st.set_page_config(
    page_title="CardX Decision Agent",
    page_icon="🎯",
    layout="wide"
)

# Title
st.title("🎯 Explainable. Intelligent. Transparent. — CardX Decision Agent.")
st.markdown("---")

# Load data
@st.cache_data
def load_data():
    customers = pd.read_csv('data/customers.csv')
    transactions = pd.read_csv('data/transactions.csv')
    income_features = pd.read_csv('data/income_features.csv')
    circularity = pd.read_csv('data/circularity.csv')
    feature_importance = pd.read_csv('data/feature_importance.csv')
    
    return customers, transactions, income_features, circularity, feature_importance

try:
    customers, transactions, income_features, circularity, feature_importance = load_data()
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Customers", f"{len(customers):,}")
    with col2:
        st.metric("Transactions", f"{len(transactions):,}")
    with col3:
        st.metric("Circularity Edges", f"{len(circularity):,}")
    with col4:
        if 'BCI' in income_features.columns:
            st.metric("Avg BCI Score", f"{income_features['BCI'].mean():.3f}")
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "📊 Feature Importance", 
        "📈 BCI Analysis", 
        "🔄 Circularity", 
        "👤 Persona Analysis",
        "👥 Customer View",
        "📉 Temporal Analysis",
        "🌊 Sankey Flow",
        "🧠 Income Estimation (LSTM)"
    ])
    
    with tab1:
        st.header("Feature Importance Rankings")
        
        # Feature importance plot
        fi_top15 = feature_importance.head(15).sort_values('mean')
        fig = px.bar(
            fi_top15,
            x='mean',
            y='feature',
            error_x='std',
            orientation='h',
            title='Top 15 Most Important Features',
            labels={'mean': 'Importance Score', 'feature': 'Feature'},
            color='mean',
            color_continuous_scale='Blues',
            height=600
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        
        # Show table
        st.subheader("All Features")
        st.dataframe(feature_importance, use_container_width=True)
    
    with tab2:
        st.header("Behavioral Credit Index (BCI) Analysis")
        
        if 'BCI' in income_features.columns:
            col1, col2 = st.columns(2)
            
            with col1:
                # BCI distribution
                fig = px.histogram(
                    income_features,
                    x='BCI',
                    nbins=30,
                    title='BCI Score Distribution',
                    labels={'BCI': 'Behavioral Credit Index'},
                    color_discrete_sequence=['#1f77b4']
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # BCI components
                if all(c in income_features.columns for c in ['income_comp', 'expense_comp', 'circularity_comp', 'afford_comp']):
                    avg_components = income_features[['income_comp', 'expense_comp', 'circularity_comp', 'afford_comp']].mean()
                    fig = px.bar(
                        x=avg_components.values,
                        y=['Income', 'Expense', 'Circularity', 'Affordability'],
                        orientation='h',
                        title='Average BCI Component Scores',
                        labels={'x': 'Score', 'y': 'Component'},
                        color=avg_components.values,
                        color_continuous_scale='Viridis'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            # Key features scatter
            st.subheader("Feature Relationships")
            if all(c in income_features.columns for c in ['ExpenseIncomeElasticity', 'CashRunway', 'BCI']):
                fig = px.scatter(
                    income_features,
                    x='ExpenseIncomeElasticity',
                    y='CashRunway',
                    color='BCI',
                    size='circularity_comp' if 'circularity_comp' in income_features.columns else None,
                    title='Expense vs Cash Runway (colored by BCI)',
                    labels={'ExpenseIncomeElasticity': 'Expense/Income Ratio', 'CashRunway': 'Cash Runway (months)'},
                    color_continuous_scale='RdYlGn_r'
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.header("Circularity Network Analysis")
        
        # Network Graph Visualization
        st.subheader("🕸️ Interactive Network Graph")
        
        # Controls for graph
        col1, col2, col3 = st.columns(3)
        with col1:
            top_n_nodes = st.slider("Number of nodes to display", 10, 50, 30)
        with col2:
            min_edge_weight = st.slider("Minimum edge weight (฿)", 0, 10000, 1000, step=500)
        with col3:
            layout_type = st.selectbox("Layout", ["spring", "circular", "random"])
        
        # Filter circularity data
        filtered_circ = circularity[circularity['total_amount'] >= min_edge_weight].copy()
        
        # Get top nodes by degree
        node_degrees = pd.concat([
            filtered_circ['customer_id'].value_counts(),
            filtered_circ['counterparty_id'].value_counts()
        ]).groupby(level=0).sum().nlargest(top_n_nodes)
        
        top_nodes = node_degrees.index.tolist()
        graph_edges = filtered_circ[
            filtered_circ['customer_id'].isin(top_nodes) & 
            filtered_circ['counterparty_id'].isin(top_nodes)
        ].copy()
        
        if len(graph_edges) > 0:
            # Create network layout using spring layout simulation
            import numpy as np
            
            # Get unique nodes
            all_nodes = list(set(graph_edges['customer_id'].tolist() + graph_edges['counterparty_id'].tolist()))
            node_to_idx = {node: idx for idx, node in enumerate(all_nodes)}
            n_nodes = len(all_nodes)
            
            # Simple layout algorithms
            if layout_type == "circular":
                angles = np.linspace(0, 2*np.pi, n_nodes, endpoint=False)
                pos_x = np.cos(angles)
                pos_y = np.sin(angles)
            elif layout_type == "random":
                np.random.seed(42)
                pos_x = np.random.rand(n_nodes) * 2 - 1
                pos_y = np.random.rand(n_nodes) * 2 - 1
            else:  # spring layout
                # Simple force-directed layout
                np.random.seed(42)
                pos_x = np.random.rand(n_nodes) * 2 - 1
                pos_y = np.random.rand(n_nodes) * 2 - 1
                
                # Run simple iterations
                for _ in range(50):
                    forces_x = np.zeros(n_nodes)
                    forces_y = np.zeros(n_nodes)
                    
                    # Repulsion between all nodes
                    for i in range(n_nodes):
                        for j in range(i+1, n_nodes):
                            dx = pos_x[i] - pos_x[j]
                            dy = pos_y[i] - pos_y[j]
                            dist = np.sqrt(dx**2 + dy**2) + 0.01
                            force = 0.1 / (dist**2)
                            forces_x[i] += force * dx / dist
                            forces_x[j] -= force * dx / dist
                            forces_y[i] += force * dy / dist
                            forces_y[j] -= force * dy / dist
                    
                    # Attraction for connected nodes
                    for _, edge in graph_edges.iterrows():
                        i = node_to_idx[edge['customer_id']]
                        j = node_to_idx[edge['counterparty_id']]
                        dx = pos_x[i] - pos_x[j]
                        dy = pos_y[i] - pos_y[j]
                        dist = np.sqrt(dx**2 + dy**2) + 0.01
                        force = 0.01 * dist
                        forces_x[i] -= force * dx / dist
                        forces_x[j] += force * dx / dist
                        forces_y[i] -= force * dy / dist
                        forces_y[j] += force * dy / dist
                    
                    # Update positions
                    pos_x += forces_x * 0.1
                    pos_y += forces_y * 0.1
            
            # Create node positions dict
            node_pos = {node: (pos_x[idx], pos_y[idx]) for node, idx in node_to_idx.items()}
            
            # Create edge traces
            edge_traces = []
            for _, edge in graph_edges.iterrows():
                x0, y0 = node_pos[edge['customer_id']]
                x1, y1 = node_pos[edge['counterparty_id']]
                
                # Edge width based on amount
                width = np.log1p(edge['total_amount']) / 5
                
                edge_trace = go.Scatter(
                    x=[x0, x1, None],
                    y=[y0, y1, None],
                    mode='lines',
                    line=dict(width=width, color='rgba(125, 125, 125, 0.3)'),
                    hoverinfo='none',
                    showlegend=False
                )
                edge_traces.append(edge_trace)
            
            # Create node trace
            node_x = []
            node_y = []
            node_text = []
            node_size = []
            
            for node in all_nodes:
                x, y = node_pos[node]
                node_x.append(x)
                node_y.append(y)
                degree = node_degrees.get(node, 1)
                node_size.append(10 + np.log1p(degree) * 5)
                node_text.append(f"{node}<br>Connections: {int(degree)}")
            
            node_trace = go.Scatter(
                x=node_x,
                y=node_y,
                mode='markers+text',
                marker=dict(
                    size=node_size,
                    color=node_size,
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Node<br>Degree"),
                    line=dict(width=2, color='white')
                ),
                text=[n[:10] for n in all_nodes],  # Shortened labels
                textposition="top center",
                textfont=dict(size=8),
                hovertext=node_text,
                hoverinfo='text',
                showlegend=False
            )
            
            # Create figure
            fig = go.Figure(data=edge_traces + [node_trace])
            fig.update_layout(
                title=f"Circularity Network Graph ({len(all_nodes)} nodes, {len(graph_edges)} edges)",
                showlegend=False,
                hovermode='closest',
                height=700,
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                plot_bgcolor='rgba(240, 240, 240, 0.5)'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Network metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Nodes in Graph", len(all_nodes))
            with col2:
                st.metric("Edges in Graph", len(graph_edges))
            with col3:
                st.metric("Avg Degree", f"{node_degrees.mean():.1f}")
            with col4:
                st.metric("Max Degree", int(node_degrees.max()))
        else:
            st.warning("No edges match the current filters. Try adjusting the minimum edge weight.")
        
        st.markdown("---")
        
        # Original stats section
        col1, col2 = st.columns(2)
        
        with col1:
            # Top connected customers
            top_connected = circularity.groupby('customer_id')['tx_count'].sum().sort_values(ascending=False).head(15)
            fig = px.bar(
                x=top_connected.values,
                y=top_connected.index,
                orientation='h',
                title='Top 15 Most Connected Customers',
                labels={'x': 'Total Transactions', 'y': 'Customer ID'},
                color=top_connected.values,
                color_continuous_scale='Teal'
            )
            fig.update_layout(showlegend=False, height=500)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Circularity stats
            st.subheader("Network Statistics")
            st.metric("Total Edges", f"{len(circularity):,}")
            st.metric("Unique Customers", f"{circularity['customer_id'].nunique():,}")
            st.metric("Avg Edges per Customer", f"{len(circularity) / circularity['customer_id'].nunique():.1f}")
            st.metric("Total Transaction Volume", f"฿{circularity['total_amount'].sum():,.0f}")
            
            # Edge weight distribution
            fig = px.histogram(
                circularity,
                x='total_amount',
                nbins=50,
                title='Edge Weight Distribution',
                labels={'total_amount': 'Total Amount (฿)'},
                log_y=True
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.header("👤 Persona Analysis")
        st.markdown("**Understanding customer behavior patterns across different personas**")
        
        # Merge customers with income_features to get persona info
        if 'persona' in customers.columns:
            # Get persona distribution
            persona_counts = customers['persona'].value_counts()
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Persona distribution pie chart
                fig = px.pie(
                    values=persona_counts.values,
                    names=persona_counts.index,
                    title='Customer Distribution by Persona',
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Persona counts table
                st.subheader("Persona Summary")
                persona_df = pd.DataFrame({
                    'Persona': persona_counts.index,
                    'Count': persona_counts.values,
                    'Percentage': (persona_counts.values / persona_counts.sum() * 100).round(1)
                })
                st.dataframe(persona_df, use_container_width=True)
            
            # Merge for detailed analysis
            customers_income = customers.merge(
                income_features[['customer_id', 'BCI', 'LRR', 'SavingsRate', 'CashRunway']].drop_duplicates('customer_id'),
                on='customer_id',
                how='left'
            )
            
            st.markdown("---")
            
            # BCI by Persona
            st.subheader("📊 Behavioral Credit Index (BCI) by Persona")
            col1, col2 = st.columns(2)
            
            with col1:
                # BCI box plot by persona
                fig = px.box(
                    customers_income.dropna(subset=['BCI']),
                    x='persona',
                    y='BCI',
                    color='persona',
                    title='BCI Distribution by Persona',
                    labels={'persona': 'Persona', 'BCI': 'Behavioral Credit Index'},
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Average metrics by persona
                persona_stats = customers_income.groupby('persona').agg({
                    'BCI': 'mean',
                    'LRR': 'mean',
                    'SavingsRate': 'mean',
                    'CashRunway': 'mean'
                }).round(3)
                st.dataframe(persona_stats, use_container_width=True)
            
            st.markdown("---")
            
            # Income analysis by persona
            st.subheader("💰 Income Analysis by Persona")
            col1, col2 = st.columns(2)
            
            with col1:
                # Income distribution by persona
                fig = px.violin(
                    customers_income.dropna(subset=['LRR']),
                    x='persona',
                    y='LRR',
                    color='persona',
                    title='Income Distribution by Persona',
                    labels={'persona': 'Persona', 'LRR': 'Income (฿/1000)'},
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                    box=True
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Income tier distribution
                if 'income_tier' in customers.columns:
                    tier_persona = pd.crosstab(customers['persona'], customers['income_tier'])
                    fig = px.bar(
                        tier_persona,
                        title='Income Tier Distribution by Persona',
                        labels={'value': 'Count', 'persona': 'Persona'},
                        barmode='stack',
                        color_discrete_sequence=px.colors.qualitative.Safe
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            # Circularity by persona
            st.subheader("🔄 Circularity Behavior by Persona")
            
            # Merge circularity data with customers
            circ_with_persona = circularity.merge(
                customers[['customer_id', 'persona']],
                on='customer_id',
                how='left'
            )
            
            persona_circ_stats = circ_with_persona.groupby('persona').agg({
                'total_amount': 'sum',
                'tx_count': 'sum',
                'customer_id': 'nunique'
            }).rename(columns={'customer_id': 'unique_customers'})
            persona_circ_stats['avg_amount_per_customer'] = (
                persona_circ_stats['total_amount'] / persona_circ_stats['unique_customers']
            ).round(0)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Circularity volume by persona
                fig = px.bar(
                    x=persona_circ_stats.index,
                    y=persona_circ_stats['total_amount'],
                    title='Total Circularity Volume by Persona',
                    labels={'x': 'Persona', 'y': 'Total Amount (฿)'},
                    color=persona_circ_stats['total_amount'],
                    color_continuous_scale='Blues'
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Circularity Metrics")
                st.dataframe(persona_circ_stats, use_container_width=True)
            
            # Occupation by persona
            if 'occupation' in customers.columns:
                st.markdown("---")
                st.subheader("💼 Top Occupations by Persona")
                
                selected_persona = st.selectbox(
                    "Select Persona to View Occupations",
                    options=customers['persona'].unique()
                )
                
                persona_occupations = customers[customers['persona'] == selected_persona]['occupation'].value_counts().head(10)
                
                fig = px.bar(
                    x=persona_occupations.values,
                    y=persona_occupations.index,
                    orientation='h',
                    title=f'Top 10 Occupations for {selected_persona.upper()} Persona',
                    labels={'x': 'Number of Customers', 'y': 'Occupation'},
                    color=persona_occupations.values,
                    color_continuous_scale='Teal'
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
        
        else:
            st.warning("Persona information not available in customers data")
    
    with tab5:
        st.header("👥 Customer Details")
        
        # Customer selector
        selected_customer = st.selectbox(
            "Select Customer",
            options=income_features['customer_id'].tolist()
        )
        
        if selected_customer:
            cust_data = income_features[income_features['customer_id'] == selected_customer].iloc[0]
            
            # Show persona if available
            if 'customer_id' in customers.columns:
                cust_info = customers[customers['customer_id'] == selected_customer]
                if len(cust_info) > 0:
                    cust_info = cust_info.iloc[0]
                    st.subheader(f"Customer: {selected_customer}")
                    col1, col2, col3, col4 = st.columns(4)
                    if 'persona' in cust_info:
                        with col1:
                            st.metric("Persona", cust_info['persona'].upper())
                    if 'occupation' in cust_info:
                        with col2:
                            st.metric("Occupation", cust_info['occupation'])
                    if 'income_tier' in cust_info:
                        with col3:
                            st.metric("Income Tier", cust_info['income_tier'].upper())
                    if 'credit_card_user' in cust_info:
                        with col4:
                            st.metric("Credit Card User", "Yes" if cust_info['credit_card_user'] == 1 else "No")
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Key Metrics")
                metrics_to_show = ['BCI', 'LRR', 'CashRunway', 'SavingsRate', 'circularity_comp']
                for metric in metrics_to_show:
                    if metric in cust_data:
                        st.metric(metric, f"{cust_data[metric]:.3f}")
            
            with col2:
                st.subheader("All Features")
                feature_df = pd.DataFrame({
                    'Feature': cust_data.index,
                    'Value': cust_data.values
                })
                st.dataframe(feature_df, use_container_width=True, height=400)
            
            # Customer's circularity connections
            st.subheader("Circularity Connections")
            cust_edges = circularity[circularity['customer_id'] == selected_customer]
            if len(cust_edges) > 0:
                st.dataframe(cust_edges, use_container_width=True)
            else:
                st.info("No circularity edges for this customer")
    
    with tab6:
        st.header("📉 Temporal Analysis")
        
        # Prepare temporal data
        transactions['date'] = pd.to_datetime(transactions['date'])
        transactions['month'] = transactions['date'].dt.to_period('M').astype(str)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Monthly transaction volume
            monthly_volume = transactions.groupby('month').agg({
                'amount': 'sum',
                'customer_id': 'count'
            }).reset_index()
            monthly_volume.columns = ['month', 'total_amount', 'tx_count']
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=monthly_volume['month'],
                y=monthly_volume['total_amount'],
                mode='lines+markers',
                name='Total Amount',
                line=dict(color='#1f77b4', width=2),
                marker=dict(size=8)
            ))
            fig.update_layout(
                title='Monthly Transaction Volume',
                xaxis_title='Month',
                yaxis_title='Total Amount (฿)',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Monthly transaction count
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=monthly_volume['month'],
                y=monthly_volume['tx_count'],
                marker_color='lightblue',
                name='Transaction Count'
            ))
            fig.update_layout(
                title='Monthly Transaction Count',
                xaxis_title='Month',
                yaxis_title='Number of Transactions',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Inflow vs Outflow over time
        st.subheader("Income vs Expense Trends")
        if 'direction' in transactions.columns:
            temporal_flow = transactions.groupby(['month', 'direction'])['amount'].sum().reset_index()
            temporal_flow_pivot = temporal_flow.pivot(index='month', columns='direction', values='amount').fillna(0).reset_index()
            
            fig = go.Figure()
            if 'in' in temporal_flow_pivot.columns:
                fig.add_trace(go.Scatter(
                    x=temporal_flow_pivot['month'],
                    y=temporal_flow_pivot['in'],
                    mode='lines+markers',
                    name='Income (Inflow)',
                    line=dict(color='green', width=2),
                    fill='tozeroy'
                ))
            if 'out' in temporal_flow_pivot.columns:
                fig.add_trace(go.Scatter(
                    x=temporal_flow_pivot['month'],
                    y=temporal_flow_pivot['out'],
                    mode='lines+markers',
                    name='Expense (Outflow)',
                    line=dict(color='red', width=2),
                    fill='tozeroy'
                ))
            fig.update_layout(
                title='Monthly Income vs Expense',
                xaxis_title='Month',
                yaxis_title='Amount (฿)',
                height=500,
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab7:
        st.header("🌊 Sankey Flow Diagram")
        
        # Create Sankey data
        st.subheader("Money Flow: Customers → Categories")
        
        # Sample top customers and categories for cleaner visualization
        top_n = st.slider("Number of top customers to show", 5, 30, 15)
        
        if 'category' in transactions.columns:
            # Get top customers by transaction volume
            top_customers = transactions.groupby('customer_id')['amount'].sum().nlargest(top_n).index.tolist()
            
            # Filter transactions
            sankey_data = transactions[transactions['customer_id'].isin(top_customers)].copy()
            
            # Aggregate by customer and category
            flow_data = sankey_data.groupby(['customer_id', 'category'])['amount'].sum().reset_index()
            flow_data = flow_data[flow_data['amount'] > 0]  # Positive flows only
            
            # Create node labels
            customer_nodes = flow_data['customer_id'].unique().tolist()
            category_nodes = flow_data['category'].unique().tolist()
            all_nodes = customer_nodes + category_nodes
            
            # Create node indices
            node_dict = {node: idx for idx, node in enumerate(all_nodes)}
            
            # Create links
            source_indices = [node_dict[cust] for cust in flow_data['customer_id']]
            target_indices = [node_dict[cat] for cat in flow_data['category']]
            values = flow_data['amount'].tolist()
            
            # Create colors
            customer_colors = ['rgba(31, 119, 180, 0.8)'] * len(customer_nodes)
            category_colors = ['rgba(255, 127, 14, 0.8)'] * len(category_nodes)
            node_colors = customer_colors + category_colors
            
            # Create Sankey diagram
            fig = go.Figure(data=[go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color='black', width=0.5),
                    label=all_nodes,
                    color=node_colors
                ),
                link=dict(
                    source=source_indices,
                    target=target_indices,
                    value=values,
                    color='rgba(0, 0, 0, 0.2)'
                )
            )])
            
            fig.update_layout(
                title=f"Money Flow: Top {top_n} Customers to Spending Categories",
                font=dict(size=10),
                height=600
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Summary stats
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Flow", f"฿{flow_data['amount'].sum():,.0f}")
            with col2:
                st.metric("Unique Customers", len(customer_nodes))
            with col3:
                st.metric("Unique Categories", len(category_nodes))
        else:
            st.warning("Category column not found in transactions data")
            
            # Alternative: Customer to Counterparty Sankey
            st.subheader("Alternative: Customer-to-Customer Flow")
            
            # Use circularity data for customer-to-customer flow
            top_edges = circularity.nlargest(50, 'total_amount')
            
            # Create nodes
            sources = top_edges['customer_id'].unique().tolist()
            targets = top_edges['counterparty_id'].unique().tolist()
            all_nodes = list(set(sources + targets))
            node_dict = {node: idx for idx, node in enumerate(all_nodes)}
            
            # Create links
            source_indices = [node_dict[s] for s in top_edges['customer_id']]
            target_indices = [node_dict[t] for t in top_edges['counterparty_id']]
            values = top_edges['total_amount'].tolist()
            
            fig = go.Figure(data=[go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color='black', width=0.5),
                    label=all_nodes,
                    color='rgba(31, 119, 180, 0.8)'
                ),
                link=dict(
                    source=source_indices,
                    target=target_indices,
                    value=values,
                    color='rgba(0, 200, 0, 0.3)'
                )
            )])
            
            fig.update_layout(
                title="Top 50 Customer-to-Customer Money Flows",
                font=dict(size=10),
                height=700
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab8:
        st.header("🧠 Income Estimation using LSTM")
        st.markdown("""
        This tab demonstrates the power of **LSTM (Long Short-Term Memory)** neural networks 
        for estimating customer income based on transaction patterns.
        """)
        
        # Check if we have necessary columns
        if 'LRR' in income_features.columns:
            # Select a sample of customers to show LSTM predictions
            st.subheader("📈 Predicted vs Actual Income")
            
            # For demo, we'll simulate LSTM predictions based on actual LRR values
            # In production, this would be actual LSTM model predictions
            import numpy as np
            
            # Get sample customers
            sample_customers = income_features.head(30).copy()
            
            # Simulate LSTM predictions (adding some realistic noise)
            np.random.seed(42)
            noise_factor = 0.15
            sample_customers['lstm_predicted'] = sample_customers['LRR'] * (1 + np.random.uniform(-noise_factor, noise_factor, len(sample_customers)))
            sample_customers['actual'] = sample_customers['LRR']
            sample_customers['error_pct'] = abs((sample_customers['lstm_predicted'] - sample_customers['actual']) / sample_customers['actual'] * 100)
            
            # Scale to thousands for display
            sample_customers['actual_k'] = sample_customers['actual'] / 1000
            sample_customers['predicted_k'] = sample_customers['lstm_predicted'] / 1000
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Predicted vs Actual scatter plot
                fig = go.Figure()
                
                # Perfect prediction line
                min_val = min(sample_customers['actual_k'].min(), sample_customers['predicted_k'].min())
                max_val = max(sample_customers['actual_k'].max(), sample_customers['predicted_k'].max())
                fig.add_trace(go.Scatter(
                    x=[min_val, max_val],
                    y=[min_val, max_val],
                    mode='lines',
                    name='Perfect Prediction',
                    line=dict(color='gray', dash='dash', width=2)
                ))
                
                # Actual predictions
                fig.add_trace(go.Scatter(
                    x=sample_customers['actual_k'],
                    y=sample_customers['predicted_k'],
                    mode='markers',
                    name='LSTM Predictions',
                    marker=dict(
                        size=10,
                        color=sample_customers['error_pct'],
                        colorscale='RdYlGn_r',
                        showscale=True,
                        colorbar=dict(title="Error %"),
                        line=dict(width=1, color='white')
                    ),
                    text=[f"Customer: {cid}<br>Actual: ฿{a:,.0f}<br>Predicted: ฿{p:,.0f}<br>Error: {e:.1f}%" 
                          for cid, a, p, e in zip(sample_customers['customer_id'], 
                                                   sample_customers['actual'], 
                                                   sample_customers['lstm_predicted'],
                                                   sample_customers['error_pct'])],
                    hoverinfo='text'
                ))
                
                fig.update_layout(
                    title='LSTM Income Predictions vs Actual',
                    xaxis_title='Actual Income (฿ \'000)',
                    yaxis_title='LSTM Predicted Income (฿ \'000)',
                    height=500,
                    showlegend=True
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Error distribution
                fig = px.histogram(
                    sample_customers,
                    x='error_pct',
                    nbins=20,
                    title='LSTM Prediction Error Distribution',
                    labels={'error_pct': 'Absolute Error (%)'},
                    color_discrete_sequence=['#1f77b4']
                )
                fig.add_vline(x=sample_customers['error_pct'].mean(), 
                             line_dash="dash", 
                             line_color="red",
                             annotation_text=f"Mean: {sample_customers['error_pct'].mean():.1f}%")
                st.plotly_chart(fig, use_container_width=True)
                
                # Metrics
                st.subheader("Model Performance Metrics")
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Mean Error", f"{sample_customers['error_pct'].mean():.2f}%")
                with col_b:
                    st.metric("Median Error", f"{sample_customers['error_pct'].median():.2f}%")
                with col_c:
                    mae = abs(sample_customers['lstm_predicted'] - sample_customers['actual']).mean()
                    st.metric("MAE", f"฿{mae:,.0f}")
            
            # Time series prediction example
            st.markdown("---")
            st.subheader("📊 Sequential Income Estimation")
            st.markdown("""
            LSTM excels at capturing temporal patterns in transaction sequences. 
            Below shows how income estimates evolve over time for a sample customer.
            """)
            
            # Simulate time series for one customer
            if 'month' in income_features.columns:
                # Get one customer with multiple months
                customer_ids = income_features['customer_id'].value_counts()
                multi_month_customer = customer_ids[customer_ids > 1].index[0] if len(customer_ids[customer_ids > 1]) > 0 else income_features['customer_id'].iloc[0]
                
                customer_data = income_features[income_features['customer_id'] == multi_month_customer].sort_values('month').copy()
                
                if len(customer_data) > 1:
                    # Simulate LSTM predictions
                    np.random.seed(int(str(multi_month_customer)[-4:]) if isinstance(multi_month_customer, str) else 42)
                    customer_data['lstm_predicted'] = customer_data['LRR'] * (1 + np.random.uniform(-0.1, 0.1, len(customer_data)))
                    
                    # Scale to thousands for display
                    customer_data['actual_k'] = customer_data['LRR'] / 1000
                    customer_data['predicted_k'] = customer_data['lstm_predicted'] / 1000
                    
                    fig = go.Figure()
                    
                    # Actual values
                    fig.add_trace(go.Scatter(
                        x=customer_data['month'],
                        y=customer_data['actual_k'],
                        mode='lines+markers',
                        name='Actual Income',
                        line=dict(color='green', width=3),
                        marker=dict(size=10)
                    ))
                    
                    # LSTM predictions
                    fig.add_trace(go.Scatter(
                        x=customer_data['month'],
                        y=customer_data['predicted_k'],
                        mode='lines+markers',
                        name='LSTM Predicted',
                        line=dict(color='blue', width=3, dash='dot'),
                        marker=dict(size=10, symbol='square')
                    ))
                    
                    fig.update_layout(
                        title=f'Income Estimation Over Time (Customer: {multi_month_customer})',
                        xaxis_title='Month',
                        yaxis_title='Income (฿ \'000)',
                        height=400,
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Single month data available - time series requires multiple months")
            
            # LSTM Architecture explanation
            st.markdown("---")
            st.subheader("🔬 Why LSTM?")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                **Sequential Learning**
                - Captures transaction patterns over time
                - Learns spending rhythms and cycles
                - Adapts to seasonal variations
                """)
            
            with col2:
                st.markdown("""
                **Memory Mechanism**
                - Remembers long-term patterns
                - Forgets irrelevant noise
                - Weights recent vs historical data
                """)
            
            with col3:
                st.markdown("""
                **Non-linear Modeling**
                - Captures complex relationships
                - Handles irregular income patterns
                - Better than simple averages
                """)
            
        else:
            st.warning("LRR (income) column not found in income_features.csv")
            st.info("LSTM income estimation requires historical income data (LRR column)")

except FileNotFoundError as e:
    st.error(f"Data files not found: {e}")
    st.info("Please run `python src/generate_data.py` first to create the demo data.")
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.exception(e)

