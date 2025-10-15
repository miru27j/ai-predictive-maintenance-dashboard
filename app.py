import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="AI Predictive Maintenance Dashboard",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .risk-critical { background-color: #ff4b4b; color: white; padding: 10px; border-radius: 5px; }
    .risk-high { background-color: #ffa500; color: white; padding: 10px; border-radius: 5px; }
    .risk-medium { background-color: #ffd700; color: black; padding: 10px; border-radius: 5px; }
    .risk-low { background-color: #90ee90; color: black; padding: 10px; border-radius: 5px; }
    .phase-box { border-left: 5px solid #1f77b4; padding: 15px; margin: 10px 0; background-color: #f0f8ff; border-radius: 8px; }
    .phase-completed { border-left-color: #28a745; background-color: #f0fff4; }
    .phase-inprogress { border-left-color: #ffc107; background-color: #fffdf0; }
    .phase-planned { border-left-color: #6c757d; background-color: #f8f9fa; }
    .nav-button { width: 100%; margin: 5px 0; }
</style>
""", unsafe_allow_html=True)

# Initialize session state for navigation
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'dashboard'
if 'alert_history' not in st.session_state:
    st.session_state.alert_history = []
if 'maintenance_log' not in st.session_state:
    st.session_state.maintenance_log = []

# Navigation function
def navigate_to(page):
    st.session_state.current_page = page

# Enhanced AI Prediction Function
def enhanced_ai_predict(vibration, temp, pressure, flow, hours, asset_type):
    base_risk = 0
    
    # Vibration scoring
    if vibration > 9.0: base_risk += 50
    elif vibration > 7.0: base_risk += 35
    elif vibration > 5.5: base_risk += 20
    elif vibration > 4.5: base_risk += 5
    
    # Temperature scoring
    if temp > 95: base_risk += 45
    elif temp > 80: base_risk += 30
    elif temp > 70: base_risk += 15
    
    # Pressure scoring
    if pressure > 50: base_risk += 35
    elif pressure > 40: base_risk += 20
    elif pressure > 30: base_risk += 10
    
    # Flow rate anomalies
    if not (200 <= flow <= 300):
        base_risk += 15
    
    # Operating hours wear factor
    if hours > 9000: base_risk += 25
    elif hours > 6000: base_risk += 15
    elif hours > 3000: base_risk += 5
    
    # Asset type criticality multiplier
    criticality_multiplier = {
        "Compressor C-205": 1.3,
        "Turbine T-401": 1.4,
        "Pump P-101": 1.2,
        "Motor M-305": 1.1,
        "Gearbox G-512": 1.15
    }
    
    adjusted_risk = min(base_risk * criticality_multiplier.get(asset_type, 1.0), 98)
    return adjusted_risk

# Sidebar Navigation
with st.sidebar:
    st.header("🧭 Navigation")
    
    # Navigation buttons
    col_nav1, col_nav2, col_nav3, col_nav4 = st.columns(4)
    
    with col_nav1:
        if st.button("📊", help="Main Dashboard"):
            navigate_to('dashboard')
    with col_nav2:
        if st.button("🚀", help="Phase 1: Pilot"):
            navigate_to('phase1')
    with col_nav3:
        if st.button("🔧", help="Phase 2: Expansion"):
            navigate_to('phase2')
    with col_nav4:
        if st.button("🏭", help="Phase 3: Full Scale"):
            navigate_to('phase3')
    
    st.markdown("---")
    st.header("🔧 Control Panel")
    
    # Asset Selection
    selected_asset = st.selectbox(
        "Select Asset",
        ["Pump P-101", "Compressor C-205", "Turbine T-401", "Motor M-305", "Gearbox G-512"]
    )
    
    # Simulated sensor inputs
    st.subheader("Sensor Parameters")
    vibration = st.slider("Vibration (mm/s)", 2.0, 12.0, 4.5, 0.1)
    temperature = st.slider("Temperature (°C)", 50, 120, 65, 1)
    pressure = st.slider("Pressure (bar)", 10, 60, 25, 1)
    flow_rate = st.slider("Flow Rate (m³/h)", 100, 500, 250, 10)
    operating_hours = st.slider("Operating Hours", 0, 10000, 2500, 100)
    
    # Manual override for demo
    st.subheader("Demo Controls")
    simulate_failure = st.checkbox("Simulate Impending Failure")
    if simulate_failure:
        vibration = st.slider("Failure Vibration", 8.0, 12.0, 9.5, 0.1)
        temperature = st.slider("Failure Temperature", 85, 120, 95, 1)

# Calculate current risk
current_risk = enhanced_ai_predict(vibration, temperature, pressure, flow_rate, operating_hours, selected_asset)

# Main Dashboard Page
if st.session_state.current_page == 'dashboard':
    st.markdown('<div class="main-header">🏭 AI Predictive Maintenance Dashboard</div>', unsafe_allow_html=True)
    st.markdown("### Petrochemical Plant - Real-time Asset Health Monitoring & Management")

    # Main Dashboard Layout
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        vibration_status = "CRITICAL" if vibration > 8.0 else "HIGH" if vibration > 6.5 else "NORMAL"
        vibration_delta_color = "inverse" if vibration > 8.0 else "normal"
        st.metric("Vibration", f"{vibration} mm/s", delta=vibration_status, delta_color=vibration_delta_color)

    with col2:
        temp_status = "CRITICAL" if temperature > 90 else "HIGH" if temperature > 75 else "NORMAL"
        temp_delta_color = "inverse" if temperature > 90 else "normal"
        st.metric("Temperature", f"{temperature}°C", delta=temp_status, delta_color=temp_delta_color)

    with col3:
        pressure_status = "HIGH" if pressure > 45 else "ELEVATED" if pressure > 35 else "NORMAL"
        pressure_delta_color = "inverse" if pressure > 45 else "normal"
        st.metric("Pressure", f"{pressure} bar", delta=pressure_status, delta_color=pressure_delta_color)

    with col4:
        risk_delta_color = "inverse" if current_risk >= 80 else "normal"
        st.metric("Failure Risk", f"{current_risk:.1f}%", delta_color=risk_delta_color)

    # Risk Assessment Section
    st.markdown("---")
    st.subheader("🚨 AI Health Assessment & Alerts")

    # Risk classification and alerts
    if current_risk >= 80:
        st.error(f"🔴 CRITICAL ALERT: {current_risk:.1f}% FAILURE RISK")
        days_remaining = max(1, 15 - (current_risk - 75))
        failure_date = datetime.now() + timedelta(days=days_remaining)
        st.warning(f"⏰ PREDICTED FAILURE: {failure_date.strftime('%Y-%m-%d')} (in {days_remaining} days)")
        
        # Log critical alert
        alert_msg = f"CRITICAL: {selected_asset} - {current_risk:.1f}% risk"
        if alert_msg not in st.session_state.alert_history:
            st.session_state.alert_history.append(alert_msg)
        
    elif current_risk >= 60:
        st.warning(f"🟡 HIGH RISK: {current_risk:.1f}%")
        st.info("🚧 Schedule maintenance within 2 weeks")
        
    elif current_risk >= 40:
        st.info(f"🟢 MODERATE RISK: {current_risk:.1f}%")
        st.info("📊 Monitor closely - Plan next maintenance cycle")
        
    else:
        st.success(f"✅ OPTIMAL: {current_risk:.1f}% Risk")
        st.info("🎯 Normal operation - Continue routine monitoring")

    # Real-time Charts and Trends
    st.markdown("---")
    st.subheader("📈 Real-time Performance Analytics")

    # Generate simulated historical data
    def generate_trend_data(base_vib, base_temp, base_pressure, risk_level):
        days = list(range(30, 0, -1))
        trend_data = pd.DataFrame({
            'Date': [datetime.now() - timedelta(days=x) for x in days],
            'Vibration': [base_vib * (1 + np.random.normal(0, 0.1)) for _ in days],
            'Temperature': [base_temp * (1 + np.random.normal(0, 0.05)) for _ in days],
            'Pressure': [base_pressure * (1 + np.random.normal(0, 0.08)) for _ in days],
            'Risk_Score': [risk_level * (1 + np.random.normal(0, 0.15)) for _ in days]
        })
        
        # Add trending for demo
        if risk_level > 60:
            trend_data['Vibration'] += np.linspace(0, 3, 30)
            trend_data['Temperature'] += np.linspace(0, 20, 30)
            trend_data['Risk_Score'] += np.linspace(0, 25, 30)
        
        return trend_data

    trend_data = generate_trend_data(vibration, temperature, pressure, current_risk)

    # Create interactive charts
    tab1, tab2, tab3, tab4 = st.tabs(["Vibration Analysis", "Temperature Profile", "Risk Progression", "Asset Comparison"])

    with tab1:
        fig_vib = px.line(trend_data, x='Date', y='Vibration', 
                          title='Vibration Trend (Last 30 Days)',
                          labels={'Vibration': 'Vibration (mm/s)'})
        fig_vib.add_hline(y=7.0, line_dash="dash", line_color="red", annotation_text="Critical Threshold")
        fig_vib.add_hline(y=5.5, line_dash="dash", line_color="orange", annotation_text="Warning Threshold")
        st.plotly_chart(fig_vib, use_container_width=True)

    with tab2:
        fig_temp = px.line(trend_data, x='Date', y='Temperature',
                           title='Temperature Profile (Last 30 Days)',
                           labels={'Temperature': 'Temperature (°C)'})
        fig_temp.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Critical Threshold")
        fig_temp.add_hline(y=70, line_dash="dash", line_color="orange", annotation_text="Warning Threshold")
        st.plotly_chart(fig_temp, use_container_width=True)

    with tab3:
        fig_risk = px.area(trend_data, x='Date', y='Risk_Score',
                           title='Risk Score Progression (Last 30 Days)',
                           labels={'Risk_Score': 'Failure Risk (%)'})
        fig_risk.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Critical Zone")
        fig_risk.add_hline(y=60, line_dash="dash", line_color="orange", annotation_text="High Risk Zone")
        st.plotly_chart(fig_risk, use_container_width=True)

    with tab4:
        assets_comparison = pd.DataFrame({
            'Asset': ['Pump P-101', 'Compressor C-205', 'Turbine T-401', 'Motor M-305', 'Gearbox G-512'],
            'Risk_Score': [45, 72, 35, 28, 65],
            'Uptime': [98.2, 95.7, 99.1, 97.8, 94.3],
            'Maintenance_Cost': [12500, 28700, 15300, 8900, 21400]
        })
        fig_comparison = px.bar(assets_comparison, x='Asset', y='Risk_Score',
                               title='Asset Risk Comparison',
                               color='Risk_Score',
                               color_continuous_scale='RdYlGn_r')
        st.plotly_chart(fig_comparison, use_container_width=True)

    # Maintenance Recommendations
    st.markdown("---")
    st.subheader("🛠️ AI-Powered Maintenance Recommendations")

    rec_col1, rec_col2 = st.columns(2)

    with rec_col1:
        if current_risk >= 80:
            st.error("""
            **🔴 CRITICAL ACTIONS REQUIRED:**
            - ⚡ IMMEDIATE SHUTDOWN recommended
            - 🔧 Emergency maintenance required
            - 📞 Contact maintenance supervisor NOW
            - 🚫 Do not operate until inspected
            - 🎯 Priority: SAFETY FIRST
            """)
            
            if st.button("🛠️ Generate Emergency Work Order"):
                wo_number = f"WO-{int(time.time())}"
                st.session_state.maintenance_log.append({
                    'wo_number': wo_number,
                    'asset': selected_asset,
                    'priority': 'CRITICAL',
                    'timestamp': datetime.now()
                })
                st.success(f"✅ Work Order {wo_number} Created!")
                
        elif current_risk >= 60:
            st.warning("""
            **🟡 PRIORITY MAINTENANCE:**
            - Schedule maintenance within 1 week
            - Check bearing alignment and wear
            - Verify lubrication system
            - Inspect seals and couplings
            - Review operating parameters
            """)

    with rec_col2:
        if current_risk >= 40:
            st.info("""
            **🟢 PLANNED MAINTENANCE:**
            - Schedule during next planned outage
            - Routine inspection recommended
            - Monitor sensor trends daily
            - Check spare parts availability
            - Update maintenance records
            """)
        else:
            st.success("""
            **✅ OPTIMAL OPERATION:**
            - Continue normal operations
            - Regular sensor checks OK
            - Next scheduled maintenance sufficient
            - Maintain current operating parameters
            - Document performance data
            """)

# Phase 1: Pilot Implementation Page
elif st.session_state.current_page == 'phase1':
    st.markdown('<div class="main-header">🚀 Phase 1: Pilot Implementation</div>', unsafe_allow_html=True)
    
    col_phase1, col_phase1_status = st.columns([2, 1])
    
    with col_phase1:
        st.markdown('<div class="phase-box phase-completed">', unsafe_allow_html=True)
        st.markdown("""
        ### 🎯 Phase 1 - Pilot Implementation (1 Month) - COMPLETED ✅
        
        **📋 Key Objectives:**
        - Select 2 critical assets for proof of concept
        - Install sensor infrastructure
        - Develop baseline AI models
        - Validate prediction accuracy
        - Train operational staff
        
        **✅ Completed Tasks:**
        - Selected Pump P-101 and Compressor C-205
        - Installed vibration, temperature, pressure sensors
        - Set up cloud data infrastructure
        - Developed and validated AI models
        - Trained 15 plant personnel
        """)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_phase1_status:
        st.subheader("📊 Performance Metrics")
        pilot_metrics = pd.DataFrame({
            'Metric': ['Assets Monitored', 'Data Accuracy', 'Model Precision', 'Cost Savings', 'Uptime Improvement'],
            'Value': ['2/2', '94%', '87%', '$45,000', '+2.3%'],
            'Target': ['2', '90%', '85%', '$35,000', '+2.0%'],
            'Status': ['✅', '✅', '✅', '✅', '✅']
        })
        st.dataframe(pilot_metrics, use_container_width=True)
        
        st.metric("Phase Completion", "100%", "Completed")
        st.metric("Budget Utilization", "$14,200", "$800 under budget")
        st.metric("ROI Achieved", "217%", "Exceeded target")
    
    # Phase 1 Detailed Results
    st.markdown("---")
    st.subheader("📈 Phase 1 Detailed Results")
    
    col_p1_detail1, col_p1_detail2 = st.columns(2)
    
    with col_p1_detail1:
        # Asset performance comparison
        asset_data = pd.DataFrame({
            'Asset': ['Pump P-101', 'Compressor C-205'],
            'Before AI': [92.1, 88.7],
            'After AI': [94.4, 91.0],
            'Improvement': [2.3, 2.3]
        })
        fig_improvement = px.bar(asset_data, x='Asset', y=['Before AI', 'After AI'],
                                title='Uptime Improvement (%)', barmode='group')
        st.plotly_chart(fig_improvement, use_container_width=True)
    
    with col_p1_detail2:
        # Cost savings breakdown
        cost_data = pd.DataFrame({
            'Category': ['Reduced Downtime', 'Optimized Maintenance', 'Prevented Failures', 'Labor Efficiency'],
            'Savings': [28000, 9500, 6500, 1000]
        })
        fig_savings = px.pie(cost_data, values='Savings', names='Category',
                            title='Cost Savings Breakdown')
        st.plotly_chart(fig_savings, use_container_width=True)
    
    # Next steps
    st.markdown("---")
    st.success("""
    **🎯 Phase 1 Successfully Completed!**
    - All objectives met or exceeded
    - AI model accuracy validated at 87%
    - Positive feedback from operations team
    - Solid foundation for Phase 2 expansion
    """)

# Phase 2: Expansion Page
elif st.session_state.current_page == 'phase2':
    st.markdown('<div class="main-header">🔧 Phase 2: Expansion</div>', unsafe_allow_html=True)
    
    col_phase2, col_phase2_status = st.columns([2, 1])
    
    with col_phase2:
        st.markdown('<div class="phase-box phase-inprogress">', unsafe_allow_html=True)
        st.markdown("""
        ### 🚀 Phase 2 - Expansion (3 Months) - IN PROGRESS 🔄
        
        **📋 Key Objectives:**
        - Expand to 10 additional critical assets
        - Implement real-time monitoring dashboard
        - Integrate with maintenance management system
        - Develop advanced predictive analytics
        - Scale training programs
        
        **🔄 Current Progress:**
        - 6 of 10 assets integrated
        - Real-time dashboard operational
        - Maintenance system integration in progress
        - Advanced analytics under development
        """)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_phase2_status:
        st.subheader("📊 Current Status")
        
        progress = st.slider("Phase 2 Completion", 0, 100, 60)
        st.progress(progress)
        
        expansion_metrics = pd.DataFrame({
            'Metric': ['Assets Integrated', 'Dashboard Active', 'System Integration', 'Training Completed'],
            'Current': ['6/10', '✅', '🔄', '40%'],
            'Target': ['10', '✅', '✅', '100%']
        })
        st.dataframe(expansion_metrics, use_container_width=True)
    
    # Expansion Assets Progress
    st.markdown("---")
    st.subheader("🏗️ Asset Integration Progress")
    
    expansion_assets = [
        {'Asset': 'Turbine T-401', 'Status': '✅ Completed', 'Integration Date': '2024-11-15', 'Risk Score': '35%'},
        {'Asset': 'Motor M-305', 'Status': '✅ Completed', 'Integration Date': '2024-11-20', 'Risk Score': '28%'},
        {'Asset': 'Gearbox G-512', 'Status': '✅ Completed', 'Integration Date': '2024-12-01', 'Risk Score': '65%'},
        {'Asset': 'Pump P-203', 'Status': '🟡 In Progress', 'Integration Date': '2024-12-15', 'Risk Score': '42%'},
        {'Asset': 'Compressor C-110', 'Status': '🟡 In Progress', 'Integration Date': '2024-12-20', 'Risk Score': '--'},
        {'Asset': 'Fan F-208', 'Status': '⏰ Planned', 'Integration Date': '2025-01-05', 'Risk Score': '--'},
        {'Asset': 'Blower B-309', 'Status': '⏰ Planned', 'Integration Date': '2025-01-10', 'Risk Score': '--'},
        {'Asset': 'Generator G-104', 'Status': '⏰ Planned', 'Integration Date': '2025-01-15', 'Risk Score': '--'},
    ]
    
    st.dataframe(pd.DataFrame(expansion_assets), use_container_width=True)
    
    # Phase 2 Timeline
    st.markdown("---")
    st.subheader("📅 Phase 2 Timeline")
    
    timeline_data = pd.DataFrame({
        'Task': ['Asset Selection', 'Sensor Installation', 'Data Integration', 'Model Training', 'System Testing', 'Go Live'],
        'Start': ['2024-11-01', '2024-11-08', '2024-11-22', '2024-12-06', '2024-12-20', '2025-01-15'],
        'Finish': ['2024-11-07', '2024-11-21', '2024-12-05', '2024-12-19', '2025-01-14', '2025-01-31'],
        'Progress': [100, 100, 80, 60, 30, 0]
    })
    
    fig_timeline = px.timeline(timeline_data, x_start="Start", x_end="Finish", y="Task", 
                              title="Phase 2 Implementation Timeline")
    st.plotly_chart(fig_timeline, use_container_width=True)

# Phase 3: Full Scale Page
elif st.session_state.current_page == 'phase3':
    st.markdown('<div class="main-header">🏭 Phase 3: Full Scale Implementation</div>', unsafe_allow_html=True)
    
    col_phase3, col_phase3_status = st.columns([2, 1])
    
    with col_phase3:
        st.markdown('<div class="phase-box phase-planned">', unsafe_allow_html=True)
        st.markdown("""
        ### 🏭 Phase 3 - Full Scale (6 Months) - PLANNED ⏰
        
        **📋 Key Objectives:**
        - Monitor entire plant (150+ assets)
        - Control room integration
        - Digital twin development
        - Automated maintenance scheduling
        - Advanced AI optimization
        - Plant-wide analytics
        
        **🎯 Expected Outcomes:**
        - 92% prediction accuracy target
        - 35% reduction in maintenance costs
        - 5.2% improvement in uptime
        - 5.8x return on investment
        - $2.8M annual savings
        """)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_phase3_status:
        st.subheader("📈 Projected Impact")
        
        outcomes = pd.DataFrame({
            'KPI': ['Assets Monitored', 'Prediction Accuracy', 'Cost Reduction', 'Uptime Improvement', 'ROI'],
            'Current': ['12', '87%', '18%', '+2.3%', '2.1x'],
            'Target Phase 3': ['150+', '92%', '35%', '+5.2%', '5.8x']
        })
        st.dataframe(outcomes, use_container_width=True)
        
        st.metric("Expected Annual Savings", "$2.8M")
        st.metric("Implementation Budget", "$120,000")
        st.metric("Payback Period", "2.5 months")
    
    # Phase 3 Detailed Plan
    st.markdown("---")
    st.subheader("📋 Phase 3 Implementation Plan")
    
    phase3_plan = [
        {'Quarter': 'Q1 2025', 'Focus': 'Infrastructure Scaling', 'Key Deliverables': ['Cloud scaling', 'Sensor network expansion', 'Data pipeline optimization']},
        {'Quarter': 'Q2 2025', 'Focus': 'Control Room Integration', 'Key Deliverables': ['Live dashboards', 'Alert systems', 'Maintenance coordination']},
        {'Quarter': 'Q3 2025', 'Focus': 'Digital Twin Development', 'Key Deliverables': ['Asset digital models', 'Simulation capabilities', 'Predictive analytics']},
        {'Quarter': 'Q4 2025', 'Focus': 'AI Optimization', 'Key Deliverables': ['Advanced algorithms', 'Automated scheduling', 'Performance optimization']},
    ]
    
    for quarter in phase3_plan:
        with st.expander(f"📅 {quarter['Quarter']} - {quarter['Focus']}"):
            for deliverable in quarter['Key Deliverables']:
                st.write(f"• {deliverable}")
    
    # Expected ROI Calculation
    st.markdown("---")
    st.subheader("💰 Expected Return on Investment")
    
    roi_data = pd.DataFrame({
        'Year': ['2025', '2026', '2027'],
        'Implementation Cost': [120000, 25000, 15000],
        'Expected Savings': [1400000, 2800000, 3200000],
        'Net Benefit': [1280000, 2775000, 3185000],
        'Cumulative ROI': ['2.1x', '5.8x', '8.2x']
    })
    
    fig_roi = px.line(roi_data, x='Year', y=['Implementation Cost', 'Expected Savings'],
                     title='3-Year ROI Projection', markers=True)
    st.plotly_chart(fig_roi, use_container_width=True)

# Footer for all pages
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>🏭 AI Predictive Maintenance System | Powered by Machine Learning & Real-time Analytics</p>
    <p>📧 For support: ai-maintenance@petrochemical-plant.com | 📞 Control Room: Ext. 4512</p>
</div>
""", unsafe_allow_html=True)

# Demo note in sidebar
st.sidebar.markdown("---")
st.sidebar.info("""
**💡 Demo Notes:**
- Use navigation buttons to switch between phases
- Adjust sensor parameters to see risk changes
- Phase 1: Completed | Phase 2: In Progress | Phase 3: Planned
- Real implementation uses actual plant data
""")