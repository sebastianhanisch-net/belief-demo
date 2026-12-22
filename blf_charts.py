"""Plotly-Bilder. Alle Achsen sind fest (fixedrange), damit Scrollen auf dem Telefon nicht am Bild hängen bleibt."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import blf_constants as C
import blf_evaluation as E
import blf_lauf as L


def _fest(fig, hoehe, legende=True):
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=30, b=10), showlegend=legende, separators=",.",      # Dezimalkomma
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _vergleichslinien(fig, x0, x1, v_stern, v_blind, v_reaktiv):
    """Waagrechte Linien: Belief-optimal, blind, reaktiv (fällt reaktiv mit blind zusammen, steht eine gemeinsame Linie)."""
    linien = [("Belief-optimal", v_stern, C.FARBE_OPT, "solid")]
    if abs(v_reaktiv - v_blind) < 1e-3:
        linien.append(("blind (reaktiv gleich)", v_blind, C.FARBE_BLIND, "dash"))
    else:
        linien.append(("blind", v_blind, C.FARBE_BLIND, "dash"))
        linien.append(("reaktiv", v_reaktiv, C.FARBE_REAKTIV, "dot"))
    for name, wert, farbe, strich in linien:
        fig.add_trace(go.Scatter(x=[x0, x1], y=[wert, wert], mode="lines", name=f"{name}: {E.zahl(wert)}",
                                 line=dict(color=farbe, width=2, dash=strich), hoverinfo="skip"))
    return [wert for _, wert, _, _ in linien]


def tiger_kurve(d):
    """Ertrag der Regel "öffnen ab Vorsprung n" für n = 1 bis 10."""
    ns = list(range(1, C.VORSPRUNG_BILD + 1))
    q = d["q"]
    fig = go.Figure()
    vergleich = _vergleichslinien(fig, 0.6, C.VORSPRUNG_BILD + 0.4, d["v_stern"], d["v_blind"], d["v_reaktiv"])
    werte = d["werte"][1:]
    fig.add_trace(go.Scatter(
        x=ns, y=werte, mode="lines+markers", name="Schwellenregel", line=dict(color=C.FARBE_REGEL),
        marker=dict(size=[15 if n == d["n_stern"] else 8 for n in ns], color=C.FARBE_REGEL),
        customdata=[E.sicherheit_text(q ** n / (q ** n + (1 - q) ** n)) for n in ns],
        hovertemplate="Vorsprung %{x}, öffnet ab %{customdata} Sicherheit<br>Ertrag %{y:.2f}<extra></extra>"))
    unten, oben = min(werte + vergleich), max(werte + vergleich)
    rand = 0.08 * (oben - unten)
    fig.update_xaxes(range=[0.6, C.VORSPRUNG_BILD + 0.4], tickvals=ns,
                     ticktext=[f"{n}<br>{E.sicherheit_text(q ** n / (q ** n + (1 - q) ** n)).replace('über ', '> ')}" for n in ns],
                     title_text="Nötiger Vorsprung und die Sicherheit, ab der geöffnet wird")
    fig.update_yaxes(range=[unten - rand, oben + rand], title_text="Ertrag")
    return _fest(fig, 420)


def gang_kurve(d):
    """Ertrag von "rechts, bis P(Zielzelle) >= s" über s; die besten Schwellen sind als Band markiert."""
    s = d["s"]
    fig = go.Figure()
    vergleich = _vergleichslinien(fig, s[0], s[-1], d["v_stern"], d["v_blind"], d["v_reaktiv"])
    fig.add_trace(go.Scatter(x=s, y=d["kurve"], mode="lines+markers", name="Schwellenregel", line=dict(color=C.FARBE_REGEL),
                             marker=dict(size=5), hovertemplate="abliefern ab %{x:.0%}<br>Ertrag %{y:.2f}<extra></extra>"))
    for a, b in d["bereiche"]:
        fig.add_vrect(x0=a - 0.005, x1=b + 0.005, fillcolor=C.FARBE_OPT, opacity=0.2, line_width=0)
    unten, oben = min(d["kurve"] + vergleich), max(d["kurve"] + vergleich)
    rand = 0.08 * (oben - unten)
    fig.update_xaxes(range=[0.49, 1.0], tickformat=".0%", title_text="Abliefern ab dieser Wahrscheinlichkeit für die Zielzelle (s)")
    fig.update_yaxes(range=[unten - rand, oben + rand], title_text="Ertrag")
    return _fest(fig, 420)


def hoergebiet(tabelle, q):
    """Belief-Achse 0 bis 1 über der Sensorgüte: zwischen 1 - b* und b* wird gehört, außerhalb geöffnet."""
    zeilen = [z for z in tabelle if z["q"] >= 0.6 - 1e-9]
    x = [z["q"] for z in zeilen]
    oben = [z["b_grenze"] for z in zeilen]
    unten = [1 - b for b in oben]
    fig = go.Figure()

    def flaeche(name, y0, y1, farbe):
        fig.add_trace(go.Scatter(x=x, y=y0, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x, y=y1, mode="lines", line=dict(width=0), fill="tonexty", fillcolor=farbe, name=name, hoverinfo="skip"))

    flaeche("öffnen", [0.0] * len(x), unten, C.FARBE_OEFFNEN)
    flaeche("hören", unten, oben, C.FARBE_HOEREN)
    fig.add_trace(go.Scatter(x=x, y=[1.0] * len(x), mode="lines", line=dict(width=0), fill="tonexty", fillcolor=C.FARBE_OEFFNEN,
                             showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=oben, mode="lines+markers", name="Grenze b*", line=dict(color="#555555"),
                             hovertemplate="q = %{x}: öffnen ab b* = %{y:.1%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=unten, mode="lines", line=dict(color="#555555"), showlegend=False, hoverinfo="skip"))
    fig.add_vline(x=q, line=dict(color=C.FARBE_REGEL, dash="dot"))
    fig.update_xaxes(range=[0.595, 0.995], title_text="Sensorgüte q (gestrichelt: Ihre Einstellung)")
    fig.update_yaxes(range=[0, 1], tickformat=".0%", title_text="P(Tiger rechts)")
    return _fest(fig, 320)


def _spuren(fig, welt, d, row):
    """Zwei Zeilen unter dem Belief: welche Meldung kam, was getan wurde."""
    t = list(range(1, len(d["a"]) + 1))
    meld = L.meldungen(welt, d)
    fig.add_trace(go.Scatter(x=t, y=[1] * len(t), mode="text", text=[L.OHNE if m is None else L.MELDUNG_KURZ[welt][m] for m in meld],
                             customdata=["keine Meldung mit Aussage" if m is None else L.MELDUNG_NAMEN[welt][m] for m in meld],
                             hovertemplate="Schritt %{x}: %{customdata}<extra></extra>", showlegend=False, textfont=dict(size=13)),
                  row=row, col=1)
    akt = [int(a) for a in d["a"]]
    handelt = 0 if welt == "tiger" else 1                     # die "normale" Aktion (hören bzw. rechts) wird schwächer gezeigt
    fig.add_trace(go.Scatter(x=t, y=[0] * len(t), mode="text", text=[L.AKTION_KURZ[welt][a] for a in akt],
                             customdata=[L.AKTION_NAMEN[welt][a] for a in akt], hovertemplate="Schritt %{x}: %{customdata}<extra></extra>",
                             showlegend=False, textfont=dict(size=15, color=[C.FARBE_BLIND if a == handelt else C.FARBE_REAKTIV for a in akt])),
                  row=row, col=1)
    fig.update_yaxes(range=[-0.6, 1.6], tickvals=[0, 1], ticktext=["Aktion", "Meldung"], showgrid=False, zeroline=False, row=row, col=1)
    fig.update_xaxes(range=[0.4, len(t) + 0.6], title_text="Schritt", row=row, col=1)


def tiger_lauf(d, b_grenze, mit_zustand):
    t = list(range(1, len(d["a"]) + 1))
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.04)
    for y0, y1, farbe in ((0, 1 - b_grenze, C.FARBE_OEFFNEN), (1 - b_grenze, b_grenze, C.FARBE_HOEREN), (b_grenze, 1, C.FARBE_OEFFNEN)):
        fig.add_hrect(y0=y0, y1=y1, fillcolor=farbe, line_width=0, layer="below", row=1, col=1)
    b = [float(x[1]) for x in d["b"][:len(t)]]
    fig.add_trace(go.Scatter(x=t, y=b, mode="lines+markers", name="Belief P(Tiger rechts)", line=dict(color=C.FARBE_REGEL),
                             hovertemplate="Schritt %{x}: %{y:.1%}<extra></extra>"), row=1, col=1)
    if mit_zustand:
        fig.add_trace(go.Scatter(x=t, y=[float(s) for s in d["s"][:len(t)]], mode="markers", name="wahrer Zustand (unten links, oben rechts)",
                                 marker=dict(symbol="diamond", size=6, color="#555555"), hoverinfo="skip"), row=1, col=1)
    fig.update_yaxes(range=[-0.05, 1.05], tickvals=[0, 0.25, 0.5, 0.75, 1], tickformat=".0%", row=1, col=1)
    _spuren(fig, "tiger", d, 2)
    return _fest(fig, 460)


def gang_lauf(d, s, mit_zustand):
    t = list(range(1, len(d["a"]) + 1))
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.45, 0.33, 0.22], vertical_spacing=0.04)
    z = [[float(d["b"][i][c]) for i in range(len(t))] for c in range(4)]
    fig.add_trace(go.Heatmap(x=t, y=[0, 1, 2, 3], z=z, zmin=0, zmax=1, colorscale="Blues", showscale=False,
                             hovertemplate="Schritt %{x}, Zelle %{y}: %{z:.1%}<extra></extra>"), row=1, col=1)
    if mit_zustand:
        fig.add_trace(go.Scatter(x=t, y=[int(x) for x in d["s"][:len(t)]], mode="markers", name="wahre Zelle",
                                 marker=dict(symbol="circle", size=7, color=C.FARBE_REAKTIV, line=dict(color="#ffffff", width=1)),
                                 hoverinfo="skip"), row=1, col=1)
    fig.update_yaxes(tickvals=[0, 1, 2, 3], ticktext=["Zelle 0", "Zelle 1", "Zelle 2", "Ziel 3"], range=[-0.5, 3.5], row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=z[C.ZIELZELLE], mode="lines+markers", name="P(Zielzelle)", line=dict(color=C.FARBE_REGEL),
                             hovertemplate="Schritt %{x}: %{y:.1%}<extra></extra>"), row=2, col=1)
    fig.add_trace(go.Scatter(x=[0.4, len(t) + 0.6], y=[s, s], mode="lines", name=f"Schwelle {E.prozent(s)}",
                             line=dict(color=C.FARBE_REAKTIV, dash="dash"), hoverinfo="skip"), row=2, col=1)
    fig.update_yaxes(range=[0, 1.05], tickvals=[0, 0.5, 1], tickformat=".0%", row=2, col=1)
    _spuren(fig, "gang", d, 3)
    return _fest(fig, 560)
