"""Generates a multi-page PDF report with matplotlib charts."""

import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
from fpdf import FPDF

import config
from utils.logger import get_logger

logger = get_logger("ReportGenerator")


# ── Color Palette ──────────────────────────────────────────
COLORS = {
    "primary":   "#2563EB",
    "secondary": "#7C3AED",
    "accent":    "#059669",
    "warning":   "#D97706",
    "danger":    "#DC2626",
    "dark":      "#1F2937",
    "light":     "#F3F4F6",
}

CHART_PALETTE = [
    "#2563EB", "#7C3AED", "#059669", "#D97706", "#DC2626",
    "#0891B2", "#4F46E5", "#16A34A", "#CA8A04", "#E11D48",
    "#6366F1", "#14B8A6", "#F59E0B", "#EF4444", "#8B5CF6",
]


class ReportGenerator:
    """Builds a PDF with charts from the scraped data."""

    def __init__(self, output_path: str | None = None):
        self.output_path = output_path or config.REPORT_PATH
        self.chart_dir = os.path.join(config.OUTPUT_DIR, "_charts")
        os.makedirs(self.chart_dir, exist_ok=True)

    def _create_chart_price_by_category(self, df: pd.DataFrame) -> str:
        path = os.path.join(self.chart_dir, "price_by_category.png")

        # Take top 15 categories
        plot_df = df.head(15).sort_values("avg_price", ascending=True)

        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.barh(
            plot_df["category"],
            plot_df["avg_price"],
            color=CHART_PALETTE[: len(plot_df)],
            edgecolor="white",
            linewidth=0.5,
        )

        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(
                width + 0.3, bar.get_y() + bar.get_height() / 2,
                f"£{width:.2f}",
                ha="left", va="center", fontsize=9, fontweight="bold",
            )

        ax.set_xlabel("Average Price (£)", fontsize=11, fontweight="bold")
        ax.set_title("Average Book Price by Category", fontsize=14, fontweight="bold", pad=15)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="y", labelsize=9)

        plt.tight_layout()
        fig.savefig(path, dpi=config.CHART_DPI, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        logger.info("Chart created: price_by_category")
        return path

    def _create_chart_rating_distribution(self, df: pd.DataFrame) -> str:
        path = os.path.join(self.chart_dir, "rating_distribution.png")

        fig, ax = plt.subplots(figsize=(8, 5))
        colors = [CHART_PALETTE[i] for i in range(len(df))]
        bars = ax.bar(
            df["rating"].astype(str) + " ★",
            df["count"],
            color=colors,
            edgecolor="white",
            linewidth=0.5,
            width=0.6,
        )

        # Add percentage labels on top
        for bar, pct in zip(bars, df["percentage"]):
            ax.text(
                bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                f"{pct}%",
                ha="center", va="bottom", fontsize=10, fontweight="bold",
            )

        ax.set_xlabel("Rating", fontsize=11, fontweight="bold")
        ax.set_ylabel("Number of Books", fontsize=11, fontweight="bold")
        ax.set_title("Book Rating Distribution", fontsize=14, fontweight="bold", pad=15)
        ax.spines[["top", "right"]].set_visible(False)

        plt.tight_layout()
        fig.savefig(path, dpi=config.CHART_DPI, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        logger.info("Chart created: rating_distribution")
        return path

    def _create_chart_top_authors(self, df: pd.DataFrame) -> str:
        path = os.path.join(self.chart_dir, "top_authors.png")

        plot_df = df.sort_values("quote_count", ascending=True)

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.barh(
            plot_df["author"],
            plot_df["quote_count"],
            color=CHART_PALETTE[: len(plot_df)],
            edgecolor="white",
            linewidth=0.5,
        )

        for bar in bars:
            width = bar.get_width()
            ax.text(
                width + 0.1, bar.get_y() + bar.get_height() / 2,
                str(int(width)),
                ha="left", va="center", fontsize=10, fontweight="bold",
            )

        ax.set_xlabel("Number of Quotes", fontsize=11, fontweight="bold")
        ax.set_title("Most Quoted Authors", fontsize=14, fontweight="bold", pad=15)
        ax.spines[["top", "right"]].set_visible(False)

        plt.tight_layout()
        fig.savefig(path, dpi=config.CHART_DPI, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        logger.info("Chart created: top_authors")
        return path

    def _create_chart_tag_frequency(self, df: pd.DataFrame) -> str:
        path = os.path.join(self.chart_dir, "tag_frequency.png")

        fig, ax = plt.subplots(figsize=(9, 7))

        wedges, texts, autotexts = ax.pie(
            df["frequency"],
            labels=df["tag"],
            autopct="%1.1f%%",
            colors=CHART_PALETTE[: len(df)],
            startangle=140,
            pctdistance=0.82,
            wedgeprops={"linewidth": 1.5, "edgecolor": "white"},
        )

        for text in texts:
            text.set_fontsize(9)
        for autotext in autotexts:
            autotext.set_fontsize(8)
            autotext.set_fontweight("bold")

        ax.set_title("Quote Tag Distribution (Top 15)", fontsize=14, fontweight="bold", pad=20)

        plt.tight_layout()
        fig.savefig(path, dpi=config.CHART_DPI, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        logger.info("Chart created: tag_frequency")
        return path

    def generate(
        self,
        summary_stats: dict,
        price_by_category: pd.DataFrame,
        rating_distribution: pd.DataFrame,
        top_authors: pd.DataFrame,
        tag_frequency: pd.DataFrame,
    ) -> str:
        """Create the full PDF report and return the output path."""
        logger.info("Generating PDF report...")

        # Create charts
        chart_paths = []
        if not price_by_category.empty:
            chart_paths.append(self._create_chart_price_by_category(price_by_category))
        if not rating_distribution.empty:
            chart_paths.append(self._create_chart_rating_distribution(rating_distribution))
        if not top_authors.empty:
            chart_paths.append(self._create_chart_top_authors(top_authors))
        if not tag_frequency.empty:
            chart_paths.append(self._create_chart_tag_frequency(tag_frequency))

        # build the PDF
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=20)

        # title page
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 28)
        pdf.ln(40)
        pdf.cell(0, 15, "Web Scraper Pipeline", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 16)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 10, "Data Analysis Report", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(
            0, 8,
            f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}",
            align="C", new_x="LMARGIN", new_y="NEXT",
        )

        # summary stats
        pdf.ln(25)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Summary Statistics", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

        pdf.set_font("Helvetica", "", 11)
        stat_items = [
            ("Total Books Scraped", str(summary_stats.get("total_books", 0))),
            ("Total Quotes Scraped", str(summary_stats.get("total_quotes", 0))),
            ("Average Book Price", f"£{summary_stats.get('avg_book_price', 0):.2f}"),
            ("Median Book Price", f"£{summary_stats.get('median_book_price', 0):.2f}"),
            ("Average Rating", f"{summary_stats.get('avg_rating', 0):.1f} / 5.0"),
            ("Unique Categories", str(summary_stats.get("unique_categories", 0))),
            ("Unique Authors", str(summary_stats.get("unique_authors", 0))),
            ("Books In Stock", str(summary_stats.get("books_in_stock", 0))),
        ]

        for i, (label, value) in enumerate(stat_items):
            bg = 240 if i % 2 == 0 else 255
            pdf.set_fill_color(bg, bg, bg)
            pdf.cell(95, 8, f"  {label}", fill=True)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(95, 8, value, fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 11)

        # charts
        for chart_path in chart_paths:
            pdf.add_page()
            pdf.image(chart_path, x=10, y=20, w=190)

        # save
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        pdf.output(self.output_path)

        logger.info(f"PDF report saved to: {self.output_path}")
        return self.output_path
