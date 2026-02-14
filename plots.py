# ============================================================================
# ANIME RECOMMENDER V2 - VISUALIZATIONS
# ============================================================================
# This module creates mobile-friendly matplotlib charts.
# All charts are designed to stack vertically on small screens.
# ============================================================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import config

# Set style
plt.style.use('seaborn-v0_8-darkgrid')

# ============================================================================
# CHART HELPER FUNCTIONS
# ============================================================================

def setup_figure(figsize: tuple = (10, 6), dpi: int = config.PLOT_DPI):
    """
    Setup a figure with consistent styling.
    
    Args:
        figsize: Figure size as (width, height)
        dpi: DPI for rendering
        
    Returns:
        (fig, ax) tuple
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor('white')
    ax.set_facecolor('#f8f9fa')
    return fig, ax


def apply_theme(ax):
    """
    Apply consistent theme to axes.
    
    Args:
        ax: Matplotlib axes object
    """
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#ecf0f1')
    ax.spines['bottom'].set_color('#ecf0f1')
    ax.grid(True, alpha=0.2, linestyle='--')


def get_color_gradient(n_colors: int) -> list:
    """
    Generate a nice color gradient.
    
    Args:
        n_colors: Number of colors to generate
        
    Returns:
        List of hex colors
    """
    colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, n_colors))
    return colors


# ============================================================================
# CHART 1: SIMILARITY SCORES BAR CHART
# ============================================================================

def plot_similarity_scores(
    recommendations: pd.DataFrame,
    figsize: tuple = (10, 6)
) -> plt.Figure:
    """
    Create a horizontal bar chart of similarity scores.
    Shows how similar each recommendation is to the selected anime.
    
    Args:
        recommendations: DataFrame with 'title' and 'similarity_score'
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty or 'similarity_score' not in recommendations.columns:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Prepare data
    titles = recommendations['title'].values
    scores = recommendations['similarity_score'].values
    
    # Color by score (green = high similarity)
    colors = plt.cm.RdYlGn(scores)
    
    # Create horizontal bar chart
    bars = ax.barh(range(len(titles)), scores, color=colors, edgecolor='white', linewidth=1.5)
    
    # Customize
    ax.set_yticks(range(len(titles)))
    ax.set_yticklabels(titles, fontsize=10)
    ax.set_xlabel('Similarity Score', fontsize=11, fontweight='bold')
    ax.set_xlim(0, 1)
    ax.set_title('Similarity Scores', fontsize=13, fontweight='bold', pad=20)
    
    # Add value labels
    for i, (bar, score) in enumerate(zip(bars, scores)):
        ax.text(score + 0.02, bar.get_y() + bar.get_height()/2,
                f'{score:.2f}', va='center', fontsize=9, fontweight='bold')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 2: RATING COMPARISON
# ============================================================================

def plot_rating_comparison(
    selected_title: str,
    selected_rating: float,
    recommendations: pd.DataFrame,
    figsize: tuple = (10, 6)
) -> plt.Figure:
    """
    Create a bar chart comparing selected anime vs recommendations.
    
    Args:
        selected_title: Title of selected anime
        selected_rating: Rating of selected anime
        recommendations: DataFrame with 'title' and 'rating'
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    # Handle Series/scalar input - extract the value safely
    try:
        if isinstance(selected_rating, pd.Series):
            selected_rating = float(selected_rating.iloc[0])
        else:
            selected_rating = float(selected_rating)
            
        if isinstance(selected_title, pd.Series):
            selected_title = str(selected_title.iloc[0])
        else:
            selected_title = str(selected_title)
    except (IndexError, KeyError, TypeError, ValueError) as e:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Prepare data - ensure all ratings are numeric
    rec_ratings = pd.to_numeric(recommendations['rating'], errors='coerce').fillna(0).values[:10].astype(float).tolist()
    titles = [f"{selected_title[:15]}..."] + [t[:15] + "..." if len(t) > 15 else t 
                                              for t in recommendations['title'].values[:10]]
    ratings = [float(selected_rating)] + rec_ratings
    colors = [config.COLORS['primary']] + ['#4ECDC4'] * len(rec_ratings)
    
    # Create bar chart
    x_pos = np.arange(len(titles))
    bars = ax.bar(x_pos, ratings, color=colors, alpha=0.8, edgecolor='white', linewidth=1.5)
    
    # Customize
    ax.set_ylabel('Rating (out of 10)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Anime', fontsize=11, fontweight='bold')
    ax.set_title('Rating Comparison', fontsize=13, fontweight='bold', pad=20)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(titles, rotation=45, ha='right', fontsize=9)
    ax.set_ylim(0, 10)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 0.1,
                f'{height:.1f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 3: GENRE DISTRIBUTION
# ============================================================================

def plot_genre_distribution(
    selected_row: pd.Series,
    recommendations: pd.DataFrame,
    figsize: tuple = (12, 6)
) -> plt.Figure:
    """
    Create a comparison chart showing how well each recommendation MATCHES your anime.
    Shows: Overall match score, Rating match, Episode match, etc.
    
    Args:
        selected_row: Your selected anime data
        recommendations: Recommendation DataFrame
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Take top 10 recommendations
    top_recs = recommendations.head(10).copy()
    
    # Calculate match scores for each recommendation
    match_scores = []
    for idx, rec in top_recs.iterrows():
        # Rating match (how close is the rating?)
        rating_diff = abs(selected_row['rating'] - rec['rating'])
        rating_match = max(0, 10 - rating_diff * 2)  # Convert to 0-10 scale
        
        # Episode match (how similar is episode count?)
        ep_diff = abs(selected_row['episodes'] - rec['episodes'])
        max_ep_diff = max(selected_row['episodes'], rec['episodes'])
        episode_match = (1 - (ep_diff / max(max_ep_diff, 1))) * 10  # Convert to 0-10 scale
        
        # Year match (how close is the year?)
        year_diff = abs(selected_row['year'] - rec['year'])
        year_match = max(0, 10 - year_diff * 0.2)  # Convert to 0-10 scale
        
        # Overall match score (weighted average)
        overall_match = (rating_match * 0.4 + episode_match * 0.3 + year_match * 0.3)
        
        match_scores.append(overall_match)
    
    # Sort by match score
    sorted_indices = np.argsort(match_scores)[::-1]
    sorted_titles = [top_recs.iloc[i]['title'] for i in sorted_indices]
    sorted_scores = [match_scores[i] for i in sorted_indices]
    
    # Create bar chart
    x_pos = np.arange(len(sorted_titles))
    
    # Color bars based on match score (red=low, green=high)
    colors = []
    for score in sorted_scores:
        if score >= 8:
            colors.append('#95E1D3')  # Green - excellent match
        elif score >= 6:
            colors.append('#FFE66D')  # Yellow - good match
        else:
            colors.append('#FF6B6B')  # Red - moderate match
    
    bars = ax.barh(x_pos, sorted_scores, color=colors, edgecolor='white', linewidth=1.5)
    
    # Add value labels
    for i, (bar, score) in enumerate(zip(bars, sorted_scores)):
        width = bar.get_width()
        ax.text(width + 0.2, bar.get_y() + bar.get_height()/2,
                f'{score:.1f}/10', ha='left', va='center', 
                fontsize=9, fontweight='bold', color='#2c3e50')
    
    # Customize
    ax.set_yticks(x_pos)
    ax.set_yticklabels(sorted_titles, fontsize=10)
    ax.set_xlabel('Match Score (0-10)', fontsize=11, fontweight='bold')
    ax.set_title('How Well Each Recommendation Matches Your Anime\n(Based on Rating, Episodes, and Year)', 
                 fontsize=12, fontweight='bold', pad=20)
    ax.set_xlim(0, 10.5)
    
    # Add reference lines
    ax.axvline(8, color='#95E1D3', linestyle='--', alpha=0.3, linewidth=2, label='Excellent Match (8+)')
    ax.axvline(6, color='#FFE66D', linestyle='--', alpha=0.3, linewidth=2, label='Good Match (6+)')
    
    ax.legend(fontsize=9, loc='lower right')
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 4: EPISODES DISTRIBUTION
# ============================================================================

def plot_episode_distribution(
    selected_episodes: int,
    recommendations: pd.DataFrame,
    figsize: tuple = (10, 6)
) -> plt.Figure:
    """
    Create a side-by-side bar chart comparing episode counts.
    Shows selected anime vs each recommendation clearly.
    
    Args:
        selected_episodes: Episodes of selected anime
        recommendations: DataFrame with 'title' and 'episodes' columns
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Prepare data - take top 8 recommendations for clarity
    top_recs = recommendations.head(8).copy()
    
    # Create comparison data
    titles = ['Your Pick'] + top_recs['title'].tolist()
    episodes = [selected_episodes] + top_recs['episodes'].tolist()
    
    # Colors - selected anime in red, others in teal
    colors = [config.COLORS['primary']] + [config.COLORS['secondary']] * len(top_recs)
    
    # Create x positions
    x_pos = np.arange(len(titles))
    
    # Create bar chart
    bars = ax.bar(x_pos, episodes, color=colors, alpha=0.8, edgecolor='white', linewidth=1.5)
    
    # Customize
    ax.set_ylabel('Episode Count', fontsize=11, fontweight='bold')
    ax.set_title('Episode Count: Your Anime vs Recommendations', fontsize=13, fontweight='bold', pad=20)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(titles, rotation=45, ha='right', fontsize=9)
    
    # Add value labels on top of bars
    for bar, episode_count in zip(bars, episodes):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 15,
                f'{int(episode_count)}', ha='center', va='bottom', 
                fontsize=9, fontweight='bold', color='#2c3e50')
    
    # Add a horizontal line showing average
    avg_episodes = np.mean(episodes)
    ax.axhline(avg_episodes, color='#FFE66D', linestyle='--', linewidth=2, 
               alpha=0.7, label=f'Average: {avg_episodes:.0f} eps')
    
    ax.legend(fontsize=10, loc='upper right')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 5: SCATTER PLOT - RATING VS EPISODES
# ============================================================================

def plot_rating_vs_episodes(
    selected_title: str,
    selected_rating: float,
    selected_episodes: int,
    recommendations: pd.DataFrame,
    figsize: tuple = (10, 6)
) -> plt.Figure:
    """
    Create scatter plot of rating vs episodes for recommendations.
    
    Args:
        selected_title: Title of selected anime
        selected_rating: Rating of selected anime
        selected_episodes: Episodes of selected anime
        recommendations: DataFrame with 'rating' and 'episodes'
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Plot recommendations
    ax.scatter(recommendations['episodes'], recommendations['rating'],
              s=150, alpha=0.6, color='#4ECDC4', edgecolors='white', linewidth=1.5,
              label='Recommendations')
    
    # Plot selected anime
    ax.scatter([selected_episodes], [selected_rating],
              s=400, marker='*', color=config.COLORS['primary'], 
              edgecolors='white', linewidth=2, label='Selected', zorder=5)
    
    # Customize
    ax.set_xlabel('Episode Count', fontsize=11, fontweight='bold')
    ax.set_ylabel('Rating', fontsize=11, fontweight='bold')
    ax.set_title('Rating vs Episodes', fontsize=13, fontweight='bold', pad=20)
    ax.set_ylim(0, 10)
    ax.legend(fontsize=10, loc='best')
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle='--')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 6: YEAR DISTRIBUTION
# ============================================================================

def plot_year_distribution(
    selected_year: int,
    recommendations: pd.DataFrame,
    figsize: tuple = (10, 6)
) -> plt.Figure:
    """
    Create a timeline of anime releases.
    
    Args:
        selected_year: Release year of selected anime
        recommendations: DataFrame with 'year' column
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Count by year
    year_counts = recommendations['year'].value_counts().sort_index()
    
    # Plot
    ax.bar(year_counts.index, year_counts.values, color='#4ECDC4', 
           alpha=0.7, edgecolor='white', linewidth=1.5, width=0.8)
    
    # Add vertical line for selected year
    ax.axvline(selected_year, color=config.COLORS['primary'], linestyle='--',
               linewidth=2.5, label=f'Selected: {selected_year}')
    
    # Customize
    ax.set_xlabel('Release Year', fontsize=11, fontweight='bold')
    ax.set_ylabel('Count', fontsize=11, fontweight='bold')
    ax.set_title('Release Year Distribution', fontsize=13, fontweight='bold', pad=20)
    ax.legend(fontsize=10)
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig


# ============================================================================
# CHART 7: COMPARISON RADAR/PENTAGON (Alternative)
# ============================================================================

def plot_stats_comparison(
    selected_title: str,
    selected_row: pd.Series,
    recommendations: pd.DataFrame,
    figsize: tuple = (12, 6)
) -> plt.Figure:
    """
    Create a detailed comparison showing your anime vs EACH recommendation individually.
    Shows how similar/different each recommendation is in key metrics.
    
    Args:
        selected_title: Title of selected anime
        selected_row: Row from DataFrame with stats
        recommendations: Recommendation DataFrame with all recommendations
        figsize: Figure size
        
    Returns:
        Matplotlib figure object
    """
    if recommendations.empty:
        return None
    
    fig, ax = setup_figure(figsize=figsize)
    
    # Take top 8 recommendations
    top_recs = recommendations.head(8).copy()
    
    # Prepare data - show rating and episodes for each
    titles = ['Your Pick'] + top_recs['title'].tolist()
    ratings = [selected_row['rating']] + top_recs['rating'].tolist()
    episodes = [selected_row['episodes']] + top_recs['episodes'].tolist()
    
    # Create x positions for groups
    x = np.arange(len(titles))
    width = 0.35
    
    # Normalize episodes to 0-10 scale for comparison (max 1000 eps = 10)
    episodes_normalized = [ep / 100 for ep in episodes]  # So 1000 eps = 10
    
    # Colors - selected in red, recommendations in teal
    colors_rating = [config.COLORS['primary']] + [config.COLORS['secondary']] * len(top_recs)
    colors_episodes = [config.COLORS['primary']] + [config.COLORS['secondary']] * len(top_recs)
    
    # Create bars for ratings
    bars1 = ax.bar(x - width/2, ratings, width, label='Rating (out of 10)',
                   color=colors_rating, alpha=0.85, edgecolor='white', linewidth=1.5)
    
    # Create bars for episodes (normalized to 0-10 scale)
    bars2 = ax.bar(x + width/2, episodes_normalized, width, label='Episodes (÷100)',
                   color=colors_episodes, alpha=0.85, edgecolor='white', linewidth=1.5)
    
    # Add value labels on bars
    for bars, values, is_episodes in [(bars1, ratings, False), (bars2, episodes, True)]:
        for bar, value in zip(bars, values):
            height = bar.get_height()
            if is_episodes:
                label_text = f'{int(value)}'
            else:
                label_text = f'{value:.1f}'
            ax.text(bar.get_x() + bar.get_width()/2, height + 0.15,
                    label_text, ha='center', va='bottom', fontsize=8, fontweight='bold')
    
    # Customize
    ax.set_ylabel('Value', fontsize=11, fontweight='bold')
    ax.set_title('Individual Anime Comparison: Rating & Episodes\n(Your Anime in Red, Recommendations in Teal)', 
                 fontsize=12, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(titles, rotation=45, ha='right', fontsize=9)
    ax.set_ylim(0, 11)
    
    # Add horizontal reference lines
    ax.axhline(selected_row['rating'], color=config.COLORS['primary'], 
               linestyle=':', alpha=0.3, linewidth=2, label=f"Your Rating: {selected_row['rating']:.1f}")
    ax.axhline(selected_row['episodes']/100, color=config.COLORS['primary'], 
               linestyle=':', alpha=0.3, linewidth=2)
    
    ax.legend(fontsize=9, loc='upper right')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    apply_theme(ax)
    plt.tight_layout()
    
    return fig