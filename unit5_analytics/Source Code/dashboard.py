"""dashboard.py - Matplotlib/Seaborn charts, PNG dashboard and HTML dashboard."""
import base64
import html
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

import analysis as an
from config import CHART_DIR, GRADE_ORDER, MIN_ATTENDANCE, OUT_DIR, SUBJECTS

PALETTE = {"A+": "#1b7f5c", "A": "#4caf7d", "B": "#8bc34a", "C": "#f2c744", "D": "#f29d44", "F": "#d9534f"}
NICE = {s: s.replace("_", " ") for s in SUBJECTS}
sns.set_theme(style="whitegrid", font_scale=0.95)


# ---------- individual chart functions (each draws on a given Axes) ----------
def grade_count(df, ax):                                           # count plot
    counts = an.grade_distribution(df)
    bars = ax.bar(counts.index.astype(str), counts.values, color=[PALETTE[g] for g in counts.index])
    ax.bar_label(bars)
    ax.set(title="Grade Distribution (count plot)", xlabel="Grade", ylabel="Students")


def grade_pie(df, ax):                                             # pie chart
    d = an.grade_distribution(df)
    d = d[d > 0]
    ax.pie(d, labels=d.index, autopct="%1.0f%%", pctdistance=0.72, colors=[PALETTE[g] for g in d.index],
           startangle=90, counterclock=False, wedgeprops={"edgecolor": "white"})
    ax.set_title("Grade Share")


def subject_bar(df, ax):                                           # bar chart
    s = an.subject_summary(df)["mean"]
    bars = ax.bar([NICE[i] for i in s.index], s.values, color=sns.color_palette("viridis", len(s)))
    ax.set(title="Average Marks by Subject", xlabel="", ylabel="Mean marks", ylim=(0, 100))
    ax.bar_label(bars, fmt="%.1f")
    ax.tick_params(axis="x", rotation=20)


def subject_box(df, ax):                                           # box plot
    long = df.melt(value_vars=SUBJECTS, var_name="Subject", value_name="Marks")
    long["Subject"] = long["Subject"].map(NICE)
    sns.boxplot(data=long, x="Subject", y="Marks", hue="Subject", palette="Set2", legend=False, ax=ax)
    ax.set(title="Marks Spread by Subject", xlabel="")
    ax.tick_params(axis="x", rotation=20)


def marks_hist(df, ax):                                            # histogram
    sns.histplot(df["average"], bins=12, kde=True, color="#3b6fb6", ax=ax)
    ax.axvline(df["average"].mean(), color="red", ls="--", label=f"Mean {df['average'].mean():.1f}")
    ax.set(title="Distribution of Student Averages", xlabel="Average marks", ylabel="Students")
    ax.legend()


def attendance_hist(df, ax):                                       # histogram
    sns.histplot(df["attendance_pct"], bins=12, color="#7a5fb0", ax=ax)
    ax.axvline(MIN_ATTENDANCE, color="red", ls="--", label=f"{MIN_ATTENDANCE}% minimum")
    ax.set(title="Attendance Distribution", xlabel="Attendance %", ylabel="Students")
    ax.legend()


def semester_line(df, ax):                                         # line graph
    t = an.semester_subject_trend(df)
    for s in SUBJECTS:
        ax.plot(t.index, t[s], marker="o", label=NICE[s])
    ax.plot(t.index, t.mean(axis=1), "k--", lw=2.2, marker="s", label="Overall")
    ax.set(title="Semester Trend by Subject", xlabel="Semester", ylabel="Mean marks")
    ax.set_xticks(list(t.index))
    ax.legend(fontsize=7, ncol=2)


def correlation_heatmap(df, ax):                                   # heatmap
    c = an.correlations(df)
    c.index = [NICE.get(i, i.replace("_", " ")) for i in c.index]
    c.columns = c.index
    sns.heatmap(c, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1,
                cbar=False, annot_kws={"size": 7}, ax=ax)
    ax.set_title("Correlation Heatmap")
    ax.tick_params(axis="x", rotation=40, labelsize=7)
    ax.tick_params(axis="y", labelsize=7)


def department_bar(df, ax):                                        # bar chart
    d = an.department_performance(df)
    bars = ax.bar(d.index, d["average"], color=sns.color_palette("mako", len(d)))
    ax.set(title="Average Marks by Department", xlabel="", ylabel="Mean average", ylim=(0, 100))
    ax.bar_label(bars, fmt="%.1f")


def top_students_bar(df, ax):                                      # bar chart
    t = an.toppers(df, 10).iloc[::-1]
    bars = ax.barh(t["name"], t["average"], color=sns.color_palette("crest", len(t)))
    ax.set(title="Top 10 Students", xlabel="Average marks", ylabel="", xlim=(0, 105))
    ax.bar_label(bars, fmt="%.1f", padding=2, fontsize=8)
    ax.tick_params(axis="y", labelsize=8)


def attendance_vs_marks(df, ax):                                   # scatter / regression
    sns.regplot(data=df, x="attendance_pct", y="average", scatter_kws={"alpha": .55, "s": 22}, line_kws={"color": "red"}, ax=ax)
    ax.set(title="Attendance vs Average Marks", xlabel="Attendance %", ylabel="Average marks")


def semester_box(df, ax):                                          # box plot
    sns.boxplot(data=df, x="semester", y="average", hue="semester", palette="Blues", legend=False, ax=ax)
    ax.set(title="Student Averages by Semester", xlabel="Semester", ylabel="Average marks")


CHARTS = {"grade_distribution": grade_count, "grade_share_pie": grade_pie, "subject_averages": subject_bar,
          "subject_boxplot": subject_box, "average_histogram": marks_hist, "attendance_histogram": attendance_hist,
          "semester_trend": semester_line, "correlation_heatmap": correlation_heatmap,
          "department_averages": department_bar, "top_10_students": top_students_bar,
          "attendance_vs_marks": attendance_vs_marks, "semester_boxplot": semester_box}


def save_all_charts(df, folder=CHART_DIR):
    os.makedirs(folder, exist_ok=True)
    paths = []
    for name, fn in CHARTS.items():
        fig, ax = plt.subplots(figsize=(7, 4.5))
        fn(df, ax)
        fig.tight_layout()
        p = os.path.join(folder, f"{name}.png")
        fig.savefig(p, dpi=130)
        plt.close(fig)
        paths.append(p)
    return paths


def build_dashboard(df, path=None):
    """One-page PNG dashboard: KPI tiles, 8 charts, key insights."""
    path = path or os.path.join(OUT_DIR, "dashboard.png")
    k = an.kpis(df)
    fig = plt.figure(figsize=(20, 22), facecolor="#f4f6fa")
    gs = fig.add_gridspec(5, 4, height_ratios=[0.55, 1, 1, 1, 0.7], hspace=0.42, wspace=0.40,
                          left=0.05, right=0.97, top=0.95, bottom=0.03)
    fig.suptitle("Academic Performance Dashboard", fontsize=26, fontweight="bold", y=0.985)
    tiles = [("Total students", f"{k['total_students']}"), ("Average marks", f"{k['average_marks']}"),
             ("Highest scorer", f"{k['highest_scorer'].split(' (')[0]}\n{k['highest_average']} avg"),
             ("Avg attendance", f"{k['avg_attendance']}%\n{k['below_75_attendance']} below 75%")]
    for i, (label, value) in enumerate(tiles):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor("white"); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#cfd6e4")
        ax.text(0.5, 0.68, value, ha="center", va="center", fontsize=22, fontweight="bold", color="#1f3b73")
        ax.text(0.5, 0.12, label, ha="center", va="center", fontsize=13, color="#555")
    layout = [(1, 0, grade_count), (1, 1, grade_pie), (1, 2, subject_bar), (1, 3, department_bar),
              (2, 0, semester_line), (2, 1, subject_box), (2, 2, marks_hist), (2, 3, attendance_hist),
              (3, 0, attendance_vs_marks), (3, 1, correlation_heatmap), (3, 2, top_students_bar), (3, 3, semester_box)]
    for r, c, fn in layout:
        fn(df, fig.add_subplot(gs[r, c]))
    ax = fig.add_subplot(gs[4, :])
    ax.axis("off")
    ax.text(0, 1, "Academic insights", fontsize=17, fontweight="bold", va="top", color="#1f3b73")
    ax.text(0, 0.80, "\n".join("•  " + line for line in an.insights(df)), fontsize=12.5, va="top", linespacing=1.7)
    fig.savefig(path, dpi=80, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def build_html_dashboard(df, path=None):
    """Self-contained HTML dashboard (charts embedded as base64)."""
    path = path or os.path.join(OUT_DIR, "dashboard.html")
    k = an.kpis(df)
    imgs = []
    for name in CHARTS:
        with open(os.path.join(CHART_DIR, f"{name}.png"), "rb") as f:
            imgs.append((name.replace("_", " ").title(), base64.b64encode(f.read()).decode()))
    tiles = "".join(f"<div class='tile'><b>{html.escape(str(v))}</b><span>{t}</span></div>" for t, v in [
        ("Total students", k["total_students"]), ("Average marks", k["average_marks"]),
        ("Highest scorer", k["highest_scorer"]), ("Avg attendance", f"{k['avg_attendance']}%"),
        ("Pass rate", f"{k['pass_rate']}%"), ("Below 75% attendance", k["below_75_attendance"])])
    figs = "".join(f"<figure><img alt='{t}' src='data:image/png;base64,{b}'><figcaption>{t}</figcaption></figure>" for t, b in imgs)
    notes = "".join(f"<li>{html.escape(i)}</li>" for i in an.insights(df))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Academic Performance Dashboard</title><style>
body{{font-family:system-ui,sans-serif;margin:0;background:#f4f6fa;color:#1c2333}}header{{background:#1f3b73;color:#fff;padding:20px 32px}}
main{{padding:24px 32px;max-width:1400px;margin:auto}}.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}}
.tile{{background:#fff;border:1px solid #d6dcea;border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:4px}}
.tile b{{font-size:1.3rem;color:#1f3b73}}.tile span{{color:#667}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:16px;margin-top:20px}}
figure{{margin:0;background:#fff;border:1px solid #d6dcea;border-radius:10px;padding:10px}}img{{max-width:100%}}figcaption{{text-align:center;color:#667;font-size:.85rem}}
section{{background:#fff;border:1px solid #d6dcea;border-radius:10px;padding:8px 24px;margin-top:20px}}</style></head><body>
<header><h1 style="margin:0">Academic Performance Dashboard</h1><small>Synthetic dataset - {k['total_students']} students</small></header>
<main><div class="tiles">{tiles}</div><section><h2>Academic insights</h2><ul>{notes}</ul></section><div class="grid">{figs}</div></main></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path
