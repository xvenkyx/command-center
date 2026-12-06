from command_center import __version__
from command_center.health import health


def test_package_imports():
    assert __version__


def test_health_reports_ok():
    result = health()
    assert result["status"] == "ok"
    assert result["version"] == __version__


def test_deliberately_failing():
    # Throwaway: proves a failing test blocks merge (CC-21). Never merge.
    assert 1 == 2
