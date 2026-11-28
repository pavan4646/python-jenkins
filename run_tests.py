"""
Jenkins Test Runner with JUnit XML Output (run_tests.py)
--------------------------------------------------------
Runs unittest discovery and writes a standard JUnit XML report
(test-results.xml) with zero external dependencies.
"""

import sys
import time
import unittest
import xml.etree.ElementTree as ET


class RecordingTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []
        self._start_time = 0.0

    def startTest(self, test):
        super().startTest(test)
        self._start_time = time.perf_counter()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append((test, "passed", time.perf_counter() - self._start_time, ""))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append((test, "failure", time.perf_counter() - self._start_time, self._exc_info_to_string(err, test)))

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append((test, "error", time.perf_counter() - self._start_time, self._exc_info_to_string(err, test)))


def write_junit_xml(result: RecordingTestResult, output_path: str, total_time: float) -> None:
    suite = ET.Element(
        "testsuite",
        {
            "name": "python-jenkins-tests",
            "tests": str(result.testsRun),
            "failures": str(len(result.failures)),
            "errors": str(len(result.errors)),
            "time": f"{total_time:.3f}",
        },
    )
    for test, status, elapsed, message in result.records:
        tc = ET.SubElement(
            suite,
            "testcase",
            {
                "classname": test.__class__.__name__,
                "name": test._testMethodName,
                "time": f"{elapsed:.3f}",
            },
        )
        if status in ("failure", "error"):
            node = ET.SubElement(tc, status, {"message": f"Test {status}"})
            node.text = message

    ET.ElementTree(suite).write(output_path, encoding="utf-8", xml_declaration=True)


def main() -> int:
    suite = unittest.defaultTestLoader.discover(".", pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2, resultclass=RecordingTestResult)
    t0 = time.perf_counter()
    result = runner.run(suite)
    total_time = time.perf_counter() - t0
    write_junit_xml(result, "test-results.xml", total_time)
    print(f"[JUNIT] Wrote test-results.xml ({result.testsRun} tests in {total_time:.3f}s)")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
