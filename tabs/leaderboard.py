"""Leaderboard tab – shows ranked submissions from the HF dataset."""

import gradio as gr
import pandas as pd
from utils import load_submissions
from config import LEADERBOARD_SCORE_COLUMN, LEADERBOARD_HIGHER_IS_BETTER


def _get_leaderboard() -> pd.DataFrame:
    df = load_submissions()
    if df.empty:
        return pd.DataFrame(columns=["Rank", "Team", "Method", "Score", "Date"])

    # Keep only the best submission per team
    df[LEADERBOARD_SCORE_COLUMN] = pd.to_numeric(
        df[LEADERBOARD_SCORE_COLUMN], errors="coerce"
    )
    idx = (
        df.groupby("team_name")[LEADERBOARD_SCORE_COLUMN].idxmax()
        if LEADERBOARD_HIGHER_IS_BETTER
        else df.groupby("team_name")[LEADERBOARD_SCORE_COLUMN].idxmin()
    )
    best = df.loc[idx].sort_values(
        LEADERBOARD_SCORE_COLUMN, ascending=not LEADERBOARD_HIGHER_IS_BETTER
    ).reset_index(drop=True)

    best.insert(0, "Rank", best.index + 1)
    return best.rename(columns={
        "team_name": "Team",
        "method":    "Method",
        LEADERBOARD_SCORE_COLUMN: "Score",
        "timestamp": "Date",
    })[["Rank", "Team", "Method", "Score", "Date"]]


def build_leaderboard_tab() -> None:
    gr.Markdown("## Leaderboard")
    gr.Markdown("Best submission per team, ranked by score. Refresh to see latest results.")

    table   = gr.Dataframe(value=_get_leaderboard, every=60, interactive=False)
    refresh = gr.Button("🔄 Refresh")
    refresh.click(fn=_get_leaderboard, outputs=table)