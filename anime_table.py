# ============================================================================
# ANIME RECOMMENDER V2 - COMPREHENSIVE ANIME TABLE
# ============================================================================
# Advanced table component with filtering, sorting, pagination, and export
# ============================================================================

import streamlit as st
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any
import config

# ============================================================================
# TABLE CONFIGURATION
# ============================================================================

TABLE_CONFIG = {
    "items_per_page": 20,
    "items_per_page_options": [10, 20, 50, 100],
    "default_sort_column": "rating",
    "default_sort_order": "desc",
    "columns_display": {
        "title": {"label": "Title", "width": "20%", "searchable": True},
        "genres": {"label": "Genres", "width": "20%", "searchable": True},
        "rating": {"label": "Rating", "width": "10%", "searchable": False},
        "episodes": {"label": "Episodes", "width": "10%", "searchable": False},
        "year": {"label": "Year", "width": "10%", "searchable": False},
        "audio_type": {"label": "Audio", "width": "10%", "searchable": False},
        "popularity": {"label": "Popularity", "width": "10%", "searchable": False},
    }
}


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_table_state():
    """Initialize session state for table component."""
    if 'table_page' not in st.session_state:
        st.session_state.table_page = 0
    if 'table_items_per_page' not in st.session_state:
        st.session_state.table_items_per_page = TABLE_CONFIG["items_per_page"]
    if 'table_sort_column' not in st.session_state:
        st.session_state.table_sort_column = TABLE_CONFIG["default_sort_column"]
    if 'table_sort_order' not in st.session_state:
        st.session_state.table_sort_order = TABLE_CONFIG["default_sort_order"]
    if 'table_search_query' not in st.session_state:
        st.session_state.table_search_query = ""
    if 'table_filters' not in st.session_state:
        st.session_state.table_filters = {
            "genres": [],
            "rating_min": 0.0,
            "rating_max": 10.0,
            "episodes_min": 0,
            "episodes_max": 10000,
            "year_min": 1960,
            "year_max": 2030,
            "audio_types": []
        }
    if 'table_selected_row' not in st.session_state:
        st.session_state.table_selected_row = None
    if 'table_show_details' not in st.session_state:
        st.session_state.table_show_details = False


# ============================================================================
# FILTERING FUNCTIONS
# ============================================================================

def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all active filters to the dataframe."""
    filtered_df = df.copy()
    filters = st.session_state.table_filters
    
    # Search query filter
    if st.session_state.table_search_query:
        query = st.session_state.table_search_query.lower()
        mask = (
            filtered_df['title'].str.lower().str.contains(query, na=False) |
            filtered_df['genres'].str.lower().str.contains(query, na=False)
        )
        filtered_df = filtered_df[mask]
    
    # Genre filter
    if filters["genres"]:
        genre_mask = filtered_df['genres'].apply(
            lambda x: any(g.lower() in str(x).lower() for g in filters["genres"])
        )
        filtered_df = filtered_df[genre_mask]
    
    # Rating filter
    filtered_df = filtered_df[
        (filtered_df['rating'] >= filters["rating_min"]) &
        (filtered_df['rating'] <= filters["rating_max"])
    ]
    
    # Episodes filter
    filtered_df = filtered_df[
        (filtered_df['episodes'] >= filters["episodes_min"]) &
        (filtered_df['episodes'] <= filters["episodes_max"])
    ]
    
    # Year filter
    filtered_df = filtered_df[
        (filtered_df['year'] >= filters["year_min"]) &
        (filtered_df['year'] <= filters["year_max"])
    ]
    
    # Audio type filter
    if filters["audio_types"]:
        filtered_df = filtered_df[filtered_df['audio_type'].isin(filters["audio_types"])]
    
    return filtered_df


def apply_sorting(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sorting to the dataframe."""
    if st.session_state.table_sort_column in df.columns:
        ascending = st.session_state.table_sort_order == "asc"
        return df.sort_values(
            by=st.session_state.table_sort_column,
            ascending=ascending
        ).reset_index(drop=True)
    return df


# ============================================================================
# PAGINATION FUNCTIONS
# ============================================================================

def get_paginated_data(df: pd.DataFrame) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Get paginated subset of dataframe with pagination info."""
    total_items = len(df)
    items_per_page = st.session_state.table_items_per_page
    total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)
    
    # Ensure current page is valid
    if st.session_state.table_page >= total_pages:
        st.session_state.table_page = max(0, total_pages - 1)
    
    start_idx = st.session_state.table_page * items_per_page
    end_idx = min(start_idx + items_per_page, total_items)
    
    pagination_info = {
        "total_items": total_items,
        "total_pages": total_pages,
        "current_page": st.session_state.table_page + 1,
        "items_per_page": items_per_page,
        "start_idx": start_idx + 1,
        "end_idx": end_idx
    }
    
    return df.iloc[start_idx:end_idx], pagination_info


# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_search_and_controls(df: pd.DataFrame):
    """Render search bar and table controls."""
    st.markdown(f"""
        <h2 style='color: {config.COLORS["primary"]}; margin-bottom: 1rem;'>
            📊 Complete Anime Database
        </h2>
    """, unsafe_allow_html=True)
    
    # Search and quick filters row
    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
    
    with col1:
        # Real-time search without "Press Enter" message
        st.markdown("""
            <style>
                /* Hide the "Press Enter to apply" message */
                div[data-testid="stTextInput"] > div > div > div > div:last-child {
                    display: none !important;
                }
            </style>
        """, unsafe_allow_html=True)
        
        search_query = st.text_input(
            "🔍 Search by title or genre",
            value=st.session_state.table_search_query,
            placeholder="Type to search... (real-time filtering)",
            key="search_input",
            label_visibility="collapsed",
            help="Start typing to filter results in real-time"
        )
        if search_query != st.session_state.table_search_query:
            st.session_state.table_search_query = search_query
            st.session_state.table_page = 0  # Reset to first page on search
            st.rerun()
    
    with col2:
        items_per_page = st.selectbox(
            "Items per page",
            options=TABLE_CONFIG["items_per_page_options"],
            index=TABLE_CONFIG["items_per_page_options"].index(st.session_state.table_items_per_page),
            key="items_per_page_select",
            label_visibility="collapsed"
        )
        if items_per_page != st.session_state.table_items_per_page:
            st.session_state.table_items_per_page = items_per_page
            st.session_state.table_page = 0
            st.rerun()
    
    with col3:
        if st.button("🔄 Reset Filters", use_container_width=True):
            st.session_state.table_filters = {
                "genres": [],
                "rating_min": 0.0,
                "rating_max": 10.0,
                "episodes_min": 0,
                "episodes_max": 10000,
                "year_min": 1960,
                "year_max": 2030,
                "audio_types": []
            }
            st.session_state.table_search_query = ""
            st.session_state.table_page = 0
            st.rerun()
    
    with col4:
        if st.button("💾 Export CSV", use_container_width=True):
            csv = df.to_csv(index=False)
            st.download_button(
                label="⬇️ Download",
                data=csv,
                file_name="anime_data.csv",
                mime="text/csv",
                use_container_width=True
            )


def render_advanced_filters(df: pd.DataFrame):
    """Render advanced filtering panel."""
    with st.expander("🎛️ Advanced Filters", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Rating Range**")
            rating_range = st.slider(
                "Rating",
                min_value=0.0,
                max_value=10.0,
                value=(st.session_state.table_filters["rating_min"], 
                       st.session_state.table_filters["rating_max"]),
                step=0.1,
                key="rating_slider",
                label_visibility="collapsed"
            )
            
            st.markdown("**Episode Range**")
            episodes_range = st.slider(
                "Episodes",
                min_value=int(df['episodes'].min()),
                max_value=int(df['episodes'].max()),
                value=(st.session_state.table_filters["episodes_min"],
                       min(st.session_state.table_filters["episodes_max"], int(df['episodes'].max()))),
                key="episodes_slider",
                label_visibility="collapsed"
            )
        
        with col2:
            st.markdown("**Year Range**")
            year_range = st.slider(
                "Year",
                min_value=int(df['year'].min()),
                max_value=int(df['year'].max()),
                value=(max(st.session_state.table_filters["year_min"], int(df['year'].min())),
                       min(st.session_state.table_filters["year_max"], int(df['year'].max()))),
                key="year_slider",
                label_visibility="collapsed"
            )
            
            st.markdown("**Audio Type**")
            audio_types = st.multiselect(
                "Audio",
                options=sorted(df['audio_type'].unique()),
                default=st.session_state.table_filters["audio_types"],
                key="audio_multiselect",
                label_visibility="collapsed"
            )
        
        with col3:
            st.markdown("**Genres**")
            # Extract all unique genres
            all_genres = set()
            for genres_str in df['genres']:
                for genre in str(genres_str).split(','):
                    all_genres.add(genre.strip())
            
            selected_genres = st.multiselect(
                "Genres",
                options=sorted(all_genres),
                default=st.session_state.table_filters["genres"],
                key="genre_multiselect",
                label_visibility="collapsed"
            )
        
        # Apply button
        col_apply, col_clear = st.columns([1, 1])
        with col_apply:
            if st.button("✅ Apply Filters", use_container_width=True):
                st.session_state.table_filters.update({
                    "rating_min": rating_range[0],
                    "rating_max": rating_range[1],
                    "episodes_min": episodes_range[0],
                    "episodes_max": episodes_range[1],
                    "year_min": year_range[0],
                    "year_max": year_range[1],
                    "audio_types": audio_types,
                    "genres": selected_genres
                })
                st.session_state.table_page = 0
                st.rerun()
        
        with col_clear:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.table_filters = {
                    "genres": [],
                    "rating_min": 0.0,
                    "rating_max": 10.0,
                    "episodes_min": 0,
                    "episodes_max": 10000,
                    "year_min": 1960,
                    "year_max": 2030,
                    "audio_types": []
                }
                st.session_state.table_page = 0
                st.rerun()


def render_table_header():
    """Render sortable table header."""
    header_cols = st.columns([3, 3, 1.5, 1.5, 1.5, 1.5, 1.5, 1])
    
    headers = [
        ("title", "📝 Title"),
        ("genres", "🎭 Genres"),
        ("rating", "⭐ Rating"),
        ("episodes", "📺 Episodes"),
        ("year", "📅 Year"),
        ("audio_type", "🎧 Audio"),
        ("popularity", "🔥 Popularity"),
        ("actions", "🔍 Actions")
    ]
    
    for col, (col_name, label) in zip(header_cols, headers):
        with col:
            if col_name != "actions":
                # Create sort button
                sort_icon = ""
                if st.session_state.table_sort_column == col_name:
                    sort_icon = " ↓" if st.session_state.table_sort_order == "desc" else " ↑"
                
                if st.button(f"{label}{sort_icon}", key=f"sort_{col_name}", use_container_width=True):
                    if st.session_state.table_sort_column == col_name:
                        # Toggle sort order
                        st.session_state.table_sort_order = "desc" if st.session_state.table_sort_order == "asc" else "asc"
                    else:
                        st.session_state.table_sort_column = col_name
                        st.session_state.table_sort_order = "desc"
                    st.rerun()
            else:
                st.markdown(f"**{label}**")


def render_table_row(row: pd.Series, row_idx: int):
    """Render a single table row with styling."""
    # Determine row color based on rating
    if row['rating'] >= 9.0:
        bg_color = "#1a3d1a"  # Dark green for excellent
    elif row['rating'] >= 8.0:
        bg_color = "#1a2d3d"  # Dark blue for good
    elif row['rating'] >= 7.0:
        bg_color = "#2d2d1a"  # Dark yellow for decent
    else:
        bg_color = "#2d1a1a"  # Dark red for lower rated
    
    # Create columns for each field
    cols = st.columns([3, 3, 1.5, 1.5, 1.5, 1.5, 1.5, 1])
    
    with cols[0]:  # Title
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; 
                        border-left: 3px solid {config.COLORS["primary"]}; min-height: 50px;
                        display: flex; align-items: center;'>
                <strong>{row['title']}</strong>
            </div>
        """, unsafe_allow_html=True)
    
    with cols[1]:  # Genres
        genres_short = str(row['genres'])[:40] + "..." if len(str(row['genres'])) > 40 else str(row['genres'])
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; font-size: 0.9em; color: #bbb;'>
                {genres_short}
            </div>
        """, unsafe_allow_html=True)
    
    with cols[2]:  # Rating
        rating_color = "#4ade80" if row['rating'] >= 9.0 else "#60a5fa" if row['rating'] >= 8.0 else "#fbbf24"
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; justify-content: center;'>
                <strong style='color: {rating_color}; font-size: 1.1em;'>{row['rating']}</strong>
            </div>
        """, unsafe_allow_html=True)
    
    with cols[3]:  # Episodes
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; justify-content: center;'>
                {row['episodes']}
            </div>
        """, unsafe_allow_html=True)
    
    with cols[4]:  # Year
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; justify-content: center;'>
                {row['year']}
            </div>
        """, unsafe_allow_html=True)
    
    with cols[5]:  # Audio Type
        audio_badge_color = "#10b981" if row['audio_type'] == "Sub/Dub" else "#3b82f6" if row['audio_type'] == "Sub" else "#f59e0b"
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; justify-content: center;'>
                <span style='background: {audio_badge_color}; padding: 4px 8px; border-radius: 4px; font-size: 0.8em;'>
                    {row['audio_type']}
                </span>
            </div>
        """, unsafe_allow_html=True)
    
    with cols[6]:  # Popularity
        pop_pct = min(100, max(0, row.get('popularity', 50)))
        st.markdown(f"""
            <div style='background: {bg_color}; padding: 10px; border-radius: 5px; min-height: 50px;
                        display: flex; align-items: center; justify-content: center;'>
                <div style='width: 100%; background: #333; border-radius: 3px; height: 8px;'>
                    <div style='width: {pop_pct}%; background: {config.COLORS["secondary"]}; 
                                height: 100%; border-radius: 3px;'></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with cols[7]:  # Actions
        if st.button("👁️", key=f"view_{row_idx}", help="View details", use_container_width=True):
            st.session_state.table_selected_row = row_idx
            st.session_state.table_show_details = True
            st.rerun()


def render_anime_details(row: pd.Series):
    """Render detailed view of selected anime."""
    st.markdown("---")
    
    # Header with close button
    col1, col2 = st.columns([6, 1])
    with col1:
        st.markdown(f"""
            <h2 style='color: {config.COLORS["primary"]}; margin: 0;'>
                📖 {row['title']}
            </h2>
        """, unsafe_allow_html=True)
    with col2:
        if st.button("✖️ Close", use_container_width=True):
            st.session_state.table_show_details = False
            st.session_state.table_selected_row = None
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main info cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, {config.COLORS["primary"]} 0%, {config.COLORS["secondary"]} 100%);
                        padding: 20px; border-radius: 10px; text-align: center; color: white;'>
                <h3 style='margin: 0; color: white;'>{row['rating']}</h3>
                <p style='margin: 5px 0 0 0; opacity: 0.9;'>Rating</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, {config.COLORS["secondary"]} 0%, {config.COLORS["accent"]} 100%);
                        padding: 20px; border-radius: 10px; text-align: center; color: white;'>
                <h3 style='margin: 0; color: white;'>{row['episodes']}</h3>
                <p style='margin: 5px 0 0 0; opacity: 0.9;'>Episodes</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, {config.COLORS["accent"]} 0%, {config.COLORS["primary"]} 100%);
                        padding: 20px; border-radius: 10px; text-align: center; color: white;'>
                <h3 style='margin: 0; color: white;'>{row['year']}</h3>
                <p style='margin: 5px 0 0 0; opacity: 0.9;'>Year</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                        padding: 20px; border-radius: 10px; text-align: center; color: white;'>
                <h3 style='margin: 0; color: white;'>{row['audio_type']}</h3>
                <p style='margin: 5px 0 0 0; opacity: 0.9;'>Audio</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Genres section
    st.markdown("### 🎭 Genres")
    genres_list = [g.strip() for g in str(row['genres']).split(',')]
    genres_html = " ".join([
        f"<span style='background: {config.COLORS['primary']}; padding: 5px 12px; border-radius: 15px; "
        f"margin: 5px; display: inline-block; color: white; font-size: 0.9em;'>{genre}</span>"
        for genre in genres_list
    ])
    st.markdown(f"<div style='margin: 10px 0;'>{genres_html}</div>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional info
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Statistics")
        st.markdown(f"""
            <div style='background: #1e1e1e; padding: 15px; border-radius: 8px; border-left: 4px solid {config.COLORS["primary"]};'>
                <p style='margin: 5px 0;'><strong>Popularity Score:</strong> {row.get('popularity', 'N/A')}/100</p>
                <p style='margin: 5px 0;'><strong>Total Episodes:</strong> {row['episodes']}</p>
                <p style='margin: 5px 0;'><strong>Release Year:</strong> {row['year']}</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 🎬 Quick Info")
        episode_type = "Movie" if row['episodes'] == 1 else "Series"
        rating_class = "Masterpiece" if row['rating'] >= 9.0 else "Excellent" if row['rating'] >= 8.5 else "Great" if row['rating'] >= 8.0 else "Good"
        
        st.markdown(f"""
            <div style='background: #1e1e1e; padding: 15px; border-radius: 8px; border-left: 4px solid {config.COLORS["secondary"]};'>
                <p style='margin: 5px 0;'><strong>Type:</strong> {episode_type}</p>
                <p style='margin: 5px 0;'><strong>Rating Class:</strong> {rating_class}</p>
                <p style='margin: 5px 0;'><strong>Audio Available:</strong> {row['audio_type']}</p>
            </div>
        """, unsafe_allow_html=True)


def render_pagination_controls(pagination_info: Dict[str, Any]):
    """Render pagination controls."""
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        st.markdown(f"""
            <div style='padding: 10px; text-align: left;'>
                Showing <strong>{pagination_info['start_idx']}-{pagination_info['end_idx']}</strong> 
                of <strong>{pagination_info['total_items']}</strong> anime
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Pagination buttons
        pagination_cols = st.columns([1, 1, 3, 1, 1])
        
        with pagination_cols[0]:
            if st.button("⏮️ First", disabled=(st.session_state.table_page == 0), use_container_width=True):
                st.session_state.table_page = 0
                st.rerun()
        
        with pagination_cols[1]:
            if st.button("◀️ Prev", disabled=(st.session_state.table_page == 0), use_container_width=True):
                st.session_state.table_page -= 1
                st.rerun()
        
        with pagination_cols[2]:
            st.markdown(f"""
                <div style='text-align: center; padding: 10px;'>
                    <strong>Page {pagination_info['current_page']} of {pagination_info['total_pages']}</strong>
                </div>
            """, unsafe_allow_html=True)
        
        with pagination_cols[3]:
            if st.button("Next ▶️", 
                        disabled=(st.session_state.table_page >= pagination_info['total_pages'] - 1),
                        use_container_width=True):
                st.session_state.table_page += 1
                st.rerun()
        
        with pagination_cols[4]:
            if st.button("Last ⏭️", 
                        disabled=(st.session_state.table_page >= pagination_info['total_pages'] - 1),
                        use_container_width=True):
                st.session_state.table_page = pagination_info['total_pages'] - 1
                st.rerun()
    
    with col3:
        # Quick page jump
        page_number = st.number_input(
            "Go to page",
            min_value=1,
            max_value=pagination_info['total_pages'],
            value=pagination_info['current_page'],
            key="page_jump",
            label_visibility="collapsed"
        )
        if page_number != pagination_info['current_page']:
            st.session_state.table_page = page_number - 1
            st.rerun()


# ============================================================================
# MAIN RENDER FUNCTION
# ============================================================================

def render_anime_table(df: pd.DataFrame):
    """Main function to render the complete anime table with all features."""
    init_table_state()
    
    # Render search and controls
    render_search_and_controls(df)
    
    # Render advanced filters
    render_advanced_filters(df)
    
    # Apply filters and sorting
    filtered_df = apply_filters(df)
    sorted_df = apply_sorting(filtered_df)
    
    # Show filter summary if any filters are active
    active_filters = []
    if st.session_state.table_search_query:
        active_filters.append(f"Search: '{st.session_state.table_search_query}'")
    if st.session_state.table_filters["genres"]:
        active_filters.append(f"Genres: {', '.join(st.session_state.table_filters['genres'])}")
    if st.session_state.table_filters["audio_types"]:
        active_filters.append(f"Audio: {', '.join(st.session_state.table_filters['audio_types'])}")
    
    if active_filters:
        st.markdown(f"""
            <div style='background: {config.COLORS["primary"]}22; padding: 10px; border-radius: 5px; 
                        border-left: 3px solid {config.COLORS["primary"]}; margin: 10px 0;'>
                <strong>Active Filters:</strong> {' | '.join(active_filters)}
            </div>
        """, unsafe_allow_html=True)
    
    # Get paginated data
    paginated_df, pagination_info = get_paginated_data(sorted_df)
    
    # Show results count
    st.markdown(f"""
        <div style='margin: 20px 0 10px 0;'>
            <strong style='color: {config.COLORS["secondary"]}; font-size: 1.1em;'>
                Found {pagination_info['total_items']} anime
            </strong>
        </div>
    """, unsafe_allow_html=True)
    
    if len(paginated_df) == 0:
        st.warning("🔍 No anime found matching your criteria. Try adjusting your filters.")
        return
    
    # Render table header
    render_table_header()
    
    # Render table rows
    for idx, row in paginated_df.iterrows():
        render_table_row(row, idx)
        st.markdown("<div style='margin: 5px 0;'></div>", unsafe_allow_html=True)
    
    # Render pagination controls
    render_pagination_controls(pagination_info)
    
    # Show detailed view if a row is selected
    if st.session_state.table_show_details and st.session_state.table_selected_row is not None:
        selected_row = sorted_df.iloc[st.session_state.table_selected_row]
        render_anime_details(selected_row)


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

def export_to_csv(df: pd.DataFrame, filename: str = "anime_export.csv") -> bytes:
    """Export dataframe to CSV."""
    return df.to_csv(index=False).encode('utf-8')


def get_table_statistics(df: pd.DataFrame) -> Dict[str, Any]:
    """Get statistics about the current table view."""
    return {
        "total_anime": len(df),
        "avg_rating": float(df['rating'].mean()),
        "total_episodes": int(df['episodes'].sum()),
        "year_range": (int(df['year'].min()), int(df['year'].max())),
        "unique_genres": len(set([g.strip() for genres in df['genres'] for g in str(genres).split(',')])),
        "audio_breakdown": df['audio_type'].value_counts().to_dict()
    }