"""导出 post_persist 扫描的逐种子撤出期孤立率（供小提琴图），不改动冻结结果。
与 scan_post_persist.py 同参数（占位画像、decay 0.06、seed 1–20）。"""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_decay_outcomes import run_once, summarize  # noqa: E402
from scan_post_persist import SEEDS, PP_VALUES, DECAY  # noqa: E402

async def main():
    out = {"seeds": SEEDS, "decay": DECAY, "none": [], "casework": [], "timebank": {}}
    for s in SEEDS:
        out["none"].append(summarize(await run_once(s, DECAY, "none", params={}))["post_isolation_rate"])
        out["casework"].append(summarize(await run_once(s, DECAY, "casework", params={}))["post_isolation_rate"])
    for pp in PP_VALUES:
        out["timebank"][str(pp)] = [summarize(await run_once(s, DECAY, "timebank", params={"post_persist": pp}))["post_isolation_rate"] for s in SEEDS]
    Path(__file__).with_name("scan_post_persist_seeds.json").write_text(json.dumps(out, indent=1))
asyncio.run(main())
