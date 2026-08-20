#!/usr/bin/python3

import os
import sys
import unittest
from iperfer_tests import IPerferTestCases
from topology_tests import CustomTopologyTestCases

class TestResultWithPoints(unittest.TextTestResult):
    """
    A custom TestResult class implementation. This class
    allows us to hook into test successes and failures to
    keep a tab on the total points accumulated and display
    points and relevant messages. This allows us to account
    points in a way that works well with the unittest framework,
    instead of manually assigning points in specific points,
    in the test case function itself.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.points_earned = 0
        self.succeeded_count = 0

    def addSuccess(self, test):
        super().addSuccess(test)

        # On success, we fetch the points associated with
        # that test case method and add it to a running total.
        # This attribute is set using the points decorator
        # for each test that we want to grade.
        test_method = getattr(test, test._testMethodName, None)
        points = getattr(test_method, "_points", 0)
        self.points_earned += points
        self.succeeded_count += 1
        print("Test Passed {}/{} points!\n".format(points, points))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        test_method = getattr(test, test._testMethodName, None)
        points = getattr(test_method, "_points", 0)
        print("Test Failed. 0/{} points.\n".format(points))

    def addError(self, test, err):
        super().addError(test, err)
        # This method is invoked when an exception is encountered
        # in during a test. The exception may happen while executing
        # a specific test or when setting up the test class
        # itself. We handle those cases separately.
        if hasattr(test, "_testMethodName"):
            test_method = getattr(test, test._testMethodName)
            points = getattr(test_method, "_points", 0)
            print("Test raised an error. 0/{} points.\n".format(points))
        else:
            print(
                "Error raised in test class setup. Skipping all tests in this class.\n"
            )


def calculate_total_points(test_suite):
    """
    Return the total points and the total number of tests across all
    the tests in the given test suite based on the attribute set by
    the points decorator.

    Returns a 2-tuple (total_points, test_case_count)
    """
    total_points = 0
    test_case_count = 0

    for test in test_suite:
        if isinstance(test, unittest.TestSuite):
            points, count = calculate_total_points(test)
            total_points += points
            test_case_count += count
        else:
            test_method = getattr(test, test._testMethodName)
            if hasattr(test_method, "_points"):
                total_points += getattr(test_method, "_points", 0)
            test_case_count += 1

    return total_points, test_case_count


if __name__ == "__main__":
    if os.geteuid() != 0:
        print("You need to run the script as root. Exiting.")
        sys.exit(1)

    iPerferTestSuite = unittest.TestLoader().loadTestsFromTestCase(IPerferTestCases)
    CustomTopologyTestSuite = unittest.TestLoader().loadTestsFromTestCase(
        CustomTopologyTestCases
    )
    suite = unittest.TestSuite(
        [iPerferTestSuite, CustomTopologyTestSuite]
    )
    total_points, total_count = calculate_total_points(suite)

    # We use the custom result class we implemented as the result class for the
    # test runner.
    flags = {"resultclass": TestResultWithPoints, "stream": sys.stdout, "verbosity": 2}
    results = unittest.TextTestRunner(**flags).run(suite)
    result_str = "\n### Tests passed: {} out of {}".format(
        results.succeeded_count, total_count
    )
    print(result_str)
    print("\nTotal points earned: {}/{}\n".format(results.points_earned, total_points))
