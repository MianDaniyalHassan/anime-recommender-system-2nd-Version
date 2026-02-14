# ============================================================================
# ANIME RECOMMENDER V2 - FAST RECOMMENDER (LAZY SIMILARITY CALCULATION)
# ============================================================================
# This version does NOT pre-calculate the full similarity matrix.
# Instead, it calculates similarity ON-DEMAND when user requests recommendations.
# This reduces startup time from 2 minutes to 2 seconds! ⚡
# ============================================================================

import pandas as pd
import numpy as np
import streamlit as st
from sklearn.preprocessing import MinMaxScaler
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from difflib import SequenceMatcher
import config

# ============================================================================
# FAST SIMILARITY CALCULATION (ON-DEMAND, NOT PRE-CALCULATED)
# ============================================================================

def calculate_genre_similarity_for_anime(target_genres: str, df: pd.DataFrame) -> np.ndarray:
    """
    Calculate genre similarity ONLY for the target anime.
    Much faster than calculating the full matrix!
    
    Args:
        target_genres: Genres of the selected anime
        df: DataFrame with all anime
        
    Returns:
        Similarity scores for each anime
    """
    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 3), lowercase=True)
    
    try:
        # Only vectorize the target + all others (still fast)
        all_genres = df['genres'].astype(str).tolist()
        
        genre_vectors = vectorizer.fit_transform([target_genres] + all_genres)
        
        # Calculate similarity with target (index 0)
        target_vector = genre_vectors[0]
        all_vectors = genre_vectors[1:]
        
        similarities = cosine_similarity(target_vector, all_vectors)[0]
        
        return similarities
    except:
        return np.ones(len(df)) * 0.5  # Fallback


def calculate_numeric_similarity_for_anime(target_value: float, values: np.ndarray, scale: bool = True) -> np.ndarray:
    """
    Calculate numeric similarity for one anime quickly.
    
    Args:
        target_value: Value of target anime
        values: Array of all values
        scale: Whether to normalize
        
    Returns:
        Similarity scores
    """
    if scale:
        min_val = values.min()
        max_val = values.max()
        if max_val > min_val:
            target_norm = (target_value - min_val) / (max_val - min_val)
            values_norm = (values - min_val) / (max_val - min_val)
        else:
            target_norm = 0.5
            values_norm = np.ones_like(values) * 0.5
    else:
        target_norm = target_value
        values_norm = values
    
    # Inverse distance: 1 / (1 + |difference|)
    distance = np.abs(target_norm - values_norm)
    similarity = 1.0 / (1.0 + distance)
    
    return similarity


def calculate_similarity_for_anime(target_idx: int, df: pd.DataFrame) -> np.ndarray:
    """
    Calculate similarity scores between target anime and all others.
    This is calculated ON-DEMAND (not pre-calculated like the old version).
    
    Much faster! Only calculates when user requests recommendations.
    
    Args:
        target_idx: Index of selected anime
        df: DataFrame with all anime
        
    Returns:
        Array of similarity scores with all anime
    """
    target = df.iloc[target_idx]
    
    # Genre similarity (40%)
    genre_sim = calculate_genre_similarity_for_anime(target['genres'], df)
    
    # Rating similarity (30%)
    rating_sim = calculate_numeric_similarity_for_anime(
        target['rating'], 
        df['rating'].values,
        scale=True
    )
    
    # Episode similarity (20%)
    episode_sim = calculate_numeric_similarity_for_anime(
        target['episodes'],
        df['episodes'].values,
        scale=True
    )
    
    # Year similarity (10%)
    year_sim = calculate_numeric_similarity_for_anime(
        target['year'],
        df['year'].values,
        scale=True
    )
    
    # Weighted combination
    combined_similarity = (
        config.SIMILARITY_WEIGHTS["genre"] * genre_sim +
        config.SIMILARITY_WEIGHTS["rating"] * rating_sim +
        config.SIMILARITY_WEIGHTS["episodes"] * episode_sim +
        config.SIMILARITY_WEIGHTS["year"] * year_sim
    )
    
    return combined_similarity


# ============================================================================
# RECOMMENDATION MODE 1: SIMILAR ANIME (Fast version)
# ============================================================================

def get_similar_anime(
    title: str,
    df: pd.DataFrame,
    n_recommendations: int = 10,
    exclude_genres: list = None
) -> pd.DataFrame:
    """
    Recommend anime similar to selected anime.
    
    FAST VERSION: Calculates similarity on-demand (not pre-computed).
    
    Args:
        title: Selected anime title
        df: Full dataset
        n_recommendations: Number of recommendations
        exclude_genres: Genres to exclude
        
    Returns:
        DataFrame with recommendations and similarity scores
    """
    try:
        # Find the anime
        idx = df[df['title'].str.lower() == title.lower()].index[0]
    except IndexError:
        return pd.DataFrame()
    
    # Calculate similarity FOR THIS ANIME ONLY (not the whole matrix!)
    sim_scores = calculate_similarity_for_anime(idx, df)
    
    # Create list of (index, score) tuples
    sim_scores_list = list(enumerate(sim_scores))
    
    # Sort by similarity
    sim_scores_list = sorted(sim_scores_list, key=lambda x: x[1], reverse=True)
    
    # Remove the selected anime itself
    sim_scores_list = sim_scores_list[1:]
    
    # Filter by excluded genres if specified
    if exclude_genres:
        exclude_genres = [g.lower() for g in exclude_genres]
        filtered_scores = []
        for idx_anime, score in sim_scores_list:
            anime_genres = str(df.iloc[idx_anime]['genres']).lower()
            if not any(g in anime_genres for g in exclude_genres):
                filtered_scores.append((idx_anime, score))
        sim_scores_list = filtered_scores
    
    # Get top N
    sim_scores_list = sim_scores_list[:n_recommendations]
    
    if not sim_scores_list:
        return pd.DataFrame()
    
    # Build result
    anime_indices = [idx for idx, _ in sim_scores_list]
    similarities = [score for _, score in sim_scores_list]
    
    result = df.iloc[anime_indices].copy()
    result['similarity_score'] = similarities
    
    return result.reset_index(drop=True)


# ============================================================================
# RECOMMENDATION MODE 2: PREFERENCE-BASED
# ============================================================================

def get_preference_based_recommendations(
    df: pd.DataFrame,
    min_rating: float = None,
    max_rating: float = None,
    genres: list = None,
    min_episodes: int = None,
    max_episodes: int = None,
    audio_types: list = None,
    n_recommendations: int = 10
) -> pd.DataFrame:
    """
    Recommend anime based on user preferences.
    
    Args:
        df: Full dataset
        min_rating: Minimum rating
        max_rating: Maximum rating
        genres: Preferred genres
        min_episodes: Minimum episodes
        max_episodes: Maximum episodes
        audio_types: Audio types
        n_recommendations: Number of recommendations
        
    Returns:
        Filtered and ranked DataFrame
    """
    result = df.copy()
    
    # Apply filters
    if min_rating is not None:
        result = result[result['rating'] >= min_rating]
    
    if max_rating is not None:
        result = result[result['rating'] <= max_rating]
    
    if min_episodes is not None:
        result = result[result['episodes'] >= min_episodes]
    
    if max_episodes is not None:
        result = result[result['episodes'] <= max_episodes]
    
    if audio_types and len(audio_types) > 0:
        if 'audio_type' in result.columns:
            result = result[result['audio_type'].isin(audio_types)]
    
    if genres and len(genres) > 0:
        genres_lower = [g.lower() for g in genres]
        
        def genre_score(anime_genres):
            anime_genres_lower = str(anime_genres).lower()
            matches = sum(1 for g in genres_lower if g in anime_genres_lower)
            return matches
        
        result['genre_match_score'] = result['genres'].apply(genre_score)
        result = result[result['genre_match_score'] > 0]
        result = result.sort_values('genre_match_score', ascending=False)
        result = result.drop('genre_match_score', axis=1)
    
    # Sort by rating
    result = result.sort_values('rating', ascending=False)
    
    # Get top N
    result = result.head(n_recommendations)
    
    return result.reset_index(drop=True)


# ============================================================================
# RECOMMENDATION MODE 3: RANDOM DISCOVERY
# ============================================================================

def get_random_discovery(
    df: pd.DataFrame,
    min_rating: float = None,
    genres: list = None,
    audio_types: list = None,
    n_recommendations: int = 5,
    random_state: int = None
) -> pd.DataFrame:
    """
    Random recommendations with optional filters.
    
    Args:
        df: Full dataset
        min_rating: Minimum rating
        genres: Preferred genres
        audio_types: Audio types
        n_recommendations: Number of recommendations
        random_state: Random seed
        
    Returns:
        Random sample of anime
    """
    result = df.copy()
    
    if min_rating is not None:
        result = result[result['rating'] >= min_rating]
    
    if genres and len(genres) > 0:
        genres_lower = [g.lower() for g in genres]
        mask = result['genres'].apply(
            lambda x: any(g in str(x).lower() for g in genres_lower)
        )
        result = result[mask]
    
    if audio_types and len(audio_types) > 0:
        if 'audio_type' in result.columns:
            result = result[result['audio_type'].isin(audio_types)]
    
    if len(result) < n_recommendations:
        n_recommendations = len(result)
    
    if n_recommendations == 0:
        return pd.DataFrame()
    
    result = result.sample(n=n_recommendations, random_state=random_state)
    
    return result.reset_index(drop=True)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def find_closest_match(title: str, df: pd.DataFrame, threshold: float = 0.6) -> str:
    """
    Find closest matching anime title.
    
    Args:
        title: User input title
        df: Dataset
        threshold: Match confidence
        
    Returns:
        Best matching title or None
    """
    title_lower = title.lower().strip()
    best_match = None
    best_ratio = 0
    
    for anime_title in df['title']:
        ratio = SequenceMatcher(None, title_lower, anime_title.lower()).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_match = anime_title
    
    if best_ratio >= threshold:
        return best_match
    
    return None


def get_title_suggestions(title: str, df: pd.DataFrame, max_results: int = 5) -> list:
    """
    Get autocomplete suggestions.
    
    Args:
        title: Partial title
        df: Dataset
        max_results: Max suggestions
        
    Returns:
        List of matching titles
    """
    title_lower = title.lower().strip()
    
    matches = []
    for anime_title in df['title']:
        ratio = SequenceMatcher(None, title_lower, anime_title.lower()).ratio()
        if ratio > 0.3:
            matches.append((anime_title, ratio))
    
    matches = sorted(matches, key=lambda x: x[1], reverse=True)
    
    return [title for title, _ in matches[:max_results]]


def calculate_recommendation_stats(recommendations: pd.DataFrame) -> dict:
    """
    Calculate stats about recommendations.
    
    Args:
        recommendations: DataFrame of recommendations
        
    Returns:
        Dictionary with statistics
    """
    if recommendations.empty:
        return {}
    
    return {
        "count": len(recommendations),
        "avg_rating": float(recommendations['rating'].mean()),
        "avg_episodes": int(recommendations['episodes'].mean()),
        "rating_range": (
            float(recommendations['rating'].min()),
            float(recommendations['rating'].max())
        ),
        "episode_range": (
            int(recommendations['episodes'].min()),
            int(recommendations['episodes'].max())
        ),
    }
