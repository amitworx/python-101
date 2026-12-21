"""Writes data/pink-city-walks.pdf, the sample document for the project, using Matplotlib.

uv run chapters/ch23-embeddings-and-rag/06-project-chat-with-pdf/make_sample_pdf.py
"""

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

OUT = Path(__file__).parent / "data" / "pink-city-walks.pdf"

PAGES = [
    (
        "Pink City Walks: Guest Guide",
        [
            "Welcome to Pink City Walks. This guide covers our three walking tours of Jaipur, "
            "how to book, and what to bring.",
            "The Old City Walk starts at 8 am at the Sanganeri Gate and ends at Hawa Mahal. "
            "It takes three hours and covers about 4 km. The price is Rs 900 per adult and "
            "Rs 450 for children under 12.",
            "The Bazaar Evening Walk starts at 5 pm at Johari Bazaar. It takes two and a half "
            "hours and includes a food tasting of five local snacks. The price is Rs 1,200 per person.",
            "The Amber Sunrise Walk starts at 6 am at the foot of Amber Fort. Transport from the "
            "city is not included. The price is Rs 1,500 per person, including the fort entry ticket.",
        ],
    ),
    (
        "Booking and cancellation",
        [
            "Book online at least 24 hours before your walk. Groups are limited to 12 guests so "
            "that everyone can hear the guide.",
            "You can cancel up to 24 hours before the start for a full refund. Cancellations made "
            "later than that are refunded at 50%. If we cancel a walk because of heavy rain, you "
            "can choose a full refund or a free place on another date.",
            "Students with a valid ID get 20% off any walk. Private walks for up to 6 people cost "
            "Rs 5,000 and can start at any time between 7 am and 5 pm.",
        ],
    ),
    (
        "What to bring",
        [
            "Wear comfortable walking shoes: the Old City Walk includes uneven stone streets and "
            "about 120 steps at the end.",
            "Carry a water bottle. We provide refills of filtered water at two stops on every walk. "
            "In summer, from April to June, bring a hat and sunscreen.",
            "Photography is allowed everywhere on the walks except inside the temple at Galta Ji, "
            "where phones must be switched off.",
            "Your guide will share a WhatsApp number at the start of the walk. If you get "
            "separated from the group, call that number and stay where you are.",
        ],
    ),
]


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    with PdfPages(
        OUT, metadata={"Title": "Pink City Walks: Guest Guide", "CreationDate": None}
    ) as pdf:
        for number, (title, paragraphs) in enumerate(PAGES, start=1):
            fig = plt.figure(figsize=(8.27, 11.69))  # A4 in inches
            fig.text(0.1, 0.92, title, fontsize=18, weight="bold")
            y = 0.86
            for paragraph in paragraphs:
                for line in textwrap.wrap(paragraph, 80):
                    fig.text(0.1, y, line, fontsize=11)
                    y -= 0.022
                y -= 0.02
            fig.text(0.5, 0.05, f"Page {number}", ha="center", fontsize=9)
            pdf.savefig(fig)
            plt.close(fig)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
