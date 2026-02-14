# 🎌 Anime Recommender V2

A modern, production-grade anime recommendation system built with Python + Streamlit. Features three powerful discovery modes, beautiful mobile-first UI, and easy dataset scaling.

## ✨ Key Features

- **🔍 Instant Search** - No button clicks needed; recommendations appear automatically
- **💡 Three Recommendation Modes:**
  - **Similar Anime** - Content-based: finds anime with similar genres, ratings, episodes, year
  - **Preference-Based** - User-defined: lets you specify rating, genres, episode length
  - **Random Discovery** - Curated surprises with optional quality filters
- **📱 Mobile-First Design** - Fully responsive, works perfectly on phones, tablets, desktops
- **📊 Beautiful Visualizations** - Rating comparisons, genre distributions, scatter plots (matplotlib)
- **⚡ High Performance** - Cached data and calculations for instant loading
- **🏗️ Modular Architecture** - Clean, extensible code perfect for beginners and experts

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd anime-recommender

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Locally

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### 3. Use the Demo Dataset

The app comes with a built-in demo of 40 popular anime. Start exploring immediately!

---

## 📂 Project Structure

```
anime-recommender/
├── app.py                 # Main Streamlit application
├── config.py              # Constants, colors, settings
├── data_loader.py         # Dataset loading & validation
├── recommender.py         # Three recommendation engines
├── plots.py               # Mobile-friendly matplotlib charts
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

### File Descriptions

| File | Purpose |
|------|---------|
| **app.py** | Main UI - handles search, display, interactions |
| **config.py** | All constants: colors, weights, settings, CSS |
| **data_loader.py** | Load CSV files, validate, preprocess |
| **recommender.py** | Similarity calculations, three recommendation modes |
| **plots.py** | Matplotlib visualizations (mobile-optimized) |

---

## 🎯 How It Works

### Architecture Flow

```
User Input (Search)
       ↓
data_loader.py (Load CSV)
       ↓
recommender.py (Calculate similarity)
       ↓
app.py (Display results)
       ↓
plots.py (Generate charts)
```

### Recommendation Algorithms

**Mode 1: Similar Anime**
- Compares: Genre (40%) + Rating (30%) + Episodes (20%) + Year (10%)
- Returns: Top N most similar anime with similarity scores

**Mode 2: Preference-Based**
- Filters by: Min rating, preferred genres, episode range
- Returns: Best matching anime sorted by rating

**Mode 3: Random Discovery**
- Random sample with optional filters
- Returns: Surprising recommendations you might have missed

---

## 📊 Adding Your Own Dataset

### Step 1: Prepare Your CSV

Create a file `anime.csv` with these columns:

```csv
title,genres,rating,episodes,year,popularity
"Naruto","Action, Shounen, Adventure",8.7,720,2002,87
"One Piece","Action, Adventure, Shounen",9.0,1000,1999,90
"Attack on Titan","Action, Drama, Horror",9.0,87,2013,90
...
```

**Column Requirements:**

| Column | Type | Required? | Notes |
|--------|------|-----------|-------|
| `title` | String | ✅ Yes | Anime title |
| `genres` | String | ✅ Yes | Comma-separated (e.g., "Action, Shounen") |
| `rating` | Float | ✅ Yes | 0-10 scale |
| `episodes` | Integer | ✅ Yes | Episode count |
| `year` | Integer | ✅ Yes | Release year |
| `popularity` | Integer | ❌ Optional | 0-100 scale |

### Step 2: Update config.py

```python
# In data_loader.py, change this line:
DATASET_SOURCE = "demo"  # Change to...
DATASET_SOURCE = "anime.csv"  # Your CSV path
```

### Step 3: Run

```bash
streamlit run app.py
```

The app will automatically load your dataset!

### 💡 Tips for Large Datasets

- **1000+ anime?** No problem! The app is optimized for 1000+ entries
- **Formats:** Works with any CSV that has the required columns
- **Data cleaning:** The app automatically removes duplicates and invalid rows
- **Genres:** Can be comma-separated or pipe-separated (`|`); the parser handles both
- **Performance:** For 5000+ anime, calculations take ~2-5 seconds (still fast!)

---

## ☁️ Deploy to Streamlit Cloud

### 1. Create GitHub Repository

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/anime-recommender.git
git push -u origin main
```

### 2. Connect to Streamlit Cloud

1. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
2. Click "New app"
3. Select your GitHub repository
4. Set main file: `app.py`
5. Click "Deploy"

### 3. Update Dataset (Optional)

If you're using a local CSV:

**Option A: Upload CSV to GitHub**
```python
# In data_loader.py:
DATASET_SOURCE = "anime.csv"  # GitHub will include it
```

**Option B: Load from URL**
```python
# In data_loader.py:
DATASET_SOURCE = "https://example.com/anime.csv"

# Update load_csv_dataset() to handle URLs:
df = pd.read_csv(DATASET_SOURCE)
```

### 4. Share Your App

After deployment, you get a URL like:
```
https://YOUR_USERNAME-anime-recommender.streamlit.app
```

---

## ⚙️ Customization

### Change Colors

Edit `config.py`:

```python
COLORS = {
    "primary": "#FF6B6B",      # Main brand color
    "secondary": "#4ECDC4",    # Accent color
    "accent": "#FFE66D",       # Highlight
    # ... more colors
}
```

### Adjust Recommendation Weights

Edit `config.py`:

```python
SIMILARITY_WEIGHTS = {
    "genre": 0.40,       # Increase for more genre emphasis
    "rating": 0.30,
    "episodes": 0.20,
    "year": 0.10,
}
```

### Change Visualization Sizes

Edit `config.py`:

```python
FIGURE_SIZES = {
    "similarity": (10, 6),    # Width, height in inches
    "rating": (10, 6),
    # ...
}
```

---

## 🐛 Troubleshooting

### "Dataset not found"
- Check that `DATASET_SOURCE` in `data_loader.py` points to correct file
- CSV must be in same directory as `app.py`, or use full path
- Try with demo first: `DATASET_SOURCE = "demo"`

### Slow loading with large dataset
- First load is cached; subsequent runs are instant
- For 5000+ anime, pre-calculating similarities takes time
- Normal and expected! Use Streamlit Cloud for best performance

### "Missing required columns"
- Ensure CSV has: `title`, `genres`, `rating`, `episodes`, `year`
- Column names are case-insensitive but must match exactly
- Check for spaces around column names

### Mobile layout looks wrong
- Streamlit handles mobile automatically
- If issues persist, try widening browser or updating Streamlit
- All visualizations are optimized for small screens

---

## 📚 Code Examples

### Load a Custom Dataset Programmatically

```python
import pandas as pd
from data_loader import validate_dataframe

# Create DataFrame
df = pd.DataFrame({
    'title': ['Naruto', 'One Piece'],
    'genres': ['Action, Shounen', 'Action, Adventure'],
    'rating': [8.7, 9.0],
    'episodes': [720, 1000],
    'year': [2002, 1999]
})

# Validate
is_valid, msg = validate_dataframe(df)
if is_valid:
    print("Data is valid!")
```

### Use Recommender in Your Code

```python
import pandas as pd
from recommender import get_similar_anime, calculate_combined_similarity
from data_loader import load_dataset

# Load data
df = load_dataset()
sim_matrix = calculate_combined_similarity(df)

# Get recommendations
recommendations = get_similar_anime(
    title="Naruto",
    df=df,
    similarity_matrix=sim_matrix,
    n_recommendations=10
)

print(recommendations[['title', 'rating', 'similarity_score']])
```

### Add a Custom Visualization

```python
# In plots.py, add:

def plot_custom_chart(recommendations):
    """Your custom visualization."""
    fig, ax = setup_figure()
    # ... your code
    return fig

# In app.py, use:
fig = plots.plot_custom_chart(recommendations)
st.pyplot(fig)
```

---

## 🎓 Learning Resources

### Understanding the Code

- **Modular design:** Each file has one job (separation of concerns)
- **Comments:** Code is heavily commented for learning
- **Type hints:** Functions have Python type annotations
- **Session state:** Uses Streamlit's `st.session_state` for performance

### Extending the App

1. **Add a new recommendation mode:** Add function in `recommender.py`, tab in `app.py`
2. **Add new visualization:** Create function in `plots.py`, add to recommendations display
3. **Add user preferences:** Store in `session_state`, use for filtering
4. **Connect to API:** Replace `load_csv_dataset()` with API calls

---

## 📦 Dependencies

```
streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.7.0
scikit-learn>=1.3.0
```

Install with:
```bash
pip install -r requirements.txt
```

---

## 🤝 Contributing

This code is designed to be easy to modify! Feel free to:

- Add new recommendation algorithms
- Create custom visualizations
- Integrate with anime APIs (MyAnimeList, AniList, etc.)
- Add user ratings and feedback system
- Build recommendation explanations

---

## 📄 License

This project is open source and available under the MIT License.

---

## 🎯 Next Steps

1. **Try the demo:** Run `streamlit run app.py`
2. **Add your dataset:** Follow "Adding Your Own Dataset" section
3. **Deploy:** Push to GitHub and use Streamlit Cloud
4. **Customize:** Edit colors and weights in `config.py`
5. **Extend:** Add features in the modular architecture

---

## 💬 Questions?

- Check code comments for details
- Refer to [Streamlit docs](https://docs.streamlit.io)
- Read [pandas documentation](https://pandas.pydata.org/docs/)
- See [scikit-learn guide](https://scikit-learn.org/stable/)

---

**Happy anime hunting! 🎌✨**
