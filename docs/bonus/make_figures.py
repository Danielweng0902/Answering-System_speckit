#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""加分作業第 1–3 項的圖表產生器。

用法：
  python3 make_figures.py            # 讀 data/flowA_sessions.csv（有 flowB 也會自動納入）

輸出（figures/，200 dpi PNG，可直接放進 report_groupXX.pdf）：
  fig7-flow-time.png   流程時間比較（API／工具／非 AI，堆疊長條＋百分比）
  fig8-tokens.png      Token 使用比較：(a) 全部四類（線性堆疊，標值） (b) 排除 cache read
  fig9-cost.png        費用比較：(a) 四類費用（原始估值） (b) 每 active 小時（原始 vs Sonnet 5.5 換算）

口徑：
  * 非 AI 占用 = active_min − api_min − tool_min（題目定義；api/tool 為獨立估算，
    單一 session 可能為負，加總後如仍為負會在圖上標註「估算誤差」）
  * Sonnet 5.5 換算單價取自 session_stats.py 內建價格表：
    input $2 / output $10 / cache read $0.10 / cache creation $2.50（每 MTok）
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from collect_stats import aggregate, import_flow_b, SONNET_5_5_RATES

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIGS = os.path.join(HERE, "figures")

FLOW_LABELS = {"A": "SpecKit（本組）", "B": "OpenSpec 組"}
FLOW_COLORS = {"A": "#4C72B0", "B": "#C44E52"}

# 中文字型（macOS）；找不到就退回 matplotlib 預設
for name in ("Heiti TC", "PingFang HK", "Songti TC", "Arial Unicode MS"):
    if name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = [name]
        break
plt.rcParams["axes.unicode_minus"] = False

C_API, C_TOOL, C_NONAI = "#4C72B0", "#DD8452", "#A5C8E1"
C_IN, C_OUT, C_CR, C_CC = "#4C72B0", "#DD8452", "#55A868", "#C44E52"


def compute_normalized(totals):
    """以 Sonnet 5.5 單價換算費用（token 已知時重算，保證兩邊同一公式）。"""
    rates = SONNET_5_5_RATES
    t = totals["tokens"]
    norm = {k: t[k] / 1e6 * rates[k] for k in t}
    active = totals["active_min"]
    totals["normalized_cost_usd_sonnet55"] = {k: round(v, 2) for k, v in norm.items()}
    totals["normalized_total_cost_usd_sonnet55"] = round(sum(norm.values()), 2)
    totals["normalized_cost_per_active_hour_usd_sonnet55"] = (
        round(sum(norm.values()) / (active / 60), 2) if active else None)
    return totals


def load_flows():
    import csv
    import json
    flows = {}
    # Flow A：逐 session CSV → 彙總
    path_a = os.path.join(DATA, "flowA_sessions.csv")
    if os.path.exists(path_a):
        with open(path_a, newline="", encoding="utf-8") as f:
            rows = [dict((k, _num(v)) if _is_num_col(k) else (k, v)
                         for k, v in r.items())
                    for r in csv.DictReader(f)]
        flows["A"] = aggregate(rows)
    # Flow B：優先用逐 session CSV；沒有的話用對方提供的彙整表 JSON
    path_b = os.path.join(DATA, "flowB_sessions.csv")
    path_b_totals = os.path.join(DATA, "flowB_totals.json")
    if os.path.exists(path_b):
        flows["B"] = import_flow_b(path_b) and aggregate(import_flow_b(path_b))
    elif os.path.exists(path_b_totals):
        with open(path_b_totals, encoding="utf-8") as f:
            flows["B"] = json.load(f)
    # 換算費用一律用同一公式重算（兩邊一致）
    for k in flows:
        compute_normalized(flows[k])
    return flows


_NUM_COLS = None


def _is_num_col(col):
    return col.endswith("_min") or col.endswith("_usd") or col.endswith("_tokens") \
        or col == "cost_per_active_min_usd"


def _num(v):
    v = (v or "").strip() if isinstance(v, str) else v
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return v


def fmt_tok(v):
    return f"{v/1e6:.1f}M" if v >= 1e6 else f"{v/1e3:.0f}K"


def fmt_min(v):
    return f"{v:.0f}"


def fig7(flows):
    """流程時間比較：水平堆疊長條。"""
    keys = list(flows)
    fig, ax = plt.subplots(figsize=(7.2, 1.4 + 0.9 * len(keys)))
    ypos = range(len(keys))
    for i, k in enumerate(keys):
        t = flows[k]
        api, tool = t["api_min"], t["tool_min"]
        nonai = t["non_ai_min"]
        total = t["active_min"]
        neg = nonai < 0
        segs = [("API 回應", api, C_API), ("工具執行", tool, C_TOOL),
                ("非 AI 占用", max(nonai, 0), C_NONAI)]
        left = 0.0
        for label, val, color in segs:
            ax.barh(i, val, left=left, height=0.55, color=color, edgecolor="white",
                    label=label if i == 0 else None)
            if total > 0 and val / total >= 0.06:
                ax.text(left + val / 2, i, f"{val/total*100:.0f}%",
                        ha="center", va="center", fontsize=9, color="white" if color != C_NONAI else "#1f3b57")
            left += val
        note = f" 共 {total:.0f} 分鐘" + ("（非 AI 為負：估算誤差）" if neg else "")
        ax.text(left + total * 0.01, i, note, va="center", fontsize=9)
    ax.set_yticks(list(ypos))
    ax.set_yticklabels([FLOW_LABELS.get(k, k) for k in keys])
    ax.set_xlabel("分鐘（active_min，閒置不計）")
    ax.set_xlim(0, max(t["active_min"] for t in flows.values()) * 1.32)
    ax.legend(loc="lower right", fontsize=9, ncol=3, framealpha=0.9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig7-flow-time.png"), dpi=200)
    plt.close(fig)


def fig8(flows):
    """Token 使用比較：(a) 四類全列 (b) 排除 cache read。"""
    keys = list(flows)
    cats = [("input", "輸入", C_IN), ("output", "輸出", C_OUT),
            ("cache_read", "Cache 讀取", C_CR), ("cache_creation", "Cache 寫入", C_CC)]
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.6),
                             gridspec_kw={"height_ratios": [1, 1.15]})
    ax = axes[0]
    for i, k in enumerate(keys):
        t = flows[k]
        left = 0
        for key, label, color in cats:
            v = t["tokens"][key]
            ax.barh(i, v, left=left, height=0.55, color=color, edgecolor="white",
                    label=label if i == 0 else None)
            left += v
        ax.text(left * 1.01, i, f" 共 {fmt_tok(t['total_tokens'])} tokens", va="center", fontsize=9)
    ax.set_yticks(range(len(keys)))
    ax.set_yticklabels([FLOW_LABELS.get(k, k) for k in keys])
    ax.set_title("(a) 全部 token（線性座標：cache 讀取佔大宗）", fontsize=10, loc="left")
    ax.set_xlim(0, max(t["total_tokens"] for t in flows.values()) * 1.35)
    ax.xaxis.set_major_formatter(lambda v, _: fmt_tok(v))
    ax.legend(loc="lower right", fontsize=8, ncol=4, framealpha=0.9)
    ax.spines[["top", "right"]].set_visible(False)

    ax = axes[1]
    x = range(len(cats) - 1)  # 排除 cache_read
    w = 0.8 / max(len(keys), 1)
    for j, k in enumerate(keys):
        t = flows[k]
        vals = [t["tokens"][c[0]] for c in cats if c[0] != "cache_read"]
        bars = ax.bar([xi + (j - (len(keys) - 1) / 2) * w for xi in x], vals,
                      width=w * 0.92, label=FLOW_LABELS.get(k, k),
                      color=FLOW_COLORS.get(k, "#777777"))
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, fmt_tok(v),
                    ha="center", va="bottom", fontsize=8)
    ax.margins(y=0.18)
    ax.set_xticks(list(x))
    ax.set_xticklabels([c[1] for c in cats if c[0] != "cache_read"])
    ax.set_title("(b) 排除 cache 讀取（看清三類的相對量）", fontsize=10, loc="left")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig8-tokens.png"), dpi=200)
    plt.close(fig)


def fig9(flows):
    """費用比較：(a) 四類費用（原始估值）(b) 每 active 小時（原始 vs Sonnet 5.5 換算）。"""
    keys = list(flows)
    cats = [("input", "輸入", C_IN), ("output", "輸出", C_OUT),
            ("cache_read", "Cache 讀取", C_CR), ("cache_creation", "Cache 寫入", C_CC)]
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.8),
                             gridspec_kw={"height_ratios": [1, 1]})
    ax = axes[0]
    for i, k in enumerate(keys):
        t = flows[k]
        left = 0
        for key, label, color in cats:
            v = t["cost_usd"][key]
            ax.barh(i, v, left=left, height=0.55, color=color, edgecolor="white",
                    label=label if i == 0 else None)
            if t["total_cost_usd"] > 0 and v / t["total_cost_usd"] >= 0.06:
                ax.text(left + v / 2, i, f"{v/t['total_cost_usd']*100:.0f}%",
                        ha="center", va="center", fontsize=9,
                        color="white" if color in (C_IN, C_CR) else "#3a2a1a")
            left += v
        ax.text(left * 1.01, i, f" 共 ${t['total_cost_usd']:.2f}", va="center", fontsize=9)
    ax.set_yticks(range(len(keys)))
    ax.set_yticklabels([FLOW_LABELS.get(k, k) for k in keys])
    ax.set_title("(a) 費用組成（session_stats.py 依各模型實際單價的 API 等值估算）",
                 fontsize=10, loc="left")
    ax.set_xlim(0, max(t["total_cost_usd"] for t in flows.values()) * 1.32)
    ax.set_xlabel("美元")
    ax.legend(loc="lower right", fontsize=8, ncol=4, framealpha=0.9)
    ax.spines[["top", "right"]].set_visible(False)

    ax = axes[1]
    metrics = ["cost_per_active_hour_usd", "normalized_cost_per_active_hour_usd_sonnet55"]
    labels = ["原始估值（各模型實際單價）", "Sonnet 5.5 單價換算"]
    x = range(len(metrics))
    w = 0.8 / max(len(keys), 1)
    for j, k in enumerate(keys):
        t = flows[k]
        vals = [t[m] for m in metrics]
        bars = ax.bar([xi + (j - (len(keys) - 1) / 2) * w for xi in x], vals,
                      width=w * 0.9, label=FLOW_LABELS.get(k, k),
                      color=FLOW_COLORS.get(k, "#777777"))
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, f"${v:.2f}",
                    ha="center", va="bottom", fontsize=9)
    ax.margins(y=0.18)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_title("(b) 每 active 小時平均費用", fontsize=10, loc="left")
    ax.set_ylabel("美元 / active 小時")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig9-cost.png"), dpi=200)
    plt.close(fig)


def main():
    os.makedirs(FIGS, exist_ok=True)
    flows = load_flows()
    if not flows:
        raise SystemExit("找不到 data/flowA_sessions.csv，先跑 collect_stats.py")
    print("納入圖表的流程：", ", ".join(FLOW_LABELS.get(k, k) for k in flows))
    fig7(flows)
    fig8(flows)
    fig9(flows)
    for name in ("fig7-flow-time.png", "fig8-tokens.png", "fig9-cost.png"):
        p = os.path.join(FIGS, name)
        print("產出", p, f"({os.path.getsize(p)//1024} KB)")


if __name__ == "__main__":
    main()
