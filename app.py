#!/usr/bin/env python3
# ============================================================================
# ANIME RECOMMENDER V2 - MAIN APPLICATION (WITH COMPREHENSIVE TABLE)
# ============================================================================
# Enhanced version with comprehensive anime table featuring:
# - Advanced filtering and search
# - Sortable columns
# - Pagination
# - Detailed view modal
# - Export functionality
# ============================================================================

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import config
import data_loader
import recommender
import plots
import anime_table
import matplotlib.pyplot as plt

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Apply custom CSS
st.markdown(config.CUSTOM_CSS, unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'dataset_loaded' not in st.session_state:
    st.session_state.dataset_loaded = False
    st.session_state.df = None
    st.session_state.similarity_matrix = None
    st.session_state.selected_anime = None
    st.session_state.active_mode = "Similar Anime"
    st.session_state.show_details = False
    st.session_state.active_tab = "recommendations"  # New: Track active tab
    st.session_state.rec_search_query = ""  # For Google-style search in recommendations tab


# ============================================================================
# DATA LOADING
# ============================================================================

def load_data():
    """Load and cache dataset using data_loader module."""
    try:
        df = data_loader.load_dataset()
        
        if df.empty:
            st.error("❌ Failed to load dataset")
            return pd.DataFrame(), None
        
        # Ensure string columns are properly typed
        df["title"] = df["title"].astype(str)
        df["genres"] = df["genres"].astype(str)
        df["audio_type"] = df["audio_type"].astype(str)
        
        # Ensure numeric columns are properly typed
        df["rating"] = pd.to_numeric(df["rating"], errors='coerce')
        df["episodes"] = pd.to_numeric(df["episodes"], errors='coerce').astype(int)
        df["year"] = pd.to_numeric(df["year"], errors='coerce').astype(int)
        
        if "popularity" not in df.columns:
            df["popularity"] = (df["rating"] * 10).astype(int)
        else:
            df["popularity"] = pd.to_numeric(df["popularity"], errors='coerce').astype(int)
        
        # Sort by title
        df = df.sort_values("title").reset_index(drop=True)
        
        # NOTE: With recommender_FAST, we don't pre-calculate similarity matrix
        # It's calculated on-demand when user requests recommendations
        sim_matrix = None  # Not needed for fast version
        
        return df, sim_matrix
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame(), None


# ============================================================================
# HEADER & HERO SECTION
# ============================================================================

def render_header():
    """Render the main header and hero section."""
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(f"""
        <div style="padding: 2rem 0;">
            <h1 style="margin: 0; font-size: 3rem; color: {config.COLORS['primary']};">
                {config.APP_ICON} Anime Recommender
            </h1>
            <p style="font-size: 1.1rem; color: {config.COLORS['text_light']}; margin: 0.5rem 0 0 0;">
                Discover anime you'll love with powerful search and recommendations
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="text-align: right; padding: 2rem 1rem;">
            <div style="background: linear-gradient(135deg, {config.COLORS['primary']} 0%, {config.COLORS['secondary']} 100%); 
                        padding: 1.5rem; border-radius: 10px; color: white;">
                <strong style="font-size: 1.2rem;">🎯 Multiple Discovery Modes</strong><br>
                <small>Browse database, get recommendations, or explore randomly</small>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# MAIN TAB NAVIGATION
# ============================================================================

def render_main_tabs(df: pd.DataFrame, similarity_matrix: np.ndarray):
    """Render main tab navigation between table view and recommendations."""
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Browse All Anime",
        "🎯 Get Recommendations", 
        "⚖️ Compare Anime",
        "📈 Statistics"
    ])
    
    with tab1:
        render_browse_tab(df)
    
    with tab2:
        render_recommendations_tab(df, similarity_matrix)
    
    with tab3:
        render_comparison_tab(df)
    
    with tab4:
        render_statistics_tab(df)


# ============================================================================
# TAB 1: BROWSE ALL ANIME (COMPREHENSIVE TABLE)
# ============================================================================

def render_browse_tab(df: pd.DataFrame):
    """Render the browse tab with comprehensive anime table."""
    st.markdown(f"""
        <div style='margin-bottom: 20px;'>
            <p style='color: {config.COLORS["text_light"]}; font-size: 1.1em;'>
                Browse the complete anime database with advanced filtering, sorting, and search capabilities.
                Click the 👁️ icon to view detailed information about any anime.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Render the comprehensive table
    anime_table.render_anime_table(df)


# ============================================================================
# TAB 2: RECOMMENDATIONS
# ============================================================================

def render_recommendations_tab(df: pd.DataFrame, similarity_matrix: np.ndarray):
    """Render the recommendations tab."""
    st.markdown(f"""
        <h2 style='color: {config.COLORS["primary"]}; margin-bottom: 1rem;'>
            🎯 Get Personalized Recommendations
        </h2>
    """, unsafe_allow_html=True)
    
    # Search section with dropdown (same as comparison tab)
    st.markdown("### 🔍 Search for an Anime")
    
    all_titles = sorted(df['title'].unique().tolist())
    
    if not all_titles:
        st.error("❌ No anime found in dataset!")
        return
    
    # Use selectbox with built-in search (same as comparison tab)
    initial_index = 0
    if st.session_state.selected_anime and st.session_state.selected_anime in all_titles:
        initial_index = all_titles.index(st.session_state.selected_anime)
    
    selected_anime = st.selectbox(
        "Type to search or select an anime:",
        options=all_titles,
        index=initial_index,
        key="rec_anime_selectbox",
        help="Type to filter and see suggestions in the dropdown"
    )
    
    # Update session state and display recommendations
    if selected_anime:
        st.session_state.selected_anime = selected_anime
        anime_data = df[df['title'] == selected_anime].iloc[0]
        
        # Show selected anime details
        render_detail_card(df, selected_anime)
        
        # Show recommendation modes
        render_recommendation_modes(df, anime_data, similarity_matrix)


def render_detail_card(df: pd.DataFrame, selected_title: str):
    """Render detailed information card for selected anime."""
    anime_data = df[df['title'] == selected_title]
    
    if anime_data.empty:
        st.error(f"❌ Could not find '{selected_title}' in dataset")
        return
    
    anime_data = anime_data.iloc[0]
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {config.COLORS['primary']} 0%, {config.COLORS['secondary']} 100%); 
                    color: white; padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;">
            <h3 style="margin: 0; color: white; font-size: 1.8rem;">{selected_title}</h3>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">{anime_data['genres']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; text-align: center;'>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Rating</p>
            <h2 style='color: white; margin: 5px 0;'>{anime_data['rating']}/10 ⭐</h2>
            <p style='color: {config.COLORS["secondary"]}; margin: 5px 0; font-size: 0.9em;'>{anime_data['episodes']} eps</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; text-align: center;'>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Audio</p>
            <h3 style='color: white; margin: 5px 0;'>{anime_data.get('audio_type', 'Sub')} 🎧</h3>
            <p style='color: #888; margin: 5px 0; font-size: 0.8em;'>Year: {anime_data['year']}</p>
        </div>
        """, unsafe_allow_html=True)


def render_recommendation_modes(df: pd.DataFrame, anime_data: pd.Series, similarity_matrix: np.ndarray):
    """Render the three recommendation modes."""
    st.markdown("---")
    st.markdown("### 🎲 Choose Your Discovery Mode")
    
    mode_tabs = st.tabs([
        "🔄 Similar Anime",
        "🎯 Preference-Based",
        "🎰 Random Discovery"
    ])
    
    with mode_tabs[0]:
        render_similar_anime_mode(df, anime_data, similarity_matrix)
    
    with mode_tabs[1]:
        render_preference_mode(df)
    
    with mode_tabs[2]:
        render_random_mode(df)


def render_similar_anime_mode(df: pd.DataFrame, anime_data: pd.Series, similarity_matrix: np.ndarray):
    """Mode 1: Similar Anime recommendations."""
    st.markdown("""
    Find anime similar to your selection based on **genres, rating, episode count, and release year**.
    """)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        n_recommendations = st.slider(
            "Number of recommendations",
            min_value=5,
            max_value=20,
            value=10,
            key="similar_count"
        )
    
    with col2:
        exclude_genres_list = [g.strip() for g in str(anime_data['genres']).split(',')]
        exclude_genres = st.multiselect(
            "Exclude genres",
            options=exclude_genres_list,
            key="exclude_genres"
        )
    
    # Get recommendations
    recommendations = recommender.get_similar_anime(
        title=anime_data['title'],
        df=df,
        n_recommendations=n_recommendations,
        exclude_genres=exclude_genres
    )
    
    if not recommendations.empty:
        st.markdown(f"### 📺 Top {len(recommendations)} Similar Anime")
        display_recommendations(recommendations, show_similarity=True)
        render_visualizations(anime_data, recommendations, df)
    else:
        st.warning("No recommendations found with current filters.")


def render_preference_mode(df: pd.DataFrame):
    """Mode 2: Preference-based recommendations."""
    st.markdown("""
    Specify your preferences and get anime that match your criteria.
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Rating Range**")
        rating_range = st.slider(
            "Rating",
            0.0, 10.0, (7.0, 10.0), 0.1,
            key="pref_rating",
            label_visibility="collapsed"
        )
        
        st.markdown("**Episode Range**")
        episode_range = st.slider(
            "Episodes",
            int(df['episodes'].min()),
            int(df['episodes'].max()),
            (1, 100),
            key="pref_episodes",
            label_visibility="collapsed"
        )
    
    with col2:
        all_genres = set()
        for genres_str in df['genres']:
            for genre in str(genres_str).split(','):
                all_genres.add(genre.strip())
        
        selected_genres = st.multiselect(
            "Preferred Genres",
            options=sorted(all_genres),
            key="pref_genres"
        )
    
    with col3:
        audio_types = st.multiselect(
            "Audio Type",
            options=sorted(df['audio_type'].unique()),
            default=["Sub", "Sub/Dub"],
            key="pref_audio"
        )
        
        n_recommendations = st.number_input(
            "Number of results",
            min_value=5,
            max_value=50,
            value=10,
            key="pref_count"
        )
    
    # Get recommendations
    recommendations = recommender.get_preference_based_recommendations(
        df=df,
        min_rating=rating_range[0],
        max_rating=rating_range[1],
        genres=selected_genres,
        min_episodes=episode_range[0],
        max_episodes=episode_range[1],
        audio_types=audio_types,
        n_recommendations=n_recommendations
    )
    
    if not recommendations.empty:
        st.markdown(f"### 🎯 Found {len(recommendations)} Matching Anime")
        display_recommendations(recommendations, show_similarity=False)
    else:
        st.warning("No anime found matching your preferences. Try adjusting your filters.")


def render_random_mode(df: pd.DataFrame):
    """Mode 3: Random discovery."""
    st.markdown("""
    Discover hidden gems! Get random anime recommendations with optional quality filters.
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        min_rating = st.slider(
            "Minimum Rating",
            0.0, 10.0, 7.5, 0.1,
            key="random_rating"
        )
    
    with col2:
        all_genres = set()
        for genres_str in df['genres']:
            for genre in str(genres_str).split(','):
                all_genres.add(genre.strip())
        
        filter_genres = st.multiselect(
            "Optional Genre Filter",
            options=sorted(all_genres),
            key="random_genres"
        )
    
    with col3:
        audio_filter = st.multiselect(
            "Audio Type",
            options=sorted(df['audio_type'].unique()),
            key="random_audio"
        )
        
        n_recommendations = st.slider(
            "Number of recommendations",
            5, 20, 10,
            key="random_count"
        )
    
    if st.button("🎲 Get Random Recommendations", key="random_btn", use_container_width=True):
        recommendations = recommender.get_random_discovery(
            df=df,
            min_rating=min_rating,
            genres=filter_genres if filter_genres else None,
            audio_types=audio_filter if audio_filter else None,
            n_recommendations=n_recommendations,
            random_state=np.random.randint(0, 10000)
        )
        
        if not recommendations.empty:
            st.markdown(f"### 🎰 {len(recommendations)} Random Discoveries")
            display_recommendations(recommendations, show_similarity=False)
        else:
            st.warning("No anime found with current filters.")


def display_recommendations(recommendations: pd.DataFrame, show_similarity: bool = False):
    """Display recommendations in a card layout."""
    for idx, row in recommendations.iterrows():
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
            
            with col1:
                st.markdown(f"""
                    <div style='background: linear-gradient(135deg, #1e1e1e 0%, #2d2d2d 100%);
                                padding: 15px; border-radius: 8px; border-left: 4px solid {config.COLORS["primary"]};'>
                        <h4 style='margin: 0; color: white;'>{row['title']}</h4>
                        <p style='margin: 5px 0 0 0; color: #bbb; font-size: 0.9em;'>{row['genres']}</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div style='background: #2d2d2d; padding: 15px; border-radius: 8px; text-align: center;'>
                        <span style='color: #4ade80; font-size: 1.2em; font-weight: bold;'>
                            ⭐ {row['rating']}
                        </span>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                    <div style='background: #2d2d2d; padding: 15px; border-radius: 8px; text-align: center;'>
                        <span style='color: #60a5fa;'>📺 {row['episodes']}</span>
                    </div>
                """, unsafe_allow_html=True)
            
            with col4:
                audio_color = "#10b981" if row['audio_type'] == "Sub/Dub" else "#3b82f6"
                st.markdown(f"""
                    <div style='background: #2d2d2d; padding: 15px; border-radius: 8px; text-align: center;'>
                        <span style='color: {audio_color};'>🎧 {row['audio_type']}</span>
                    </div>
                """, unsafe_allow_html=True)
            
            if show_similarity and 'similarity_score' in row:
                st.markdown(f"""
                    <div style='margin-top: 5px; font-size: 0.85em; color: {config.COLORS["accent"]};'>
                        Similarity: {row['similarity_score']:.2%}
                    </div>
                """, unsafe_allow_html=True)
        
        st.markdown("<div style='margin: 10px 0;'></div>", unsafe_allow_html=True)


def render_visualizations(anime_data: pd.Series, recommendations: pd.DataFrame, df: pd.DataFrame):
    """Render visualization charts."""
    st.markdown("---")
    st.markdown("### 📊 Visual Analysis")
    
    viz_tabs = st.tabs([
        "📊 Similarity Scores",
        "⭐ Rating Comparison",
        "🎭 Genre Distribution"
    ])
    
    with viz_tabs[0]:
        if 'similarity_score' in recommendations.columns:
            fig = plots.plot_similarity_scores(recommendations)
            if fig:
                st.pyplot(fig)
                plt.close()
    
    with viz_tabs[1]:
        # Fix: plot_rating_comparison expects (title, rating, recommendations)
        fig = plots.plot_rating_comparison(
            selected_title=anime_data['title'],
            selected_rating=anime_data['rating'],
            recommendations=recommendations
        )
        if fig:
            st.pyplot(fig)
            plt.close()
    
    with viz_tabs[2]:
        fig = plots.plot_genre_distribution(anime_data, recommendations)
        if fig:
            st.pyplot(fig)
            plt.close()


# ============================================================================
# TAB 3: COMPARISON
# ============================================================================

def render_comparison_tab(df: pd.DataFrame):
    """Render anime comparison tab."""
    st.markdown(f"""
        <h2 style='color: {config.COLORS["primary"]}; margin-bottom: 1rem;'>
            ⚖️ Compare Two Anime Side-by-Side
        </h2>
    """, unsafe_allow_html=True)
    
    comparison_anime_list = sorted(df['title'].unique().tolist())
    
    col1, col2 = st.columns(2)
    
    with col1:
        anime1 = st.selectbox(
            "Select First Anime",
            options=comparison_anime_list,
            index=0,
            key="compare_anime1"
        )
    
    with col2:
        anime2 = st.selectbox(
            "Select Second Anime",
            options=comparison_anime_list,
            index=min(1, len(comparison_anime_list)-1),
            key="compare_anime2"
        )
    
    if anime1 and anime2 and anime1 != anime2:
        anime1_data = df[df['title'] == anime1].iloc[0]
        anime2_data = df[df['title'] == anime2].iloc[0]
        
        st.markdown("---")
        st.markdown(f"### 📈 Comparing **{anime1}** vs **{anime2}**")
        
        # Display metrics
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        with metric_col1:
            st.metric(
                "Rating (Anime 1)",
                f"{anime1_data['rating']}/10",
                delta=f"{anime1_data['rating'] - anime2_data['rating']:.1f}"
            )
        with metric_col2:
            st.metric(
                "Rating (Anime 2)",
                f"{anime2_data['rating']}/10"
            )
        with metric_col3:
            st.metric(
                "Episodes (Anime 1)",
                f"{anime1_data['episodes']}",
                delta=f"{anime1_data['episodes'] - anime2_data['episodes']}"
            )
        with metric_col4:
            st.metric(
                "Episodes (Anime 2)",
                f"{anime2_data['episodes']}"
            )
        
        # Comparison table
        st.markdown("#### 📋 Detailed Comparison")
        comparison_table = pd.DataFrame({
            'Attribute': ['Title', 'Genres', 'Rating', 'Episodes', 'Year', 'Audio Type'],
            str(anime1): [
                str(anime1_data['title']),
                str(anime1_data['genres']),
                f"{float(anime1_data['rating']):.1f}/10",
                str(int(anime1_data['episodes'])),
                str(int(anime1_data['year'])),
                str(anime1_data['audio_type'])
            ],
            str(anime2): [
                str(anime2_data['title']),
                str(anime2_data['genres']),
                f"{float(anime2_data['rating']):.1f}/10",
                str(int(anime2_data['episodes'])),
                str(int(anime2_data['year'])),
                str(anime2_data['audio_type'])
            ]
        })
        
        st.dataframe(comparison_table, use_container_width=True)
        
    elif anime1 == anime2:
        st.warning("⚠️ Please select different anime to compare")


# ============================================================================
# TAB 4: STATISTICS
# ============================================================================

def render_statistics_tab(df: pd.DataFrame):
    """Render statistics and dataset insights tab."""
    st.markdown(f"""
        <h2 style='color: {config.COLORS["primary"]}; margin-bottom: 1rem;'>
            📈 Dataset Statistics & Insights
        </h2>
    """, unsafe_allow_html=True)
    
    info = data_loader.get_dataset_info(df)
    
    # Overall statistics
    st.markdown("### 📊 Overall Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Anime", f"{info['total_anime']}")
    with col2:
        st.metric("Average Rating", f"{info['rating_mean']:.2f}⭐")
    with col3:
        st.metric("Total Episodes", f"{df['episodes'].sum():,}")
    with col4:
        st.metric("Unique Genres", f"{info['unique_genres']}")
    
    # Genre breakdown
    st.markdown("---")
    st.markdown("### 🎭 Genre Breakdown")
    
    genre_stats = {}
    for _, row in df.iterrows():
        genres = [g.strip().lower() for g in str(row['genres']).split(',')]
        for genre in genres:
            genre_stats[genre] = genre_stats.get(genre, 0) + 1
    
    sorted_genres = sorted(genre_stats.items(), key=lambda x: x[1], reverse=True)
    
    col1, col2 = st.columns(2)
    with col1:
        for genre, count in sorted_genres[:len(sorted_genres)//2]:
            pct = (count / len(df)) * 100
            st.write(f"**{genre.title()}**: {count} anime ({pct:.1f}%)")
    with col2:
        for genre, count in sorted_genres[len(sorted_genres)//2:]:
            pct = (count / len(df)) * 100
            st.write(f"**{genre.title()}**: {count} anime ({pct:.1f}%)")
    
    # Audio availability
    st.markdown("---")
    st.markdown("### 🎵 Audio Availability")
    
    audio_stats = df['audio_type'].value_counts()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        sub_count = audio_stats.get('Sub', 0) + audio_stats.get('Sub/Dub', 0)
        st.metric("Subtitled Anime", f"{sub_count}")
    with col2:
        dub_count = audio_stats.get('Dub', 0) + audio_stats.get('Sub/Dub', 0)
        st.metric("Dubbed Anime", f"{dub_count}")
    with col3:
        st.metric("Both Available", f"{audio_stats.get('Sub/Dub', 0)}")


# ============================================================================
# FOOTER
# ============================================================================

def render_footer():
    """Render footer."""
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; padding: 20px; color: #888;'>
            <p><strong>Made with ❤️ using Streamlit</strong></p>
            <p>Discover your next favorite anime with powerful search and personalized recommendations!</p>
        </div>
    """, unsafe_allow_html=True)


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application."""
    
    # Load data
    df, similarity_matrix = load_data()
    
    if df.empty:
        st.error("❌ Failed to load dataset. Please check config.py")
        return
    
    # Render header
    render_header()
    
    st.markdown("---")
    
    # Render main tabs
    render_main_tabs(df, similarity_matrix)
    
    # Render footer
    render_footer()


if __name__ == "__main__":
    main()