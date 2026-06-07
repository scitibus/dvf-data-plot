"""Plot generation functions for apartment price analysis."""

import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# Reference apartment: 51 m², 170 000 € → 3333 €/m²
TARGET_SURFACE = 51.0
TARGET_PRICE = 170_000.0
TARGET_PRICE_M2 = TARGET_PRICE / TARGET_SURFACE  # ≈ 3333


def _add_target_marker(fig: go.Figure, x: float, y: float, row: int | None = None,
                       col: int | None = None) -> None:
    """Add a distinct marker for the reference apartment (51 m², 170 000 €)."""
    kwargs = dict(
        mode="markers",
        marker=dict(
            symbol="star",
            size=18,
            color="red",
            line=dict(color="darkred", width=2),
        ),
        name="Réf. 51 m² – 170 000 €",
        text=f"Référence<br>Surface : {TARGET_SURFACE} m²<br>"
             f"Prix : {TARGET_PRICE:,.0f} €<br>"
             f"Prix/m² : {TARGET_PRICE_M2:.0f} €/m²",
        hoverinfo="text",
        showlegend=True,
    )
    if row is not None and col is not None:
        fig.add_trace(go.Scatter(x=[x], y=[y], **kwargs), row=row, col=col)
    else:
        fig.add_trace(go.Scatter(x=[x], y=[y], **kwargs))

    # Move the reference trace to the front so it's easily clickable
    fig.data = [fig.data[-1]] + list(fig.data[:-1])


def _target_decile_index(df: pd.DataFrame) -> int | None:
    """Return which decile bin (1-based) the target price/m² falls into, or None."""
    quantiles = [i / 10 for i in range(11)]
    deciles = df["prix_m2"].quantile(quantiles)
    unique_edges = deciles.unique()
    for i in range(len(unique_edges) - 1):
        if unique_edges[i] <= TARGET_PRICE_M2 <= unique_edges[i + 1]:
            return i + 1
    return None


def generate_scatter_plot(df: pd.DataFrame) -> go.Figure:
    """Scatter: price/m² vs surface area, bubble size = total price."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["surface_reelle_bati"],
            y=df["prix_m2"],
            mode="markers",
            marker=dict(
                size=((df["valeur_fonciere"] / df["valeur_fonciere"].max()) * 40 + 4),
                color=df["prix_m2"],
                colorscale="Viridis",
                showscale=True,
                colorbar=dict(title="Prix/m² (€)"),
            ),
            text=(
                "Adresse : " + df["adresse"] + "<br>"
                + "Surface : " + df["surface_reelle_bati"].astype(str) + " m²<br>"
                + "Prix : " + df["valeur_fonciere"].astype(int).astype(str) + " €<br>"
                + "Prix/m² : " + df["prix_m2"].round(0).astype(int).astype(str) + " €/m²<br>"
                + "Pièces : " + df["nombre_pieces_principales"].fillna(0).astype(int).astype(str) + "<br>"
                + "Date : " + df["date_mutation"]
            ),
            hoverinfo="text",
            name="",
            showlegend=False,
        )
    )
    _add_target_marker(fig, x=TARGET_SURFACE, y=TARGET_PRICE_M2)

    fig.update_layout(
        title=dict(text="Prix/m² vs Surface", x=0.5),
        xaxis_title="Surface (m²)",
        yaxis_title="Prix/m² (€)",
        template="plotly_white",
        height=600,
        width=900,
        legend=dict(
            x=0.02,
            y=0.98,
            xanchor="left",
            yanchor="top",
            bgcolor="rgba(255, 255, 255, 0.8)",
        ),
    )
    return fig


def generate_histogram_plot(df: pd.DataFrame) -> go.Figure:
    """Bar chart: decile distribution of price/m² (10 groups of 10% each)."""
    # Compute decile boundaries (0%, 10%, ..., 100%)
    quantiles = [i / 10 for i in range(11)]
    deciles = df["prix_m2"].quantile(quantiles)

    # Drop duplicate bin edges (can happen with many identical values)
    unique_edges = deciles.unique()
    n_bins = len(unique_edges) - 1

    # Build label names (D1, D2, …)
    labels = [f"D{i+1}" for i in range(n_bins)]

    # Bin the data
    df = df.copy()
    df["decile"] = pd.cut(
        df["prix_m2"],
        bins=unique_edges,
        labels=labels,
        include_lowest=True,
        right=True,
    )

    # Count per decile
    counts = df["decile"].value_counts().reindex(labels, fill_value=0)

    # Build annotation labels showing the price range of each decile
    annotations = []
    for i in range(n_bins):
        low = int(round(unique_edges[i]))
        high = int(round(unique_edges[i + 1]))
        annotations.append(f"{low} – {high}")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=labels,
            y=counts.values,
            text=counts.values,
            textposition="outside",
            marker_color="#636efa",
            hovertemplate=(
                "<b>%{x}</b><br>"
                + "Prix/m² : %{customdata[0]} – %{customdata[1]} €<br>"
                + "Nombre : %{y}<br>"
                + "<extra></extra>"
            ),
            customdata=[(int(round(unique_edges[i])), int(round(unique_edges[i + 1])))
                        for i in range(n_bins)],
            showlegend=False,
        )
    )

    # Add a vertical line at the target price/m²
    target_decile = _target_decile_index(df)
    if target_decile is not None:
        # Use 0-based index for categorical x-axis positioning
        fig.add_vline(
            x=target_decile - 1,
            line=dict(color="red", width=3, dash="dash"),
            annotation_text=f"Réf. 51 m² – 170 k€<br>({TARGET_PRICE_M2:.0f} €/m²)",
            annotation_position="top left",
            annotation_font_size=11,
        )

    # Build tick labels with price ranges
    ticktext = [
        f"D{i+1}<br><span style='font-size:10px'>[{ann}]</span>"
        for i, ann in enumerate(annotations)
    ]

    fig.update_layout(
        title=dict(text="Distribution par décile du prix/m²", x=0.5),
        xaxis=dict(
            title="Décile",
            tickvals=labels,
            ticktext=ticktext,
        ),
        yaxis_title="Nombre d'appartements",
        template="plotly_white",
        height=600,
        width=900,
        margin=dict(b=120),
    )
    return fig


def generate_histogram_by_rooms(df: pd.DataFrame, target_rooms: int = 3) -> go.Figure:
    """Bar chart: decile distribution of price/m² for apartments with a given number of rooms."""
    # Filter for apartments with the target number of rooms
    room_df = df[df["nombre_pieces_principales"] == target_rooms].copy()

    if len(room_df) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Aucun appartement avec {target_rooms} pièces",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
        )
        fig.update_layout(
            title=dict(
                text=f"Distribution par décile du prix/m² – {target_rooms} pièces",
                x=0.5,
            ),
            template="plotly_white",
            height=600,
            width=900,
        )
        return fig

    # Compute decile boundaries (0%, 10%, ..., 100%)
    quantiles = [i / 10 for i in range(11)]
    deciles = room_df["prix_m2"].quantile(quantiles)

    # Drop duplicate bin edges
    unique_edges = deciles.unique()
    n_bins = len(unique_edges) - 1

    # Build label names (D1, D2, …)
    labels = [f"D{i+1}" for i in range(n_bins)]

    # Bin the data
    room_df["decile"] = pd.cut(
        room_df["prix_m2"],
        bins=unique_edges,
        labels=labels,
        include_lowest=True,
        right=True,
    )

    # Count per decile
    counts = room_df["decile"].value_counts().reindex(labels, fill_value=0)

    # Build annotation labels showing the price range of each decile
    annotations = []
    for i in range(n_bins):
        low = int(round(unique_edges[i]))
        high = int(round(unique_edges[i + 1]))
        annotations.append(f"{low} – {high}")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=labels,
            y=counts.values,
            text=counts.values,
            textposition="outside",
            marker_color="#EF553B",
            hovertemplate=(
                "<b>%{x}</b><br>"
                + "Prix/m² : %{customdata[0]} – %{customdata[1]} €<br>"
                + "Nombre : %{y}<br>"
                + "<extra></extra>"
            ),
            customdata=[(int(round(unique_edges[i])), int(round(unique_edges[i + 1])))
                        for i in range(n_bins)],
            showlegend=False,
        )
    )

    # Add a vertical line at the target price/m²
    target_decile = None
    for i in range(n_bins):
        if unique_edges[i] <= TARGET_PRICE_M2 <= unique_edges[i + 1]:
            target_decile = i + 1
            break

    if target_decile is not None:
        # Use 0-based index for categorical x-axis positioning
        fig.add_vline(
            x=target_decile - 1,
            line=dict(color="red", width=3, dash="dash"),
            annotation_text=f"Réf. 51 m² – 170 k€<br>({TARGET_PRICE_M2:.0f} €/m²)",
            annotation_position="top left",
            annotation_font_size=11,
        )

    # Build tick labels with price ranges
    ticktext = [
        f"D{i+1}<br><span style='font-size:10px'>[{ann}]</span>"
        for i, ann in enumerate(annotations)
    ]

    fig.update_layout(
        title=dict(
            text=f"Distribution par décile du prix/m² – {target_rooms} pièces",
            x=0.5,
        ),
        xaxis=dict(
            title="Décile",
            tickvals=labels,
            ticktext=ticktext,
        ),
        yaxis_title="Nombre d'appartements",
        template="plotly_white",
        height=600,
        width=900,
        margin=dict(b=120),
    )
    return fig


def generate_box_plot(df: pd.DataFrame) -> go.Figure:
    """Box plot: price/m² by number of rooms (only groups with ≥3 entries)."""
    room_counts = df["nombre_pieces_principales"].value_counts()
    valid_rooms = room_counts[room_counts >= 3].index
    box_df = df[df["nombre_pieces_principales"].isin(valid_rooms)].copy()
    box_df = box_df.sort_values("nombre_pieces_principales")

    fig = go.Figure()
    fig.add_trace(
        go.Box(
            x=box_df["nombre_pieces_principales"],
            y=box_df["prix_m2"],
            marker_color="#EF553B",
            name="",
            showlegend=False,
        )
    )

    # Add a horizontal line at the target price/m²
    fig.add_hline(
        y=TARGET_PRICE_M2,
        line=dict(color="red", width=3, dash="dash"),
        annotation_text=f"Réf. 51 m² – 170 k€<br>({TARGET_PRICE_M2:.0f} €/m²)",
        annotation_position="bottom left",
        annotation_font_size=11,
    )

    fig.update_layout(
        title=dict(text="Prix/m² par nombre de pièces", x=0.5),
        xaxis_title="Nombre de pièces principales",
        yaxis_title="Prix/m² (€)",
        template="plotly_white",
        height=600,
        width=900,
    )
    fig.update_xaxes(dtick=1)
    return fig


def save_individual_plots(df: pd.DataFrame, output_dir: Path) -> dict[str, Path]:
    """Generate and save all plots as separate HTML files. Return mapping of name to path."""
    output_dir.mkdir(parents=True, exist_ok=True)

    plots = {
        "scatter": generate_scatter_plot,
        "histogram": generate_histogram_plot,
        "box": generate_box_plot,
        "histogram_3rooms": lambda d: generate_histogram_by_rooms(d, target_rooms=3),
    }

    paths = {}
    for key, generator in plots.items():
        fig = generator(df)
        path = output_dir / f"{key}.html"
        fig.write_html(path)
        paths[key] = path
        print(f"✅ Plot saved: {path}")

    return paths