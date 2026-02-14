# ============================================================================
# ANIME RECOMMENDER V2 - DATA LOADER (FULL 11K FROM CONFIG)
# ============================================================================
# This version loads ALL 11,081 entries from DEMO_DATA in config.py
# WITHOUT removing duplicates (so you get all seasons/versions)
# ============================================================================

import pandas as pd
import streamlit as st
from pathlib import Path
import config

# ============================================================================
# DATASET SOURCE CONFIGURATION
# ============================================================================

DATASET_SOURCE = "demo"  # Load from config.DEMO_DATA (all 11k entries)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_dataframe(df: pd.DataFrame) -> tuple[bool, str]:
    """
    Validate that the DataFrame has required columns.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        (is_valid, error_message)
    """
    missing_cols = []
    
    for col in config.REQUIRED_COLUMNS.keys():
        if col not in df.columns:
            missing_cols.append(col)
    
    if missing_cols:
        error_msg = f"Missing required columns: {', '.join(missing_cols)}\n"
        error_msg += f"Expected: {', '.join(config.REQUIRED_COLUMNS.keys())}"
        return False, error_msg
    
    # Validate data types
    for col, dtype in config.REQUIRED_COLUMNS.items():
        try:
            if dtype == float:
                pd.to_numeric(df[col], errors='coerce')
            elif dtype == int:
                pd.to_numeric(df[col], errors='coerce')
        except Exception as e:
            return False, f"Column '{col}' has invalid data type: {str(e)}"
    
    return True, "Valid"


def create_demo_dataset() -> pd.DataFrame:
    """
    Create a demo dataset from config.DEMO_DATA.
    
    IMPORTANT: This keeps ALL 11,081 entries including duplicates!
    Duplicates are intentional (different seasons, movies, etc.)
    
    Returns:
        DataFrame with all demo anime data (11,081 rows)
    """
    print(f"\n[DEBUG] Creating demo dataset from config.DEMO_DATA")
    print(f"[DEBUG] Total entries in DEMO_DATA: {len(config.DEMO_DATA)}")
    
    # Create DataFrame from tuples - KEEP ALL ENTRIES
    df = pd.DataFrame(
        config.DEMO_DATA,
        columns=["title", "genres", "rating", "episodes", "year", "audio_type", "image_url"]
    )
    
    print(f"[DEBUG] Before cleaning: {len(df)} rows")
    
    # Ensure text columns are strings (critical for Streamlit compatibility)
    df["title"] = df["title"].astype(str)
    df["genres"] = df["genres"].astype(str)
    df["audio_type"] = df["audio_type"].astype(str)
    
    # IMPORTANT: Do NOT remove duplicates!
    # Different seasons/versions are separate entries
    
    # Drop nulls in critical columns
    df = df.dropna(subset=['title', 'genres', 'rating', 'episodes', 'year'])
    
    print(f"[DEBUG] After null removal: {len(df)} rows")
    
    # Ensure correct numeric data types
    df["rating"] = pd.to_numeric(df["rating"], errors='coerce')
    df["episodes"] = pd.to_numeric(df["episodes"], errors='coerce').astype(int)
    df["year"] = pd.to_numeric(df["year"], errors='coerce').astype(int)
    
    # DATA VALIDATION - Remove only unrealistic data
    print(f"[DEBUG] Validating data...")
    
    # Remove invalid ratings (should be 0-10)
    before = len(df)
    df = df[(df['rating'] >= 0) & (df['rating'] <= 10)]
    if len(df) < before:
        print(f"[DEBUG] Removed {before - len(df)} rows with invalid ratings")
    
    # Remove unrealistic episodes (0-2000 is reasonable range)
    before = len(df)
    df = df[(df['episodes'] > 0) & (df['episodes'] <= 2000)]
    if len(df) < before:
        print(f"[DEBUG] Removed {before - len(df)} rows with unrealistic episodes")
    
    # Remove unrealistic years (1990-2030)
    before = len(df)
    df = df[(df['year'] >= 1990) & (df['year'] <= 2030)]
    if len(df) < before:
        print(f"[DEBUG] Removed {before - len(df)} rows with unrealistic years")
    
    # Add a simple popularity score based on rating
    df["popularity"] = (pd.to_numeric(df["rating"], errors='coerce') * 10).astype(int)
    
    # Handle image_url
    if "image_url" in df.columns:
        df["image_url"] = df["image_url"].fillna("https://via.placeholder.com/300x400?text=No+Image")
    else:
        df["image_url"] = "https://via.placeholder.com/300x400?text=No+Image"
    
    df = df.reset_index(drop=True)
    
    print(f"[DEBUG] After validation: {len(df)} rows")
    print(f"[DEBUG] Rating range: {df['rating'].min():.1f} - {df['rating'].max():.1f}")
    print(f"[DEBUG] Episodes range: {df['episodes'].min()} - {df['episodes'].max()}")
    
    return df


def load_csv_dataset(filepath: str) -> pd.DataFrame:
    """
    Load dataset from CSV file.
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        Loaded DataFrame or None if error
    """
    try:
        df = pd.read_csv(filepath)
        
        # Rename columns if necessary (case-insensitive handling)
        df.columns = [col.strip().lower() for col in df.columns]
        
        # Validate
        is_valid, msg = validate_dataframe(df)
        if not is_valid:
            st.error(f"Dataset validation failed: {msg}")
            return None
        
        # Ensure text columns are strings (critical for Streamlit compatibility)
        df["title"] = df["title"].astype(str)
        df["genres"] = df["genres"].astype(str)
        
        # Clean data - remove duplicates by title
        df = df.drop_duplicates(subset=['title'])
        df = df.dropna(subset=['title', 'genres', 'rating', 'episodes', 'year'])
        
        # Ensure correct numeric types
        df["rating"] = pd.to_numeric(df["rating"], errors='coerce')
        df["episodes"] = pd.to_numeric(df["episodes"], errors='coerce').astype(int)
        df["year"] = pd.to_numeric(df["year"], errors='coerce').astype(int)
        
        # Add popularity if not present
        if "popularity" not in df.columns:
            df["popularity"] = (df["rating"] * 10).astype(int)
        else:
            df["popularity"] = pd.to_numeric(df["popularity"], errors='coerce').astype(int)
        
        # Add audio_type if not present
        if "audio_type" not in df.columns:
            df["audio_type"] = "Sub"  # Default to Sub
        else:
            df["audio_type"] = df["audio_type"].astype(str)
        
        return df.reset_index(drop=True)
        
    except FileNotFoundError:
        st.error(f"Dataset file not found: {filepath}")
        return None
    except Exception as e:
        st.error(f"Error loading dataset: {str(e)}")
        return None


def preprocess_genres(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize genre strings.
    
    Args:
        df: DataFrame with 'genres' column
        
    Returns:
        DataFrame with cleaned genres
    """
    df = df.copy()
    
    # Ensure genres are strings first
    df["genres"] = df["genres"].astype(str)
    
    # Strip whitespace and convert to lowercase for consistency
    df["genres"] = df["genres"].str.strip().str.lower()
    
    return df


def get_all_genres(df: pd.DataFrame) -> list:
    """
    Extract all unique genres from dataset.
    
    Args:
        df: DataFrame with 'genres' column (comma-separated)
        
    Returns:
        Sorted list of unique genres
    """
    all_genres = set()
    
    for genres_str in df["genres"]:
        # Split by comma
        genres = [g.strip().lower() for g in str(genres_str).split(",")]
        all_genres.update(genres)
    
    return sorted(list(all_genres))


def filter_by_genres(df: pd.DataFrame, selected_genres: list) -> pd.DataFrame:
    """
    Filter DataFrame by genres.
    
    Args:
        df: DataFrame with 'genres' column
        selected_genres: List of genres to filter by
        
    Returns:
        Filtered DataFrame
    """
    if not selected_genres:
        return df
    
    selected_genres = [g.lower() for g in selected_genres]
    
    mask = df["genres"].apply(
        lambda x: any(genre in str(x).lower() for genre in selected_genres)
    )
    
    return df[mask]


def filter_by_rating(df: pd.DataFrame, min_rating: float = None, max_rating: float = None) -> pd.DataFrame:
    """
    Filter DataFrame by rating range.
    
    Args:
        df: DataFrame with 'rating' column
        min_rating: Minimum rating threshold
        max_rating: Maximum rating threshold
        
    Returns:
        Filtered DataFrame
    """
    if min_rating is not None:
        df = df[df["rating"] >= min_rating]
    
    if max_rating is not None:
        df = df[df["rating"] <= max_rating]
    
    return df


def filter_by_episodes(df: pd.DataFrame, min_episodes: int = None, max_episodes: int = None) -> pd.DataFrame:
    """
    Filter DataFrame by episode count.
    
    Args:
        df: DataFrame with 'episodes' column
        min_episodes: Minimum episode count
        max_episodes: Maximum episode count
        
    Returns:
        Filtered DataFrame
    """
    if min_episodes is not None:
        df = df[df["episodes"] >= min_episodes]
    
    if max_episodes is not None:
        df = df[df["episodes"] <= max_episodes]
    
    return df


def filter_by_audio(df: pd.DataFrame, audio_types: list) -> pd.DataFrame:
    """
    Filter DataFrame by audio type.
    
    Args:
        df: DataFrame with 'audio_type' column
        audio_types: List of audio types to filter by (e.g., ['Sub', 'Dub', 'Sub/Dub'])
        
    Returns:
        Filtered DataFrame
    """
    if not audio_types or len(audio_types) == 0:
        return df
    
    # If 'audio_type' column doesn't exist, return all
    if 'audio_type' not in df.columns:
        return df
    
    mask = df['audio_type'].isin(audio_types)
    return df[mask]


# ============================================================================
# MAIN LOADING FUNCTION (Cached)
# ============================================================================

@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    """
    Load and validate the anime dataset.
    This function is cached for performance.
    
    IMPORTANT: Loads ALL 11,081 entries from DEMO_DATA including duplicates!
    
    Returns:
        Processed DataFrame or empty DataFrame if error
    """
    try:
        print(f"\n{'='*70}")
        print(f"🎬 LOADING DATASET")
        print(f"{'='*70}")
        print(f"DATASET_SOURCE: {DATASET_SOURCE}")
        
        # Load from source
        if DATASET_SOURCE.lower() == "demo":
            print(f"Loading from: Built-in DEMO_DATA in config.py (ALL ENTRIES)")
            df = create_demo_dataset()
        else:
            print(f"Loading from: {DATASET_SOURCE}")
            df = load_csv_dataset(DATASET_SOURCE)
            if df is None:
                st.warning(f"⚠️  Failed to load {DATASET_SOURCE}, falling back to demo...")
                df = create_demo_dataset()
        
        if df is None or len(df) == 0:
            st.error("❌ Failed to load any dataset!")
            print(f"[DEBUG] Dataset is empty!")
            return pd.DataFrame()
        
        # Preprocess
        df = preprocess_genres(df)
        
        # Sort by title for consistency
        df = df.sort_values("title").reset_index(drop=True)
        
        print(f"\n✅ DATASET LOADED SUCCESSFULLY")
        print(f"Total anime: {len(df)}")
        print(f"Unique titles: {df['title'].nunique()}")
        print(f"Columns: {list(df.columns)}")
        print(f"Rating avg: {df['rating'].mean():.2f}")
        print(f"Episodes avg: {df['episodes'].mean():.1f}")
        print(f"{'='*70}\n")
        
        return df
        
    except Exception as e:
        st.error(f"Failed to load dataset: {str(e)}")
        print(f"[DEBUG] Exception: {str(e)}")
        return pd.DataFrame()


# ============================================================================
# HELPER FUNCTION FOR APP
# ============================================================================

def get_dataset_info(df: pd.DataFrame) -> dict:
    """
    Get basic statistics about the dataset.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        Dictionary with statistics
    """
    if len(df) == 0:
        return {}
    
    return {
        "total_anime": len(df),
        "unique_titles": df["title"].nunique(),
        "rating_min": float(df["rating"].min()),
        "rating_max": float(df["rating"].max()),
        "rating_mean": float(df["rating"].mean()),
        "episodes_min": int(df["episodes"].min()),
        "episodes_max": int(df["episodes"].max()),
        "episodes_sum": int(df["episodes"].sum()),
        "episodes_avg": float(df["episodes"].mean()),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "unique_genres": len(get_all_genres(df)),
    }