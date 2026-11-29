# utils/visualisations.py
import plotly.express as px
import pandas as pd

def plot_submission_by_category(uni_df, category_col, title):
    """Stacked bar chart showing Submitted vs Not Submitted by Owner or Geopolitical Zone."""
    grouped = uni_df.groupby([category_col, 'Submission_Status'], as_index=False).size()
    grouped.rename(columns={'size': 'University_Count'}, inplace=True)
    
    fig = px.bar(
        grouped,
        x=category_col,
        y='University_Count',
        color='Submission_Status',
        barmode='group',
        text='University_Count',
        title=title,
        color_discrete_map={'Submitted': '#2ecc71', 'Not Submitted': '#e74c3c'}
    )
    fig.update_layout(xaxis_title=category_col.upper(), yaxis_title="Number of Universities")
    return fig


def plot_grouped_bar(df, x_col, y_cols, title, x_label, y_label="Students"):
    """Creates a grouped bar chart comparing multiple metrics (e.g., Male vs Female)."""
    melted = df.melt(id_vars=[x_col], value_vars=y_cols, var_name="Category", value_name=y_label)
    fig = px.bar(
        melted,
        x=x_col,
        y=y_label,
        color="Category",
        barmode="group",
        text_auto='.2s',
        title=title
    )
    fig.update_layout(xaxis_title=x_label, yaxis_title=y_label)
    return fig


def plot_donut(labels, values, title):
    """Creates an interactive donut chart for proportions (e.g., FT vs PT, Male vs Female)."""
    df_pie = pd.DataFrame({"Category": labels, "Count": values})
    fig = px.pie(
        df_pie,
        names="Category",
        values="Count",
        hole=0.45,
        title=title
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig


def plot_top_universities(uni_df, metric_col, title, top_n=10):
    """Horizontal bar chart of the top N universities for a given metric."""
    sub_df = uni_df[uni_df['Submission_Status'] == 'Submitted'].copy()
    top_df = sub_df.nlargest(top_n, metric_col).sort_values(by=metric_col, ascending=True)
    
    fig = px.bar(
        top_df,
        x=metric_col,
        y='university',
        color='owner',
        orientation='h',
        text_auto='.2s',
        title=title
    )
    fig.update_layout(xaxis_title=metric_col.replace("_", " "), yaxis_title="")
    return fig