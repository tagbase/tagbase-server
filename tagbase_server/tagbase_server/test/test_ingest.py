import unittest
from typing import ClassVar
from unittest import mock

import psycopg2

import tagbase_server.utils.processing_utils as pu
from tagbase_server.utils import io_utils


class TestIngest(unittest.TestCase):
    SAMPLE_METADATA_LINES: ClassVar[list[str]] = [
        "// global attributes:",
        "// etag device attributes:",
        ':instrument_name = "159903_2012_117464"',
        ':instrument_type = "s"',
        ':manufacturer = "Wildlife"',
        ':model = "SPOT"',
        ':owner_contact = "a@a.org"',
        ':person_owner = "foo bar"',
        ':ptt = "117464"',
    ]

    fake_submission_id = 1
    fake_submission_filename = "test_file"

    @mock.patch("builtins.open", create=True)
    def test_get_dataset_properties(self, mock_open):
        expected_property = (
            b':ptt = "117464"'
            b'\n:instrument_type = "s"'
            b"\n2012-03-16 18:31:39,2,22.2,longitude,degree"
            b"\n2012-03-16 18:31:39,3,-34.142,latitude,degree"
        )
        mock_open.side_effect = [
            mock.mock_open(read_data=expected_property).return_value
        ]
        (
            instrument_name,
            _serial_number,
            ptt,
            _platform,
            _referenced_track_included,
            content,
            metadata_content,
            number_global_attributes_lines,
        ) = pu.get_dataset_properties("test_file")

        assert ptt == "117464"
        assert instrument_name == "unknown"
        assert metadata_content
        assert len(content) == 2
        assert len(metadata_content) == 2
        # zero-based index of last metadata line
        assert number_global_attributes_lines == 1
        assert number_global_attributes_lines != 4

    def test_compute_file_sha256(self):
        file_name = "/tmp/tmp_file.txt"
        with open(file_name, "w") as file_handler:
            file_handler.write("foo")
        file_sha256 = "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae"
        computed_file_sha256 = io_utils.compute_file_sha256(file_name)
        assert computed_file_sha256 == file_sha256

    def test_make_python_object_sha256(self):
        some_dict = {"key": "value"}
        obj_sha256 = io_utils.make_hash_sha256(some_dict)
        expected_sha256 = (
            "c3edab8ef6c2d87cb72ccf40cdd6b4a627ff79b9c57b2e63a2a7d2c08a6ac0b3"
        )
        assert obj_sha256 == expected_sha256

    def test_insert_metadata_continues_after_database_error(self):
        cur = mock.Mock()

        cur.mogrify.side_effect = [
            b"(1, 2, 'first value', 10)",
            b"(1, 3, 'second value', 10)",
        ]
        cur.execute.side_effect = [
            psycopg2.DatabaseError("insert failed"),
            None,
        ]

        with (
            mock.patch.object(pu.logger, "error") as mock_error,
            mock.patch.object(pu, "record_db_error") as mock_record_db_error,
        ):
            pu.insert_metadata(
                cur,
                [
                    ("1", "2", '"first value"'),
                    ("1", "3", '"second value"'),
                ],
                10,
            )
        assert cur.execute.call_count == 2
        mock_error.assert_called_once()
        mock_record_db_error.assert_called_once_with("insert_metadata")

    def test_update_metadata_continues_after_database_error(self):
        cur = mock.Mock()

        cur.execute.side_effect = [
            None,  # submission update
            psycopg2.DatabaseError("metadata update failed"),
            None,  # second metadata update
        ]

        with (
            mock.patch.object(pu.logger, "error") as mock_error,
            mock.patch.object(pu, "record_db_error") as mock_record_db_error,
        ):
            pu.update_submission_metadata(
                cur,
                tag_id=10,
                metadata=[
                    ("1", "2", '"first value"'),
                    ("1", "3", '"second value"'),
                ],
                submission_id=1,
                dataset_id=20,
                metadata_hash="metadata-hash",
            )
        assert cur.execute.call_count == 3
        mock_error.assert_called_once()
        mock_record_db_error.assert_called_once_with("update_metadata")

    @mock.patch("psycopg2.connect")
    def test_get_dataset_id(self, mock_connect):
        # result of psycopg2.connect(**connection_stuff)
        mock_con = mock_connect.return_value
        # result of con.cursor(cursor_factory=DictCursor)
        mock_cur = mock_con.cursor.return_value
        # return this when calling cur.fetchall()
        mock_cur.fetchone.return_value = ["1"]

        conn = psycopg2.connect(
            dbname="test",
            user="test",
            host="localhost",
            port="32780",
            password="test",
        )
        cur = conn.cursor()
        tag_id = pu.get_tag_id(cur, 1)
        assert tag_id == "1"

    @mock.patch("psycopg2.connect")
    def test_processing_file_metadata_with_existing_attributes(self, mock_connect):
        metadata_attribs_in_db = [[1, "instrument_name"], [2, "model"]]
        # result of psycopg2.connect(**connection_stuff)
        mock_con = mock_connect.return_value
        # result of con.cursor(cursor_factory=DictCursor)
        mock_cur = mock_con.cursor.return_value
        # return this when calling cur.fetchall()
        mock_cur.fetchall.return_value = metadata_attribs_in_db

        conn = psycopg2.connect(
            dbname="test",
            user="test",
            host="localhost",
            port="32780",
            password="test",
        )
        cur = conn.cursor()
        line_counter = 0

        metadata = pu.process_global_attributes_metadata(
            TestIngest.SAMPLE_METADATA_LINES,
            cur,
            TestIngest.fake_submission_id,
            TestIngest.fake_submission_filename,
            line_counter,
        )

        assert len(metadata) == len(metadata_attribs_in_db)
        assert metadata[0][2] == '"159903_2012_117464"'
        assert metadata[1][2] == '"SPOT"'

    @mock.patch("psycopg2.connect")
    def test_processing_duplicate_file(self, mock_connect):
        computes_hash_sha256 = "some-hash-sha256"
        mock_con = mock_connect.return_value
        mock_cur = mock_con.cursor.return_value
        # duplicate stored in the db
        mock_cur.fetchone.return_value = (computes_hash_sha256,)

        has_duplicate = pu.detect_duplicate_file(mock_cur, computes_hash_sha256)
        assert has_duplicate is True
        mock_cur.fetchone.return_value = None
        has_no_duplicate = pu.detect_duplicate_file(mock_cur, "non-existing-hash")
        assert has_no_duplicate is False

    @mock.patch("psycopg2.connect")
    def test_processing_file_metadata_without_attributes(self, mock_connect):
        metadata_attribs_in_db = []
        # result of psycopg2.connect(**connection_stuff)
        mock_con = mock_connect.return_value
        # result of con.cursor(cursor_factory=DictCursor)
        mock_cur = mock_con.cursor.return_value
        # return this when calling cur.fetchall()
        mock_cur.fetchall.return_value = metadata_attribs_in_db

        conn = psycopg2.connect(
            dbname="test",
            user="test",
            host="localhost",
            port="32780",
            password="test",
        )
        cur = conn.cursor()
        line_counter = 0

        metadata = pu.process_global_attributes_metadata(
            TestIngest.SAMPLE_METADATA_LINES,
            cur,
            TestIngest.fake_submission_id,
            TestIngest.fake_submission_filename,
            line_counter,
        )
        assert metadata == []


if __name__ == "__main__":
    unittest.main()
