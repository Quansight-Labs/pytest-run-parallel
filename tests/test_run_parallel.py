import os

import pytest

try:
    import hypothesis
except ImportError:
    hypothesis = None


def test_default_threads(pytester):
    """Make sure that pytest accepts our fixture."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        @pytest.fixture(scope='session')
        def counter():
            return Counter()

        @pytest.mark.order(1)
        def test_thread_increase(counter):
            counter.increase()

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        def test_check_thread_count(counter):
            assert counter._count == 10
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_marker(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        @pytest.fixture(scope='session')
        def counter():
            return Counter()

        @pytest.fixture(scope='session')
        def counter2():
            return Counter()

        @pytest.mark.order(1)
        def test_thread_increase(counter):
            counter.increase()

        @pytest.mark.order(1)
        @pytest.mark.parallel_threads(5)
        def test_thread_increase_five(counter2):
            counter2.increase()

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        def test_check_thread_count(counter):
            assert counter._count == 10

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        def test_check_thread_count2(counter2):
            assert counter2._count == 5
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
            "*::test_check_thread_count2 PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_unittest_compat(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        import unittest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        class TestExample(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                cls.counter = Counter()
                cls.counter2 = Counter()

            @pytest.mark.order(1)
            def test_example_1(self):
                self.counter.increase()

            @pytest.mark.order(1)
            @pytest.mark.parallel_threads(5)
            def test_example_2(self):
                self.counter2.increase()

            @pytest.mark.order(2)
            @pytest.mark.parallel_threads(1)
            def test_check_thread_count(self):
                assert self.counter._count == 10

            @pytest.mark.order(2)
            @pytest.mark.parallel_threads(1)
            def test_check_thread_count2(self):
                assert self.counter2._count == 5
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
            "*::test_check_thread_count2 PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_help_message(pytester):
    result = pytester.runpytest(
        "--help",
    )
    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "run-parallel:",
            "  --parallel-threads=PARALLEL_THREADS",
            "  --iterations=ITERATIONS",
        ]
    )


def test_skip(pytester):
    """Make sure that pytest accepts our fixture."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_skipped():
            pytest.skip('Skip propagation')
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_skipped SKIPPED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_fail(pytester):
    """Make sure that pytest accepts our fixture."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_fail():
            pytest.fail()
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_should_fail PARALLEL FAILED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret != 0


def test_exception(pytester):
    """Make sure that pytest accepts our fixture."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_fail():
            raise ValueError('Should raise')
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_should_fail PARALLEL FAILED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret != 0


def test_num_parallel_threads_fixture(pytester):
    """Test that the num_parallel_threads fixture works as expected."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_yield_global_threads(num_parallel_threads):
            assert num_parallel_threads == 10

        @pytest.mark.parallel_threads(2)
        def test_should_yield_marker_threads(num_parallel_threads):
            assert num_parallel_threads == 2

        @pytest.mark.parallel_threads(1)
        def test_single_threaded(num_parallel_threads):
            assert num_parallel_threads == 1
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_should_yield_global_threads PARALLEL PASSED*",
            "*::test_should_yield_marker_threads PARALLEL PASSED*",
            "*::test_single_threaded PASSED*",
            "*::test_single_threaded was not run in parallel:*",
        ]
    )

    # The detailed report is also produced via the environment variable alone,
    # without raising pytest's verbosity.
    orig = os.environ.get("PYTEST_RUN_PARALLEL_VERBOSE", "0")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = "1"

    result = pytester.runpytest("--parallel-threads=10")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = orig

    result.stdout.fnmatch_lines(
        ["*pytest-run-parallel report*", "*::test_single_threaded*"],
        consecutive=True,
    )


def test_parallel_threads_limit_fixture(pytester):
    """Test that the num_parallel_threads fixture works as expected."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_yield_global_threads(num_parallel_threads):
            assert num_parallel_threads == 10

        @pytest.mark.parallel_threads_limit(20)
        def test_unaffected_by_thread_limit(num_parallel_threads):
            assert num_parallel_threads == 10

        @pytest.mark.parallel_threads_limit(5)
        def test_less_than_thread_limit(num_parallel_threads):
            assert num_parallel_threads == 5

        @pytest.mark.parallel_threads_limit(1)
        def test_single_threaded(num_parallel_threads):
            assert num_parallel_threads == 1
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_unaffected_by_thread_limit PARALLEL PASSED*",
            "*::test_less_than_thread_limit PARALLEL PASSED*",
            "*::test_single_threaded PASSED*",
            "*::test_single_threaded was not run in parallel:*",
        ]
    )

    # The detailed report is also produced via the environment variable alone,
    # without raising pytest's verbosity.
    orig = os.environ.get("PYTEST_RUN_PARALLEL_VERBOSE", "0")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = "1"

    result = pytester.runpytest("--parallel-threads=10")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = orig

    result.stdout.fnmatch_lines(
        ["*pytest-run-parallel report*", "*::test_single_threaded*"],
        consecutive=True,
    )


def test_parallel_threads_limit_one_thread(pytester):
    """Test that the num_parallel_threads fixture works as expected."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_yield_global_threads(num_parallel_threads):
            assert num_parallel_threads == 1

        @pytest.mark.parallel_threads_limit(5)
        def test_marker_threads_five(num_parallel_threads):
            assert num_parallel_threads == 1

        @pytest.mark.parallel_threads_limit(2)
        def test_marker_threads_two(num_parallel_threads):
            assert num_parallel_threads == 1

        @pytest.mark.parallel_threads_limit(1)
        def test_marker_threads_one(num_parallel_threads):
            assert num_parallel_threads == 1
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("-v")
    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_marker_threads_five PASSED*[[]???%[]]",
            "*::test_marker_threads_two PASSED*[[]???%[]]",
            "*::test_marker_threads_one PASSED*[[]thread-unsafe[]]*",
        ]
    )


def test_iterations_marker_one_thread(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        @pytest.fixture(scope='session')
        def counter():
            return Counter()

        @pytest.mark.order(1)
        @pytest.mark.parallel_threads(1)
        @pytest.mark.iterations(10)
        def test_thread_increase(counter):
            counter.increase()

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        @pytest.mark.iterations(1)
        def test_check_thread_count(counter):
            assert counter._count == 10
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_iterations_config_one_thread(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        @pytest.fixture(scope='session')
        def counter():
            return Counter()

        @pytest.mark.order(1)
        @pytest.mark.parallel_threads(1)
        def test_thread_increase(counter):
            counter.increase()

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        @pytest.mark.iterations(1)
        def test_check_thread_count(counter):
            assert counter._count == 10
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--iterations=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_multiple_iterations_multiple_threads(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        class Counter:
            def __init__(self):
                self._count = 0
                self._lock = Lock()

            def increase(self):
                with self._lock:
                    self._count += 1

        @pytest.fixture(scope='session')
        def counter():
            return Counter()

        @pytest.mark.order(1)
        @pytest.mark.parallel_threads(10)
        @pytest.mark.iterations(10)
        def test_thread_increase(counter):
            counter.increase()

        @pytest.mark.order(2)
        @pytest.mark.parallel_threads(1)
        @pytest.mark.iterations(1)
        def test_check_thread_count(counter):
            assert counter._count == 10 * 10
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_check_thread_count PASSED*",
        ]
    )

    # make sure that we get a '0' exit code for the testsuite
    assert result.ret == 0


def test_num_iterations_fixture(pytester):
    """Test that the num_iterations fixture works as expected."""

    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        def test_should_yield_global_threads(num_iterations):
            assert num_iterations == 10

        @pytest.mark.iterations(2)
        def test_should_yield_marker_threads(num_iterations):
            assert num_iterations == 2
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--iterations=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_should_yield_global_threads PASSED*",
            "*::test_should_yield_marker_threads PASSED*",
        ]
    )


def test_skipif_marker_works(pytester):
    # create a temporary pytest test module
    pytester.makepyfile("""
        import pytest

        VAR = 1

        @pytest.mark.skipif('VAR == 1', reason='VAR is 1')
        def test_should_skip():
            pass
    """)

    # run pytest with the following cmd args
    result = pytester.runpytest("--parallel-threads=10", "-v")

    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "*::test_should_skip SKIPPED*",
        ]
    )


def test_incompatible_test_item_no_obj_item(pytester):
    """Doctests and other doctest-like custom pytest.Item subclasses are incompatible
    without an obj attribute on the Item. This shouldn't crash pytest-run-parallel
    and the test should only run on one thread"""
    pytester.makeconftest("""
    import inspect
    import pytest

    class CustomItem(pytest.Item):
        def __init__(self, name, parent=None, config=None, session=None, nodeid=None, function=None, **kwargs):
            super().__init__(name, parent, config, session, nodeid, **kwargs)
            self.function = function

        def runtest(self):
            self.function()

    @pytest.hookimpl(wrapper=True, trylast=True)
    def pytest_pycollect_makeitem(collector, name: str, obj: object):
        result = yield
        if not inspect.isfunction(obj):
            return result
        return CustomItem.from_parent(name=name, parent=collector, function=obj)
    """)

    pytester.makepyfile("""
    import pytest

    def test_incompatible_item():
        assert True
    """)
    result = pytester.runpytest("--parallel-threads=10", "-v", "-W", "default")
    result.stdout.fnmatch_lines(
        [
            "*::test_incompatible_item PASSED*",
        ]
    )
    assert result.parseoutcomes()["warnings"] == 1


def test_incompatible_test_item_obj_is_none(pytester):
    """Doctests and other doctest-like custom pytest.Item subclasses are incompatible
    if the obj attribute is None. This shouldn't crash pytest-run-parallel
    and the test should only run on one thread"""
    pytester.makeconftest("""
    import inspect
    import pytest

    class CustomItem(pytest.Item):
        def __init__(self, name, parent=None, config=None, session=None, nodeid=None, function=None, **kwargs):
            super().__init__(name, parent, config, session, nodeid, **kwargs)
            self.function = function
            self.obj = None

        def runtest(self):
            self.function()

    @pytest.hookimpl(wrapper=True, trylast=True)
    def pytest_pycollect_makeitem(collector, name: str, obj: object):
        result = yield
        if not inspect.isfunction(obj):
            return result
        return CustomItem.from_parent(name=name, parent=collector, function=obj)
    """)

    pytester.makepyfile("""
    import pytest

    def test_incompatible_item():
        assert True
    """)
    result = pytester.runpytest("--parallel-threads=10", "-v", "-W", "default")
    result.stdout.fnmatch_lines(
        [
            "*::test_incompatible_item PASSED*",
        ]
    )
    assert result.parseoutcomes()["warnings"] == 1
    result.stdout.fnmatch_lines(["*Encountered pytest item * with no 'obj' attribute*"])


def test_known_incompatible_test_item_doesnt_warn(pytester):
    """If the Item has a _parallel_custom_item attribute, pytest-run-parallel
    shouldn't warn about the incompatibility"""
    pytester.makeconftest("""
    import inspect
    import pytest

    class CustomItem(pytest.Item):
        def __init__(self, name, parent=None, config=None, session=None, nodeid=None, function=None, **kwargs):
            super().__init__(name, parent, config, session, nodeid, **kwargs)
            self.function = function
            self._parallel_custom_item = True

        def runtest(self):
            self.function()

    @pytest.hookimpl(wrapper=True, trylast=True)
    def pytest_pycollect_makeitem(collector, name: str, obj: object):
        result = yield
        if not inspect.isfunction(obj):
            return result
        return CustomItem.from_parent(name=name, parent=collector, function=obj)
    """)

    pytester.makepyfile("""
    import pytest

    def test_incompatible_item():
        assert True
    """)
    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(
        [
            "*::test_incompatible_item PASSED*",
        ]
    )
    result.stderr.no_fnmatch_line(
        "*Encountered pytest item with type <class 'conftest.CustomItem'> "
        "with no 'obj'*"
    )
    assert "warnings" not in result.parseoutcomes().keys()


def test_all_tests_in_parallel(pytester):
    pytester.makepyfile("""
    def test_parallel_1(num_parallel_threads):
        assert num_parallel_threads == 10

    def test_parallel_2(num_parallel_threads):
        assert num_parallel_threads == 10
    """)

    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(
        [
            "*All tests were run in parallel! 🎉*",
        ]
    )

    # re-run with PYTEST_RUN_PARALLEL_VERBOSE=1
    orig = os.environ.get("PYTEST_RUN_PARALLEL_VERBOSE", "0")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = "1"
    result = pytester.runpytest("--parallel-threads=10", "-v")
    os.environ["PYTEST_RUN_PARALLEL_VERBOSE"] = orig

    result.stdout.fnmatch_lines(
        [
            "*All tests were run in parallel! 🎉*",
        ]
    )


def test_report_visibility_respects_verbosity(pytester):
    pytester.makepyfile("""
    import pytest

    def test_parallel(num_parallel_threads):
        assert num_parallel_threads == 10

    @pytest.mark.parallel_threads(1)
    def test_single_threaded(num_parallel_threads):
        assert num_parallel_threads == 1
    """)

    # At the default verbosity the report shows the condensed summary that
    # points users at -v (or the environment variable) for the full listing.
    result = pytester.runpytest("--parallel-threads=10")
    result.stdout.fnmatch_lines(
        [
            "*pytest-run-parallel report*",
            "*1 test was not run in parallel because of use of "
            "thread-unsafe functionality*",
        ]
    )
    result.stdout.no_fnmatch_line("*::test_single_threaded was not run in parallel*")

    # With -v the report lists each test instead of the condensed summary.
    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(
        [
            "*pytest-run-parallel report*",
            "*::test_single_threaded was not run in parallel:*",
        ],
        consecutive=True,
    )
    result.stdout.no_fnmatch_line("*because of use of thread-unsafe functionality*")

    # In quiet mode (-q) the report is suppressed entirely.
    result = pytester.runpytest("--parallel-threads=10", "-q")
    result.stdout.no_fnmatch_line("*pytest-run-parallel report*")


def test_doctests_marked_thread_unsafe(pytester):
    pytester.makepyfile("""
    def test_parallel(num_parallel_threads):
        assert num_parallel_threads == 10
    """)

    pytester.makefile(
        ".txt",
        """
    hello this is a doctest
    >>> x = 3
    >>> x
    3
    >>> num_parallel_threads = getfixture("num_parallel_threads")
    >>> num_parallel_threads
    1
    """,
    )

    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(
        [
            "*::test_parallel PARALLEL PASSED*",
            "*::test_doctests_marked_thread_unsafe.txt PASSED*",
        ]
    )


@pytest.mark.skipif(hypothesis is None, reason="hypothesis needs to be installed")
def test_runs_hypothesis_in_parallel(pytester):
    pytester.makepyfile("""
    from hypothesis import given, strategies as st, settings, HealthCheck

    @given(a=st.none())
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_uses_hypothesis(a, num_parallel_threads):
        assert num_parallel_threads == 10
    """)
    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(
        [
            "*::test_uses_hypothesis PARALLEL PASSED*",
        ]
    )


def test_fail_warning_gil_enabled_during_execution(pytester):
    test_name = "test_fail_warning_gil_enabled_during_execution"
    pytester.makepyfile(f"""
    import warnings

    def {test_name}():
        warnings.warn(
            "The global interpreter lock (GIL) has been enabled to load module 'module'",
            RuntimeWarning
        )
    """)
    result = pytester.runpytest("-v", "-W", "default")
    assert result.ret == 0
    result.parseoutcomes()["warnings"] == 1

    result = pytester.runpytest("-v", "--parallel-threads=2", "-W", "default")
    assert result.ret == 1
    result.stdout.fnmatch_lines(
        [
            f"*GIL was dynamically re-enabled during test execution of '{test_name}.py::{test_name}' to load module 'module'*"
        ]
    )


def test_fail_warning_gil_enabled_during_collection(pytester):
    test_name = "test_fail_warning_gil_enabled_during_collection"
    pytester.makepyfile(f"""
    import warnings
    warnings.warn(
        "The global interpreter lock (GIL) has been enabled to load module 'module'",
        RuntimeWarning
    )

    def {test_name}():
        assert True
    """)
    result = pytester.runpytest("-v", "-W", "default", "--parallel-threads=2")
    assert result.ret == 1
    result.stdout.fnmatch_lines(
        [
            "*GIL was dynamically re-enabled during test collection to load module 'module'*"
        ]
    )


def test_warning_gil_enabled_ignore_option(pytester):
    pytester.makepyfile("""
    import warnings
    warnings.warn(
        "The global interpreter lock (GIL) has been enabled to load module 'module'",
        RuntimeWarning
    )

    def test_warning_gil_enabled_ignore_option():
        assert True
    """)
    result = pytester.runpytest(
        "-v", "--ignore-gil-enabled", "-W", "default", "--parallel-threads=2"
    )
    assert result.ret == 0


def test_runs_with_xdist(pytester):
    pytester.makepyfile("""
    def test_parallel1(num_parallel_threads):
        assert num_parallel_threads == 10

    def test_parallel2(num_parallel_threads):
        assert num_parallel_threads == 10
    """)
    result = pytester.runpytest("--parallel-threads=10", "-n", "2", "-v")
    result.stdout.fnmatch_lines(["*test_parallel1*"])
    result.stdout.fnmatch_lines(["*test_parallel2*"])
    result.stdout.fnmatch_lines(["*All tests were run in parallel!*"])
    assert result.ret == 0


def test_forever_with_xdist_errors(pytester):
    pytester.makepyfile("""
    def test_example():
        assert True
    """)
    result = pytester.runpytest("--forever", "-n", "2")
    assert result.ret != 0
    result.stderr.fnmatch_lines(
        [
            "*--forever from pytest-run-parallel is incompatible with `-n 2` from pytest-xdist*"
        ]
    )


def test_parallel_threads_deprecation(pytester):
    pytester.makepyfile("""
    import pytest

    @pytest.mark.parallel_threads(1)
    def test_parallel_threads_one():
        assert True

    @pytest.mark.parallel_threads(2)
    def test_parallel_threads_two():
        assert True
    """)

    result = pytester.runpytest("-v")
    assert result.ret == 0
    result.stdout.fnmatch_lines(
        [
            "*::test_parallel_threads_one PASSED*",
            "*::test_parallel_threads_two PARALLEL PASSED*",
            "*pytest_run_parallel/plugin.py:*DeprecationWarning: Using the parallel_threads marker*",
        ]
    )


def test_force_parallel_threads_marker(pytester):
    pytester.makepyfile("""
        import pytest

        def test_default_threads(num_parallel_threads):
            assert num_parallel_threads == 1

        @pytest.mark.force_parallel_threads(4)
        def test_forced_four(num_parallel_threads):
            assert num_parallel_threads == 4

        @pytest.mark.force_parallel_threads(1)
        def test_forced_one(num_parallel_threads):
            assert num_parallel_threads == 1
    """)

    result = pytester.runpytest("-v")
    assert result.ret == 0
    result.stdout.fnmatch_lines(
        [
            "*::test_default_threads PASSED*",
            "*::test_forced_four PARALLEL PASSED*",
            "*::test_forced_one PASSED*",
        ]
    )


def test_force_parallel_threads_overrides_cli(pytester):
    pytester.makepyfile("""
        import pytest

        def test_uses_cli(num_parallel_threads):
            assert num_parallel_threads == 10

        @pytest.mark.force_parallel_threads(3)
        def test_forced_overrides_cli(num_parallel_threads):
            assert num_parallel_threads == 3
    """)

    result = pytester.runpytest("--parallel-threads=10", "-v")
    assert result.ret == 0
    result.stdout.fnmatch_lines(
        [
            "*::test_uses_cli PARALLEL PASSED*",
            "*::test_forced_overrides_cli PARALLEL PASSED*",
        ]
    )


def test_force_parallel_threads_overrides_limit(pytester):
    pytester.makepyfile("""
        import pytest

        @pytest.mark.force_parallel_threads(5)
        @pytest.mark.parallel_threads_limit(2)
        def test_force_beats_limit(num_parallel_threads):
            assert num_parallel_threads == 5
    """)

    result = pytester.runpytest("--parallel-threads=10", "-v")
    assert result.ret == 0
    result.stdout.fnmatch_lines(
        [
            "*::test_force_beats_limit PARALLEL PASSED*",
        ]
    )


def test_force_parallel_threads_no_deprecation_warning(pytester):
    pytester.makepyfile("""
        import pytest

        @pytest.mark.force_parallel_threads(3)
        def test_no_warning():
            assert True
    """)

    result = pytester.runpytest("-v", "-W", "error::DeprecationWarning")
    assert result.ret == 0
    result.stdout.fnmatch_lines(
        [
            "*::test_no_warning PARALLEL PASSED*",
        ]
    )


def test_forever_without_selected_tests(pytester):
    pytester.makepyfile("")
    result = pytester.runpytest("--forever", "-v")
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(
        [
            "*Test collection found zero tests when passing --forever. Are you sure you searched for the correct tests?*"
        ]
    )


def test_xpass_not_treated_as_pass(pytester):
    pytester.makepyfile("""
    import pytest

    @pytest.mark.xfail
    def test_xpass():
        assert True
    """)
    result = pytester.runpytest("--parallel-threads=10", "-v")
    result.stdout.fnmatch_lines(["*xpassed in*"])


def test_thread_unsafe_with_iterations_cli(pytester):
    pytester.makepyfile("""
        import pytest
        from threading import Lock

        counts = {"unsafe": 0, "detected": 0, "explicit": 0, "safe": 0}
        lock = Lock()

        @pytest.mark.order(1)
        @pytest.mark.thread_unsafe
        def test_marked_thread_unsafe(num_parallel_threads, num_iterations):
            assert num_parallel_threads == 1
            assert num_iterations == 1
            counts["unsafe"] += 1

        @pytest.mark.order(2)
        def test_detected_thread_unsafe(monkeypatch, num_parallel_threads, num_iterations):
            assert num_parallel_threads == 1
            assert num_iterations == 1
            counts["detected"] += 1

        @pytest.mark.order(3)
        @pytest.mark.thread_unsafe
        @pytest.mark.iterations(2)
        def test_marked_thread_unsafe_explicit_iterations(
            num_parallel_threads, num_iterations
        ):
            assert num_parallel_threads == 1
            assert num_iterations == 2
            counts["explicit"] += 1

        @pytest.mark.order(4)
        def test_thread_safe():
            with lock:
                counts["safe"] += 1

        @pytest.mark.order(5)
        @pytest.mark.thread_unsafe
        def test_check_counts():
            assert counts["unsafe"] == 1
            assert counts["detected"] == 1
            assert counts["explicit"] == 2
            assert counts["safe"] == 4 * 3
    """)

    result = pytester.runpytest("--parallel-threads=4", "--iterations=3", "-v")
    assert result.ret == 0


def test_thread_unsafe_with_iterations_only_cli(pytester):
    pytester.makepyfile("""
        import pytest

        counts = {"unsafe": 0}

        @pytest.mark.order(1)
        @pytest.mark.thread_unsafe
        def test_marked_thread_unsafe(num_iterations):
            assert num_iterations == 1
            counts["unsafe"] += 1

        @pytest.mark.order(2)
        @pytest.mark.thread_unsafe
        def test_check_counts():
            assert counts["unsafe"] == 1
    """)

    result = pytester.runpytest("--iterations=3", "-v")
    assert result.ret == 0
