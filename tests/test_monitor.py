"""
Unit tests for monitor module.

Tests performance monitoring functionality including:
- Recording requests
- Getting statistics
- Error tracking
- Slow request detection
- Resetting statistics
"""
import pytest
import time
from monitor import PerformanceMonitor


@pytest.fixture
def mon():
    """Create a fresh PerformanceMonitor instance for each test."""
    m = PerformanceMonitor()
    return m


class TestRecordRequest:
    """Test cases for record_request method."""

    def test_record_request_basic(self, mon):
        """Test basic request recording."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        stats = mon.get_stats()
        assert stats["total_requests"] == 1

    def test_record_request_multiple(self, mon):
        """Test recording multiple requests."""
        for i in range(10):
            mon.record_request("/api/sleep", "GET", 200, 0.1)
        stats = mon.get_stats()
        assert stats["total_requests"] == 10

    def test_record_request_different_paths(self, mon):
        """Test recording requests to different paths."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/diaper", "POST", 201, 0.2)
        mon.record_request("/api/sleep", "GET", 200, 0.15)
        stats = mon.get_stats()
        assert stats["total_requests"] == 3

    def test_record_request_error_status(self, mon):
        """Test recording a request with error status code."""
        mon.record_request("/api/sleep", "GET", 500, 0.1)
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        stats = mon.get_stats()
        assert stats["total_errors"] == 1

    def test_record_request_4xx_counted_as_error(self, mon):
        """Test that 4xx status codes are counted as errors."""
        mon.record_request("/api/sleep/invalid", "GET", 404, 0.05)
        mon.record_request("/api/sleep", "POST", 400, 0.01)
        stats = mon.get_stats()
        assert stats["total_errors"] == 2

    def test_record_request_updates_last_request(self, mon):
        """Test that recording updates last_request timestamp."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        stats = mon.get_stats()
        endpoints = {e["endpoint"]: e for e in stats["top_endpoints"]}
        assert "GET /api/sleep" in endpoints
        assert endpoints["GET /api/sleep"]["last_request"] is not None


class TestGetStats:
    """Test cases for get_stats method."""

    def test_get_stats_empty(self, mon):
        """Test stats with no recorded requests."""
        stats = mon.get_stats()
        assert stats["total_requests"] == 0
        assert stats["total_errors"] == 0
        assert stats["error_rate"] == "0%"

    def test_get_stats_error_rate(self, mon):
        """Test error rate calculation."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/sleep", "GET", 500, 0.1)
        stats = mon.get_stats()
        assert stats["error_rate"] == "50.00%"

    def test_get_stats_has_system_info(self, mon):
        """Test that stats include system information."""
        stats = mon.get_stats()
        assert "system_info" in stats
        assert "platform" in stats["system_info"]
        assert "python_version" in stats["system_info"]

    def test_get_stats_uptime(self, mon):
        """Test that uptime is reported."""
        stats = mon.get_stats()
        assert "uptime_seconds" in stats
        assert stats["uptime_seconds"] >= 0

    def test_get_stats_top_endpoints(self, mon):
        """Test that top endpoints are returned sorted by count."""
        for i in range(5):
            mon.record_request("/api/sleep", "GET", 200, 0.1)
        for i in range(3):
            mon.record_request("/api/diaper", "GET", 200, 0.1)
        stats = mon.get_stats()
        endpoints = stats["top_endpoints"]
        assert len(endpoints) == 2
        assert endpoints[0]["endpoint"] == "GET /api/sleep"
        assert endpoints[0]["count"] == 5

    def test_get_stats_avg_time(self, mon):
        """Test average time calculation."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/sleep", "GET", 200, 0.3)
        stats = mon.get_stats()
        endpoints = {e["endpoint"]: e for e in stats["top_endpoints"]}
        assert endpoints["GET /api/sleep"]["avg_time"] == 0.2


class TestErrorTracking:
    """Test cases for error tracking."""

    def test_error_tracking_basic(self, mon):
        """Test basic error tracking."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/sleep", "GET", 500, 0.1)
        mon.record_request("/api/sleep", "GET", 404, 0.1)
        errors = mon.get_recent_errors()
        assert len(errors) == 2

    def test_error_tracking_limit(self, mon):
        """Test error limit parameter."""
        for i in range(20):
            mon.record_request("/api/sleep", "GET", 500, 0.1)
        errors = mon.get_recent_errors(limit=5)
        assert len(errors) == 5

    def test_error_tracking_ignores_success(self, mon):
        """Test that successful requests are not in error list."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/sleep", "GET", 201, 0.1)
        errors = mon.get_recent_errors()
        assert len(errors) == 0

    def test_error_tracking_has_details(self, mon):
        """Test that error entries have required details."""
        mon.record_request("/api/sleep", "GET", 500, 0.15)
        errors = mon.get_recent_errors()
        assert len(errors) == 1
        error = errors[0]
        assert "path" in error
        assert "method" in error
        assert "status_code" in error
        assert "duration" in error
        assert "timestamp" in error
        assert error["status_code"] == 500
        assert error["path"] == "/api/sleep"


class TestSlowRequestDetection:
    """Test cases for slow request detection."""

    def test_slow_request_detected(self, mon):
        """Test that requests over 1 second are detected as slow."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/ask", "POST", 200, 1.5)  # slow
        mon.record_request("/api/diaper", "GET", 200, 0.05)
        stats = mon.get_stats()
        assert stats["slow_request_count"] == 1

    def test_slow_request_list(self, mon):
        """Test that slow request list contains correct entries."""
        mon.record_request("/api/ask", "POST", 200, 2.0)
        mon.record_request("/api/ask/stream", "GET", 200, 1.2)
        stats = mon.get_stats()
        slow = stats["recent_slow_requests"]
        assert len(slow) == 2

    def test_fast_request_not_slow(self, mon):
        """Test that fast requests are not counted as slow."""
        mon.record_request("/api/sleep", "GET", 200, 0.5)
        mon.record_request("/api/sleep", "GET", 200, 0.9)
        stats = mon.get_stats()
        assert stats["slow_request_count"] == 0

    def test_slow_request_boundary(self, mon):
        """Test boundary condition at exactly 1 second."""
        mon.record_request("/api/sleep", "GET", 200, 1.0)
        stats = mon.get_stats()
        # 1000ms exactly - should not be slow (duration > 1000)
        assert stats["slow_request_count"] == 0

    def test_slow_request_just_over(self, mon):
        """Test request just over 1 second threshold."""
        mon.record_request("/api/sleep", "GET", 200, 1.001)
        stats = mon.get_stats()
        assert stats["slow_request_count"] == 1


class TestReset:
    """Test cases for reset method."""

    def test_reset_clears_requests(self, mon):
        """Test that reset clears request counts."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.reset()
        stats = mon.get_stats()
        assert stats["total_requests"] == 0

    def test_reset_clears_errors(self, mon):
        """Test that reset clears error counts."""
        mon.record_request("/api/sleep", "GET", 500, 0.1)
        mon.reset()
        stats = mon.get_stats()
        assert stats["total_errors"] == 0
        assert stats["error_rate"] == "0%"

    def test_reset_clears_slow_requests(self, mon):
        """Test that reset clears slow request tracking."""
        mon.record_request("/api/sleep", "GET", 200, 2.0)
        mon.reset()
        stats = mon.get_stats()
        assert stats["slow_request_count"] == 0
        assert stats["recent_slow_requests"] == []

    def test_reset_clears_endpoints(self, mon):
        """Test that reset clears endpoint stats."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.record_request("/api/diaper", "GET", 200, 0.1)
        mon.reset()
        stats = mon.get_stats()
        assert len(stats["top_endpoints"]) == 0

    def test_reset_allows_new_recording(self, mon):
        """Test that recording works after reset."""
        mon.record_request("/api/sleep", "GET", 200, 0.1)
        mon.reset()
        mon.record_request("/api/diaper", "GET", 200, 0.2)
        stats = mon.get_stats()
        assert stats["total_requests"] == 1

    def test_reset_clears_error_list(self, mon):
        """Test that reset clears the error list."""
        mon.record_request("/api/sleep", "GET", 500, 0.1)
        mon.record_request("/api/sleep", "GET", 404, 0.1)
        mon.reset()
        errors = mon.get_recent_errors()
        assert len(errors) == 0
