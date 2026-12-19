"""Inspect a SwiftUI recording with the active Xcode. Requires Python 3.9+."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

LONG = ("--list", "Long Updates", "--arrange-columns",
        "Start|Process|View Name|Update Type|Duration|Downstream Cost")
GRAPH = ("--object-graph", "Cause & Effect Graph")


def xctrace(*args):
    result = subprocess.run(["xcrun", "xctrace", *args], text=True, capture_output=True)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip()[-1500:] or
                         f"xctrace exited with {result.returncode}")
    if result.stderr.strip():
        print(result.stderr.strip()[-1000:], file=sys.stderr)
    return result.stdout


def check_tools():
    print(xctrace("version").strip())
    help_text = xctrace("help", "show")
    if "--object-graph" not in help_text or "json" not in help_text:
        raise ValueError("This xctrace lacks graph or JSON support. Check xcode-select "
                         "and DEVELOPER_DIR. Use toc and text summaries on older Xcode.")
    if "SwiftUI" not in xctrace("list", "templates").splitlines():
        raise ValueError("SwiftUI recording template unavailable.")


def cell(row, name, key="value"):
    return row["columns"].get(name, {}).get(key)


def regions(trace):
    data = json.loads(xctrace("show", *trace, "--track", "Points of Interest",
                              "--list", "List: Regions of Interest", "--format", "json"))
    for name in ("Start", "Duration"):
        if data["columns"][name].get("unit") != "ns":
            raise ValueError(f"Unknown {name} unit. Inspect the raw list.")
    return data["rows"]


def complete(row):
    return cell(row, "End Process", "formatted") not in (None, "", "n/a", "–")


def select_interval(trace, args):
    if args.regions or args.region is not None:
        rows = regions(trace)
        if args.regions:
            for row in rows:
                print(row["id"], "complete" if complete(row) else "OPEN", cell(row, "Start", "formatted"),
                      cell(row, "Duration", "formatted"), cell(row, "Start Process", "formatted"),
                      cell(row, "Name", "formatted"), cell(row, "Start Message", "formatted") or "")
            if not rows:
                raise ValueError("No regions found. Choose an explicit range.")
            return
        matches = [row for row in rows if row["id"] == args.region]
        if len(matches) != 1:
            raise ValueError("Unknown or ambiguous region. Check --regions for this run.")
        row = matches[0]
        start, duration = cell(row, "Start"), cell(row, "Duration")
        if not complete(row) or start is None or start < 0 or not duration or duration < 0:
            raise ValueError("Incomplete interval. Select a completed region.")
        return ["--time-start", f"{start}ns", "--duration", f"{duration}ns"]
    if args.start:
        return ["--time-start", args.start, "--duration", args.duration]
    return []


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", nargs="?", type=Path, help="Omit to check tool support")
    parser.add_argument("--run", help="Run number or label for a multi-run trace")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--regions", action="store_true", help="List signposted intervals")
    selection.add_argument("--region", help="Row ID from --regions for this trace and run")
    selection.add_argument("--start", help="Start with unit, e.g. 3s or 2500ms")
    parser.add_argument("--duration", help="Duration with unit, e.g. 500ms")
    parser.add_argument("--out", type=Path, help="Create a new private report directory")
    graph = parser.add_mutually_exclusive_group()
    graph.add_argument("--summary", action="store_true", help="Also rank all updates by view (can be slow)")
    graph.add_argument("--view", help="Only summarize updates matching this view-name substring")
    graph.add_argument("--cpu", action="store_true", help="Inspect Time Profiler independently for sampling and tracing costs")
    graph.add_argument("--focus", help="Long Updates row ID in this exact window")
    graph.add_argument("--seed", help="One graph node ID in this exact window")
    parser.add_argument("--depth", type=int, choices=range(1, 5), default=1)
    args = parser.parse_args()
    if bool(args.start) != bool(args.duration):
        parser.error("--start and --duration must be given together")
    if args.regions and (args.focus or args.seed or args.out or args.summary or args.cpu or args.view):
        parser.error("Use --regions alone with the trace and optional --run")
    if (args.focus or args.seed) and not args.out:
        parser.error("Select a new --out directory for the graph")
    if args.seed and (args.seed.lower() == "all" or "," in args.seed):
        parser.error("Choose one graph node, not an entire graph")
    if not args.trace and len(sys.argv) > 1:
        parser.error("Provide a trace path")
    return args


def rank_views(summary):
    # All Updates groups by process, module, view, description, then category.
    # Do not add a parent's totals to its descendants.
    levels = []
    views = []
    for node in summary["nodes"]:
        level = levels[node["parentIndex"]] + 1 if "parentIndex" in node else 0
        levels.append(level)
        if level == 3:
            module = summary["nodes"][node["parentIndex"]]
            process = summary["nodes"][module["parentIndex"]]
            views.append((node, f'{process["name"]} / {module["name"]} / {node["name"]}'))
    if not views:
        raise ValueError("No grouped view updates. Verify the window and summary structure.")
    for key in ("Duration", "Count", "Max Duration"):
        print(f"By {key} (count, total, longest, process / module / view)")
        for node, path in sorted(views, key=lambda pair: cell(pair[0], key), reverse=True)[:6]:
            print(" ", cell(node, "Count"), cell(node, "Duration", "formatted"),
                  cell(node, "Max Duration", "formatted"), path)


def inspect_cpu(nodes):
    if not nodes or not any(cell(n, "Weight") for n in nodes):
        raise ValueError("No CPU samples in this interval.")
    print("Largest self weight per symbol on one path (sampled, not wall time)")
    seen = set()
    for node in sorted(nodes, key=lambda n: cell(n, "Self Weight") or 0, reverse=True):
        if len(seen) == 6 or not cell(node, "Self Weight"):
            break
        if node["name"] in seen:
            continue
        seen.add(node["name"])
        print(" ", cell(node, "Self Weight", "formatted"), node["name"][:150])
    tracing = [n for n in nodes if "SwiftUITracingSupport" in n["name"] or "AGGraphAddTraceEvent" in n["name"]]
    if tracing:
        node = max(tracing, key=lambda n: cell(n, "Weight") or 0)
        print("Tracing is visible. Largest matching branch, inclusive:",
              cell(node, "Weight", "formatted"), node["name"][:120])
        while "parentIndex" in node:
            node = nodes[node["parentIndex"]]
            if "parentIndex" not in node or "Main Thread" in node["name"]:
                print(" ", node["name"], cell(node, "Weight", "formatted"))
                break
        print("Inspect its callers and repeat the timing without Instruments.")


def main():
    args = arguments()
    check_tools()
    if not args.trace:
        return
    trace = [str(args.trace.resolve(strict=True))]
    if args.run:
        trace.extend(["--run", args.run])
    interval = select_interval(trace, args)
    if args.regions:
        return
    if not interval:
        print("Whole run. Select an interaction before attributing cost.")
    base = ["show", *trace, "--track", "Time Profiler" if args.cpu else "SwiftUI", *interval]
    print(" ".join(base), flush=True)
    if args.out:
        args.out.mkdir(mode=0o700)
        (args.out / "selection.json").write_text(json.dumps(base, indent=2))

    def export(name, *detail):
        raw = xctrace(*base, *detail, "--format", "json")
        data = json.loads(raw)
        if args.out:
            (args.out / (name + ".json")).write_text(raw)
        return data

    if args.cpu:
        inspect_cpu(export("cpu", "--calltree", "Profile")["nodes"])
        return

    if args.view:
        rank_views(export("views", "--summary", "Summary: All Updates",
                          "--function", f"string-matching:view-name={args.view}"))
        return

    if args.seed or args.focus:
        detail = [*GRAPH, "--seed", args.seed] if args.seed else [
            *LONG, "--focus", args.focus, *GRAPH]
        detail.extend(["--depth", str(args.depth)])
        graph = export("graph", *detail)
        nodes = graph["nodes"]
        seeds = [n for n in nodes if n.get("seed")]
        if not seeds or (args.seed and not any(n["id"] == args.seed for n in seeds)):
            raise ValueError("Missing seed. Recheck the run, range, row ID or node ID.")
        print("Seed:", ", ".join(n["label"] for n in seeds))
        ids = {n["id"] for n in nodes}
        edges = sum(e["to"] in ids for n in nodes for e in n["outgoing"])
        print(f"JSON neighborhood: {len(nodes)} nodes, {edges} internal edges")
        if not edges:
            raise ValueError("No linked nodes here. Check another event or a wider range.")
        markdown = xctrace(*base, *detail, "--format", "markdown")
        if "```mermaid" not in markdown:
            raise ValueError("No Mermaid diagram in Markdown. Inspect graph.json.")
        (args.out / "graph.md").write_text(markdown)
        return

    rows = export("long-updates", *LONG)["rows"]
    print(f"Long updates: {len(rows)} (row ID, duration, view, type)")
    for row in sorted(rows, key=lambda r: cell(r, "Duration"), reverse=True)[:8]:
        print(" ", row["id"], cell(row, "Duration", "formatted"),
              cell(row, "View Name", "formatted"), cell(row, "Update Type", "formatted"))
    index = export("nodes", *GRAPH)["nodes"]
    print(f"Graph outline: {len(index)} nodes. Most outgoing connections (ID, count, label):")
    for node in sorted(index, key=lambda n: n["outgoingCount"], reverse=True)[:8]:
        print(" ", node["id"], node["outgoingCount"], node["label"][:120])
    linked = any(n["incomingCount"] or n["outgoingCount"] for n in index)
    if args.summary:
        rank_views(export("summary", "--summary", "Summary: All Updates"))
    elif not rows:
        hierarchy = export("hierarchy", "--calltree", "View Hierarchy")["nodes"]
        if not any((cell(n, "Duration") or 0) > 0 for n in hierarchy):
            raise ValueError("No SwiftUI update work in this window. Check target, interval "
                             "and launch mode. CPU and hitch data may still be useful.")
        print("View Hierarchy contains update work despite no long updates.")
    if not linked:
        raise ValueError("No causal links. Do not infer update causes from this recording.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        sys.exit(f"SwiftUI trace: {error}")
