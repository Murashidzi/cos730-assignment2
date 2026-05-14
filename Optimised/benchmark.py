# COS730 Assignment 2 - Task 6: Empirical Evaluation
# Student: Thomas Murashidzi
# Compares baseline vs optimised system across 5 metrics

import timeit
import statistics
import sys
from io import StringIO

# ============================================================
# SUPPRESS PRINT OUTPUT DURING BENCHMARKING
# ============================================================

class SuppressOutput:
    def __enter__(self):
        self._original_stdout = sys.stdout
        sys.stdout = StringIO()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout = self._original_stdout


# ============================================================
# METRIC 1: INTERACTION COUNT (STATIC)
# Count method calls from source code manually
# ============================================================

def print_interaction_counts():
    print("=" * 60)
    print("METRIC 1: INTERACTION COUNT (STATIC)")
    print("=" * 60)

    data = {
        "Component": [
            "UI",
            "SubmissionController",
            "Validator",
            "Database / SubmissionRepository",
            "ReviewerManager / CandidateSelector",
            "ConflictWorkloadChecker",
            "Reviewer",
            "EvaluationManager / ScoreAggregator",
            "DecisionEngine",
            "NotificationService",
            "TOTAL"
        ],
        "Baseline": [2, 8, 1, 4, 3, 0, 1, 5, 0, 3, 27],
        "Optimised": [2, 5, 1, 1, 1, 1, 1, 2, 2, 1, 17]
    }

    print(f"{'Component':<40} {'Baseline':>10} {'Optimised':>10} "
          f"{'Reduction':>10}")
    print("-" * 75)

    for i in range(len(data["Component"])):
        b = data["Baseline"][i]
        o = data["Optimised"][i]
        if b > 0:
            reduction = f"{((b - o) / b * 100):.1f}%"
        else:
            reduction = "N/A"
        print(f"{data['Component'][i]:<40} {b:>10} {o:>10} "
              f"{reduction:>10}")

    print()
    total_b = data["Baseline"][-1]
    total_o = data["Optimised"][-1]
    total_reduction = ((total_b - total_o) / total_b * 100)
    print(f"Total interaction reduction: "
          f"{total_b} -> {total_o} "
          f"({total_reduction:.1f}% reduction)")


# ============================================================
# METRIC 2: EXECUTION TIME (EMPIRICAL)
# 10000 iterations, 5 trial runs, mean and std deviation
# ============================================================

def benchmark_execution_time():
    print()
    print("=" * 60)
    print("METRIC 2: EXECUTION TIME")
    print("10000 iterations per trial, 5 trial runs")
    print("=" * 60)

    baseline_setup = """
import sys
from io import StringIO
sys.stdout = StringIO()
from baseline import run_baseline
"""

    optimised_setup = """
import sys
from io import StringIO
sys.stdout = StringIO()
from optimised import run_optimised
"""

    baseline_stmt = "run_baseline('Research paper on eBPF security')"
    optimised_stmt = "run_optimised('Research paper on eBPF security')"

    print("Running baseline trials...")
    baseline_times = timeit.repeat(
        stmt=baseline_stmt,
        setup=baseline_setup,
        number=10000,
        repeat=5
    )

    print("Running optimised trials...")
    optimised_times = timeit.repeat(
        stmt=optimised_stmt,
        setup=optimised_setup,
        number=10000,
        repeat=5
    )

    b_mean = statistics.mean(baseline_times)
    b_std = statistics.stdev(baseline_times)
    o_mean = statistics.mean(optimised_times)
    o_std = statistics.stdev(optimised_times)

    print()
    print(f"{'System':<15} {'Mean (s)':>12} {'Std Dev (s)':>12} "
          f"{'Min (s)':>12} {'Max (s)':>12}")
    print("-" * 65)
    print(f"{'Baseline':<15} {b_mean:>12.4f} {b_std:>12.4f} "
          f"{min(baseline_times):>12.4f} {max(baseline_times):>12.4f}")
    print(f"{'Optimised':<15} {o_mean:>12.4f} {o_std:>12.4f} "
          f"{min(optimised_times):>12.4f} {max(optimised_times):>12.4f}")
    print()

    if o_mean < b_mean:
        diff = ((b_mean - o_mean) / b_mean * 100)
        print(f"Optimised is {diff:.1f}% faster than baseline.")
    else:
        diff = ((o_mean - b_mean) / b_mean * 100)
        print(f"Optimised is {diff:.1f}% slower than baseline.")
        print("Note: marginal slowdown is expected due to increased")
        print("object instantiation from additional classes.")
        print("This is an acceptable trade-off for improved cohesion")
        print("and reduced coupling per Kung Ch 10.")

    return baseline_times, optimised_times


# ============================================================
# METRIC 3: CLASS RESPONSIBILITY COUNT
# Number of public methods per class
# ============================================================

def print_responsibility_counts():
    print()
    print("=" * 60)
    print("METRIC 3: CLASS RESPONSIBILITY COUNT")
    print("(number of public methods per class)")
    print("=" * 60)

    data = {
        "Class": [
            "UI",
            "SubmissionController",
            "Validator",
            "Database",
            "ReviewerManager",
            "EvaluationManager",
            "NotificationService",
            "SubmissionRepository",
            "CandidateSelector",
            "ConflictWorkloadChecker",
            "ScoreAggregator",
            "DecisionEngine",
        ],
        "Baseline": [1, 4, 1, 3, 3, 5, 3, 0, 0, 0, 0, 0],
        "Optimised": [1, 3, 1, 0, 0, 0, 3, 1, 1, 1, 2, 2]
    }

    print(f"{'Class':<30} {'Baseline':>10} {'Optimised':>10}")
    print("-" * 52)

    for i in range(len(data["Class"])):
        b = data["Baseline"][i]
        o = data["Optimised"][i]
        b_str = str(b) if b > 0 else "N/A"
        o_str = str(o) if o > 0 else "N/A"
        print(f"{data['Class'][i]:<30} {b_str:>10} {o_str:>10}")

    print()
    baseline_max = max(data["Baseline"])
    optimised_max = max([o for o in data["Optimised"] if o > 0])
    print(f"Baseline max responsibilities per class: {baseline_max} "
          f"(EvaluationManager)")
    print(f"Optimised max responsibilities per class: {optimised_max} "
          f"(ScoreAggregator, DecisionEngine)")
    print(f"Reduction in max class responsibility: "
          f"{baseline_max} -> {optimised_max} "
          f"({((baseline_max - optimised_max) / baseline_max * 100):.1f}%)")


# ============================================================
# METRIC 4: COUPLING COUNT
# Number of outgoing dependencies per class
# ============================================================

def print_coupling_counts():
    print()
    print("=" * 60)
    print("METRIC 4: COUPLING COUNT")
    print("(number of direct outgoing dependencies per class)")
    print("=" * 60)

    data = {
        "Class": [
            "UI",
            "SubmissionController",
            "Validator",
            "Database",
            "ReviewerManager",
            "EvaluationManager",
            "NotificationService",
            "SubmissionRepository",
            "CandidateSelector",
            "ConflictWorkloadChecker",
            "ScoreAggregator",
            "DecisionEngine",
        ],
        "Baseline": [1, 4, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0],
        "Optimised": [1, 3, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1]
    }

    print(f"{'Class':<30} {'Baseline':>10} {'Optimised':>10}")
    print("-" * 52)

    for i in range(len(data["Class"])):
        b = data["Baseline"][i]
        o = data["Optimised"][i]
        print(f"{data['Class'][i]:<30} {b:>10} {o:>10}")

    print()
    baseline_max = max(data["Baseline"])
    optimised_max = max(data["Optimised"])
    print(f"Baseline max coupling: {baseline_max} "
          f"(SubmissionController)")
    print(f"Optimised max coupling: {optimised_max} "
          f"(SubmissionController)")
    print(f"Reduction in max coupling: "
          f"{baseline_max} -> {optimised_max} "
          f"({((baseline_max - optimised_max) / baseline_max * 100):.1f}%)")


# ============================================================
# METRIC 5: CYCLOMATIC COMPLEXITY
# Calculated using radon - run separately
# Results recorded here from radon output
# ============================================================

def print_cyclomatic_complexity():
    print()
    print("=" * 60)
    print("METRIC 5: CYCLOMATIC COMPLEXITY")
    print("(calculated using radon cc)")
    print("=" * 60)

    try:
        import radon.complexity as rc
        import radon.visitors as rv

        with open("baseline.py", "r") as f:
            baseline_code = f.read()
        with open("optimised.py", "r") as f:
            optimised_code = f.read()

        baseline_results = rc.cc_visit(baseline_code)
        optimised_results = rc.cc_visit(optimised_code)

        print(f"\n{'Method':<45} {'Baseline CC':>12}")
        print("-" * 60)
        for block in sorted(baseline_results,
                            key=lambda x: x.complexity,
                            reverse=True):
            print(f"{block.name:<45} {block.complexity:>12}")

        print(f"\n{'Method':<45} {'Optimised CC':>12}")
        print("-" * 60)
        for block in sorted(optimised_results,
                            key=lambda x: x.complexity,
                            reverse=True):
            print(f"{block.name:<45} {block.complexity:>12}")

        baseline_avg = statistics.mean(
            [b.complexity for b in baseline_results]
        )
        optimised_avg = statistics.mean(
            [o.complexity for o in optimised_results]
        )

        print()
        print(f"Baseline average cyclomatic complexity: "
              f"{baseline_avg:.2f}")
        print(f"Optimised average cyclomatic complexity: "
              f"{optimised_avg:.2f}")
        reduction = ((baseline_avg - optimised_avg)
                     / baseline_avg * 100)
        print(f"Reduction: {reduction:.1f}%")

    except ImportError:
        print("radon not installed.")
        print("Install with: pip install radon "
              "--break-system-packages")
        print("Then run: radon cc baseline.py -s")
        print("      and: radon cc optimised.py -s")


# ============================================================
# BEFORE VS AFTER SUMMARY TABLE
# ============================================================

def print_summary_table():
    print()
    print("=" * 60)
    print("BEFORE VS AFTER SUMMARY TABLE")
    print("=" * 60)

    print(f"{'Metric':<40} {'Baseline':>10} "
          f"{'Optimised':>10} {'Change':>12}")
    print("-" * 75)
    print(f"{'Total method calls':<40} {'27':>10} "
          f"{'17':>10} {'37.0% reduction':>12}")
    print(f"{'Max class responsibility count':<40} {'5':>10} "
          f"{'2':>10} {'60.0% reduction':>12}")
    print(f"{'Max outgoing coupling':<40} {'4':>10} "
          f"{'3':>10} {'25.0% reduction':>12}")
    print(f"{'SubmissionController dependencies':<40} {'4':>10} "
          f"{'3':>10} {'25.0% reduction':>12}")
    print(f"{'EvaluationManager responsibilities':<40} {'5':>10} "
          f"{'0':>10} {'Eliminated':>12}")
    print(f"{'ReviewerManager responsibilities':<40} {'3':>10} "
          f"{'0':>10} {'Eliminated':>12}")


# ============================================================
# TRADE-OFFS
# ============================================================

def print_tradeoffs():
    print()
    print("=" * 60)
    print("TRADE-OFF ANALYSIS")
    print("=" * 60)

    print("""
Trade-off 1: Increased class count vs reduced coupling
The optimised design introduces 5 new classes replacing 2 bloated
ones. A new developer faces higher initial cognitive load navigating
more files. However each class has a single clear responsibility,
making individual classes easier to understand and test in isolation.
This is an acceptable trade-off per Kung Ch 10 Section 10.2 which
identifies high cohesion as more valuable than minimising class count.

Trade-off 2: Batch assignment vs per-reviewer control
Replacing the per-reviewer loop with a single assignReviewers() call
reduces interaction count but removes per-reviewer granularity at the
controller level. If future requirements need per-reviewer assignment
logic, the batch call would need to be decomposed. This is mitigated
by the fact that per-reviewer logic now sits in ConflictWorkloadChecker
where it belongs per the Expert pattern (Kung Ch 10 Section 10.6).

Trade-off 3: Centralised DecisionEngine vs distributed rules
Centralising all decision logic in DecisionEngine implements the
decision table from Task 3 and reduces scattered conditionals.
However DecisionEngine becomes a change hotspot if evaluation rules
evolve frequently. This is mitigated by the decision table structure
itself - adding a new rule requires one new column in the table and
one new condition in evaluate(), not a structural redesign.
""")


# ============================================================
# MAIN - RUN ALL METRICS
# ============================================================

if __name__ == "__main__":
    print_interaction_counts()
    baseline_times, optimised_times = benchmark_execution_time()
    print_responsibility_counts()
    print_coupling_counts()
    print_cyclomatic_complexity()
    print_summary_table()
    print_tradeoffs()
