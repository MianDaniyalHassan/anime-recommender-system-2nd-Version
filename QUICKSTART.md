# 🚀 Quick Start Guide - Anime Recommender V2

Get your anime recommender running in 5 minutes!

## Step 1: Setup (1 minute)

```bash
# Create a folder
mkdir anime-recommender
cd anime-recommender

# Copy all files from outputs folder here

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Run (30 seconds)

```bash
streamlit run app.py
```

Your browser opens automatically. You now have a working anime recommender with 40 demo anime!

## Step 3: Search & Discover (2 minutes)

1. Click "Show all" to see all anime
2. Click any anime card
3. Choose a recommendation mode:
   - **Similar Anime** - Find shows like your selection
   - **Preference-Based** - Tell it what you want
   - **Random Discovery** - Get surprised!
4. See recommendations + visualizations instantly

## Step 4: Add Your Own Data (Optional)

### Option A: Use the CSV Template

1. Open `anime_template.csv` in Excel or a text editor
2. Replace data with your anime dataset
3. Save as `anime.csv` in your project folder
4. In `data_loader.py`, change line 15:

```python
DATASET_SOURCE = "anime.csv"  # Was "demo"
```

5. Run `streamlit run app.py` again - your data is loaded!

### Option B: Quick Data Format

Your CSV needs these columns:
```
title,genres,rating,episodes,year,popularity
"Show Name","Action, Drama",8.5,24,2020,85
```

That's it! The app handles the rest.

## Step 5: Deploy (Optional)

```bash
# Push to GitHub
git init
git add .
git commit -m "Anime recommender"
git remote add origin https://github.com/YOUR_USERNAME/anime-recommender
git push

# Go to streamlit.io/cloud
# Click "New app" → Select your repo → Set main file to "app.py" → Deploy
# Share the link with friends!
```

---

## 📁 File Descriptions (Quick Reference)

| File | What It Does |
|------|--------------|
| **app.py** | The main app - what you see |
| **config.py** | Colors, settings, weights |
| **data_loader.py** | Loads your CSV data |
| **recommender.py** | The "brain" - finds similar anime |
| **plots.py** | Makes the charts |
| **requirements.txt** | Dependencies (pip install) |
| **README.md** | Full documentation |

---

## ⚡ Common Tweaks

### Change the title colors?
Edit `config.py`, find `COLORS`, change `"primary": "#FF6B6B"` to your color

### Want different number of default recommendations?
Edit `config.py`, find `DEFAULT_RECOMMENDATIONS_COUNT = 10`, change it

### Load data from a URL instead of CSV?
Edit `data_loader.py`:
```python
DATASET_SOURCE = "https://example.com/anime.csv"
```

### Change how anime are ranked in preference mode?
Edit `config.py`, find `SIMILARITY_WEIGHTS`, adjust the numbers

---

## 🆘 Help

**"ModuleNotFoundError"** 
→ Run `pip install -r requirements.txt`

**"File not found"**
→ Make sure `anime.csv` is in the same folder as `app.py`

**"Slow loading"**
→ Normal for first load. It caches after. Deploy to Streamlit Cloud for instant loading.

**Want to add more features?**
→ Check `README.md` for detailed customization guide

---

## ✅ You're Done!

You now have a production-grade anime recommender. 
- Start with the demo
- Add your dataset when ready
- Deploy to the cloud to share

**Next:** Read `README.md` for advanced customization and deployment options.

Happy anime hunting! 🎌
