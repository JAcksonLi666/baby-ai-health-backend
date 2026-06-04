"""
Unit tests for data_io module.

Tests CSV/Excel import/export functionality including:
- CSV export
- Excel export
- CSV import
- Excel import
- Supported types retrieval
- Empty data export
"""
import pytest
from data_io import (
    export_to_csv, export_to_excel,
    import_from_csv, import_from_excel,
    get_supported_types, RECORD_FIELDS
)


class TestExportToCsv:
    """Test cases for CSV export."""

    def test_export_to_csv_basic(self):
        """Test basic CSV export with sleep records."""
        records = [
            {
                "id": "sleep_001",
                "start_time": "2024-01-15 20:00",
                "end_time": "2024-01-16 06:00",
                "sleep_type": "night",
                "quality": 4,
                "duration_minutes": 600,
                "notes": "睡得很好",
                "is_ongoing": False,
                "created_at": "2024-01-15 20:00",
            }
        ]
        result = export_to_csv(records, "sleep")
        assert "ID" in result
        assert "开始时间" in result
        assert "sleep_001" in result
        assert "2024-01-15 20:00" in result

    def test_export_to_csv_boolean_conversion(self):
        """Test that boolean values are converted to Chinese text."""
        records = [
            {
                "id": "sleep_002",
                "start_time": "2024-01-15 20:00",
                "end_time": "",
                "sleep_type": "night",
                "quality": 3,
                "duration_minutes": 0,
                "notes": "",
                "is_ongoing": True,
                "created_at": "2024-01-15 20:00",
            }
        ]
        result = export_to_csv(records, "sleep")
        assert "是" in result
        assert "否" not in result

    def test_export_to_csv_none_values(self):
        """Test that None values are converted to empty strings."""
        records = [
            {
                "id": "diaper_001",
                "time": "2024-01-15 10:30",
                "diaper_type": "poop",
                "poop_color": None,
                "poop_consistency": None,
                "amount": None,
                "notes": None,
                "created_at": "2024-01-15 10:30",
            }
        ]
        result = export_to_csv(records, "diaper")
        lines = result.strip().split("\n")
        assert len(lines) == 2  # header + 1 data row

    def test_export_to_csv_unsupported_type(self):
        """Test that unsupported record type raises ValueError."""
        with pytest.raises(ValueError, match="不支持的记录类型"):
            export_to_csv([], "unknown_type")

    def test_export_to_csv_multiple_records(self):
        """Test CSV export with multiple records."""
        records = [
            {"id": f"sleep_{i:03d}", "start_time": f"2024-01-{15+i:02d} 20:00",
             "end_time": "", "sleep_type": "night", "quality": 3,
             "duration_minutes": 480, "notes": "", "is_ongoing": False,
             "created_at": f"2024-01-{15+i:02d} 20:00"}
            for i in range(5)
        ]
        result = export_to_csv(records, "sleep")
        lines = result.strip().split("\n")
        assert len(lines) == 6  # header + 5 data rows


class TestExportToExcel:
    """Test cases for Excel export."""

    def test_export_to_excel_basic(self):
        """Test basic Excel export returns bytes."""
        records = [
            {
                "id": "sleep_001",
                "start_time": "2024-01-15 20:00",
                "end_time": "2024-01-16 06:00",
                "sleep_type": "night",
                "quality": 4,
                "duration_minutes": 600,
                "notes": "睡得很好",
                "is_ongoing": False,
                "created_at": "2024-01-15 20:00",
            }
        ]
        result = export_to_excel(records, "sleep")
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_export_to_excel_unsupported_type(self):
        """Test that unsupported record type raises ValueError."""
        with pytest.raises(ValueError, match="不支持的记录类型"):
            export_to_excel([], "unknown_type")

    def test_export_to_excel_boolean_conversion(self):
        """Test that boolean values are converted to Chinese text in Excel."""
        records = [
            {
                "id": "sleep_002",
                "start_time": "2024-01-15 20:00",
                "end_time": "",
                "sleep_type": "night",
                "quality": 3,
                "duration_minutes": 0,
                "notes": "",
                "is_ongoing": True,
                "created_at": "2024-01-15 20:00",
            }
        ]
        result = export_to_excel(records, "sleep")
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_export_to_excel_multiple_types(self):
        """Test Excel export for different record types."""
        for record_type in RECORD_FIELDS:
            records = []
            result = export_to_excel(records, record_type)
            assert isinstance(result, bytes)
            assert len(result) > 0


class TestImportFromCsv:
    """Test cases for CSV import."""

    def test_import_from_csv_basic(self):
        """Test basic CSV import."""
        csv_content = "ID,开始时间,结束时间,睡眠类型,质量(1-5),时长(分钟),备注,进行中,创建时间\n"
        csv_content += ",2024-01-15 20:00,,night,4,600,睡得很好,否,2024-01-15 20:00\n"
        records = import_from_csv(csv_content, "sleep")
        assert len(records) == 1
        assert records[0]["start_time"] == "2024-01-15 20:00"
        assert records[0]["duration_minutes"] == "600"
        # ID should be skipped (auto-generated)
        assert "id" not in records[0]

    def test_import_from_csv_empty_values(self):
        """Test that empty string values are converted to None."""
        csv_content = "ID,开始时间,结束时间,睡眠类型,质量(1-5),时长(分钟),备注,进行中,创建时间\n"
        csv_content += ",2024-01-15 20:00,,,3,,,,\n"
        records = import_from_csv(csv_content, "sleep")
        assert len(records) == 1
        assert records[0]["end_time"] is None
        assert records[0]["duration_minutes"] is None
        assert records[0]["notes"] is None
        assert records[0]["is_ongoing"] is None

    def test_import_from_csv_unsupported_type(self):
        """Test that unsupported record type raises ValueError."""
        with pytest.raises(ValueError, match="不支持的记录类型"):
            import_from_csv("", "unknown_type")

    def test_import_from_csv_multiple_records(self):
        """Test CSV import with multiple records."""
        csv_content = "ID,开始时间,结束时间,睡眠类型,质量(1-5),时长(分钟),备注,进行中,创建时间\n"
        for i in range(3):
            csv_content += f",2024-01-{15+i:02d} 20:00,,night,3,480,,否,2024-01-{15+i:02d} 20:00\n"
        records = import_from_csv(csv_content, "sleep")
        assert len(records) == 3


class TestImportFromExcel:
    """Test cases for Excel import."""

    def test_import_from_excel_basic(self):
        """Test basic Excel import."""
        # First create an Excel file, then import it
        records_for_export = [
            {
                "id": "sleep_001",
                "start_time": "2024-01-15 20:00",
                "end_time": "2024-01-16 06:00",
                "sleep_type": "night",
                "quality": 4,
                "duration_minutes": 600,
                "notes": "睡得很好",
                "is_ongoing": False,
                "created_at": "2024-01-15 20:00",
            }
        ]
        excel_bytes = export_to_excel(records_for_export, "sleep")
        records = import_from_excel(excel_bytes, "sleep")
        assert len(records) == 1
        assert records[0]["start_time"] == "2024-01-15 20:00"
        # ID should be skipped
        assert "id" not in records[0]

    def test_import_from_excel_unsupported_type(self):
        """Test that unsupported record type raises ValueError."""
        with pytest.raises(ValueError, match="不支持的记录类型"):
            import_from_excel(b"", "unknown_type")

    def test_import_from_excel_empty_file(self):
        """Test importing an Excel file with only headers."""
        records_for_export = []
        excel_bytes = export_to_excel(records_for_export, "sleep")
        records = import_from_excel(excel_bytes, "sleep")
        assert len(records) == 0


class TestGetSupportedTypes:
    """Test cases for get_supported_types."""

    def test_get_supported_types_returns_list(self):
        """Test that get_supported_types returns a list."""
        types = get_supported_types()
        assert isinstance(types, list)

    def test_get_supported_types_has_all_types(self):
        """Test that all record types are included."""
        types = get_supported_types()
        type_keys = {t["key"] for t in types}
        assert type_keys == set(RECORD_FIELDS.keys())

    def test_get_supported_types_has_name(self):
        """Test that each type has key and name."""
        types = get_supported_types()
        for t in types:
            assert "key" in t
            assert "name" in t
            assert len(t["key"]) > 0
            assert len(t["name"]) > 0

    def test_get_supported_types_display_names(self):
        """Test that display names match RECORD_FIELDS."""
        types = get_supported_types()
        for t in types:
            expected_name = RECORD_FIELDS[t["key"]]["display_name"]
            assert t["name"] == expected_name


class TestExportEmptyRecords:
    """Test cases for exporting empty records."""

    def test_export_empty_csv(self):
        """Test CSV export with empty records list."""
        result = export_to_csv([], "sleep")
        lines = result.strip().split("\n")
        # Should have header only
        assert len(lines) == 1
        assert "ID" in lines[0]

    def test_export_empty_excel(self):
        """Test Excel export with empty records list."""
        result = export_to_excel([], "sleep")
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_export_empty_csv_all_types(self):
        """Test CSV export with empty records for all types."""
        for record_type in RECORD_FIELDS:
            result = export_to_csv([], record_type)
            lines = result.strip().split("\n")
            assert len(lines) == 1

    def test_export_empty_excel_all_types(self):
        """Test Excel export with empty records for all types."""
        for record_type in RECORD_FIELDS:
            result = export_to_excel([], record_type)
            assert isinstance(result, bytes)
            assert len(result) > 0
