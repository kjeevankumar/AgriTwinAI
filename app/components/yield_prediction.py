import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from utils.language_manager import t, render_html

def generate_yield_chart():
    """Generates a clean, green-themed matplotlib line plot for the yield prediction."""
    # Data representing crop growth progress
    x = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    y = np.array([1.2, 1.5, 1.9, 2.2, 2.8, 3.1, 3.5, 4.0, 4.2, 4.8])
    
    fig, ax = plt.subplots(figsize=(4, 1.8), dpi=200)
    
    # Plot line and markers
    ax.plot(x, y, color="#086F38", marker="o", markersize=3, linewidth=1.5, label="Growth Trend")
    ax.fill_between(x, y, color="#E6F4EA", alpha=0.4)
    
    # Clean up styling to fit into modern UI card
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CCD1D1')
    ax.spines['bottom'].set_color('#CCD1D1')
    ax.tick_params(axis='both', colors='#6C7A81', labelsize=6)
    ax.grid(True, linestyle='--', alpha=0.3, color='#E2E8F0')
    
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#ffffff')
    
    plt.tight_layout()
    return fig

def render_yield_card(crop_type="Rice", expected_yield=4.5, yield_risk_lbl="Low"):
    """Renders the yield prediction details and graph plot dynamically."""
    yield_unit = t("tons_hectare")
    
    render_html(f"""
    <div class="grid-card" style="padding-bottom: 5px;">
        <div class="grid-card-header">
            📈 {t('yield_prediction')}
        </div>
        <div style="display: flex; gap: 20px; align-items: flex-start; justify-content: space-between;">
            <div>
                <span style="font-size: 11px; color: #6C7A81; font-weight: 600;">{t('expected_yield')}</span><br/>
                <span style="font-size: 17px; font-weight: 700; color: #086F38;">{expected_yield} {yield_unit}</span>
                <div style="margin-top: 8px;">
                    <span style="font-size: 11px; color: #6C7A81; font-weight: 600;">{t('yield_risk')}</span><br/>
                    <span style="font-size: 14px; font-weight: 700; color: #15803D;">{yield_risk_lbl}</span>
                </div>
            </div>
            <div style="flex-grow: 1; display: flex; justify-content: center;">
                <!-- Graph goes here -->
            </div>
        </div>
    </div>
    """)
    
    # We display the matplotlib figure inside the columns or card structure
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.write("") # Spacer to align with text
    with col2:
        fig = generate_yield_chart()
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
