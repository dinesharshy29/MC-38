# AI Models Directory

This directory is reserved for trained model artifacts.

## Current Models

The PathFinder One recommendation engine uses:
- **Cosine Similarity** over TF-IDF skill vectors
- **Big Five Personality** alignment scoring
- **Multi-Factor Weighted Scoring** with demand/growth/automation adjustments

## Future Models

When scaling to production, trained models can be saved here:
- `career_vectorizer.pkl` — Trained TF-IDF vectorizer
- `personality_matcher.pkl` — Personality-career alignment model
- `demand_predictor.pkl` — Market demand prediction model
