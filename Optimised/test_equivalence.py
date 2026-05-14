# COS730 Assignment 2 - Functional Equivalence Test
# Proves optimised system produces identical outcomes to baseline
# for all input cases

from baseline import run_baseline
from optimised import run_optimised

def test_equivalence():
    test_cases = [
        "Research paper on eBPF security",
        "Quantum computing survey",
        "Machine learning in healthcare",
        "",
        None,
    ]

    print("=" * 60)
    print("FUNCTIONAL EQUIVALENCE TEST")
    print("=" * 60)

    all_passed = True

    for i, test_input in enumerate(test_cases):
        try:
            baseline_result = run_baseline(test_input)
        except Exception as e:
            baseline_result = f"error: {str(e)}"

        try:
            optimised_result = run_optimised(test_input)
        except Exception as e:
            optimised_result = f"error: {str(e)}"

        passed = baseline_result == optimised_result
        status = "PASS" if passed else "FAIL"

        if not passed:
            all_passed = False

        print(f"Test {i+1}: [{status}]")
        print(f"  Input:     {repr(test_input)}")
        print(f"  Baseline:  {baseline_result}")
        print(f"  Optimised: {optimised_result}")
        print()

    print("=" * 60)
    if all_passed:
        print("RESULT: ALL TESTS PASSED - Functional equivalence CONFIRMED")
    else:
        print("RESULT: SOME TESTS FAILED - Functional equivalence NOT confirmed")
    print("=" * 60)

if __name__ == "__main__":
    test_equivalence()
