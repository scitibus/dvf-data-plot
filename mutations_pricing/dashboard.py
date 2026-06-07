"""Dashboard creation and browser launching utilities."""

from pathlib import Path
import webbrowser


def create_dashboard(plot_dir: Path, output_path: Path) -> None:
    """Create a dashboard HTML that embeds all plots as iframes."""
    html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analyse des prix des appartements – Grenoble</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
            color: #333;
        }
        h1 {
            text-align: center;
            padding: 20px;
            font-size: 24px;
            background: white;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
            padding: 12px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .grid iframe {
            width: 100%;
            height: 80vh;
            border: none;
            border-radius: 8px;
            background: white;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        @media (max-width: 1200px) {
            .grid { grid-template-columns: 1fr 1fr; }
        }
        @media (max-width: 700px) {
            .grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <h1>Analyse des prix des appartements – Grenoble (2021–2025)</h1>
    <div class="grid">
        <iframe src="scatter.html" title="Prix/m² vs Surface"></iframe>
        <iframe src="histogram.html" title="Distribution du prix/m²"></iframe>
        <iframe src="histogram_3rooms.html" title="Distribution du prix/m² – 3 pièces"></iframe>
        <iframe src="box.html" title="Prix/m² par nombre de pièces"></iframe>
    </div>
</body>
</html>"""

    output_path.write_text(html)
    print(f"✅ Dashboard saved: {output_path}")


def open_in_browser(path: Path) -> None:
    """Open a file in the default browser."""
    try:
        webbrowser.open(f"file://{path.resolve()}")
        print(f"🌐 Opened: {path}")
    except Exception:
        print(f"📁 Open manually: {path.resolve()}")