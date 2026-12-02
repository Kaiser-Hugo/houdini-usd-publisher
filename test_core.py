from core import *


def test_validate_asset_name():
	assert validate_asset_name("table")


def test_validate_asset_name_with_underscore():
	assert validate_asset_name("chaise_bar")


def test_validate_asset_name_empty():
	assert validate_asset_name("") is False


def test_validate_asset_name_with_uppercase():
	assert validate_asset_name("Table") is False


def test_validate_asset_name_with_space():
	assert validate_asset_name("ma table") is False


def test_parse_asset_name():
	assert parse_asset_name("table_v003.usd") == ("table", 3)


def test_parse_asset_name_invalid():
	assert parse_asset_name("") is None


def test_asset_dir(tmp_path):
	path = asset_dir(tmp_path, "props", "table")
	assert path == tmp_path / "assets" / "props" / "table"
	assert not path.exists()


def test_list_versions(tmp_path):
	assert list_versions(tmp_path, "table") == []


def test_list_versions_created(tmp_path):
	for version in [1, 2]:
		version_dir = tmp_path / f"v{version:03d}"
		version_dir.mkdir()
		(version_dir / f"table_v{version:03d}.usd").touch()

	versions = list_versions(tmp_path, "table")
	assert [v["version"] for v in versions] == [2, 1]


def test_next_version(tmp_path):
	assert next_version(tmp_path, "table") == 1


def test_next_version_created(tmp_path):
	for version in [1, 2]:
		version_dir = tmp_path / f"v{version:03d}"
		version_dir.mkdir()
		(version_dir / f"table_v{version:03d}.usd").touch()

	versions = next_version(tmp_path, "table")
	assert next_version(tmp_path, "table") == 3


def test_version_paths(tmp_path):
	usd_path, json_path = version_paths(tmp_path, "table", 3)
	assert usd_path == tmp_path / "v003" / "table_v003.usd"
	assert json_path == tmp_path / "v003" / "table_v003.json"


def test_build_metadata():
	metadata = build_metadata(
		"table",
		"props",
		"first publish",
		3,
		"kitchen_v012.hipnc",
		"22.0.466",
	)

	assert metadata["asset"] == "table"
	assert metadata["version"] == 3
	assert metadata["usd_file"] == "table_v003.usd"
	assert "date" in metadata


def test_write_metadata(tmp_path):
	metadata = {"asset": "table",
				"category": "props",
				"version": 3,
				"usd_file": "table_v003.usd",
				"user": "hugo",
				"date": datetime.now().isoformat(timespec="seconds"),
				"source_scene": "Props_kitchen",
				"houdini_version": "22.0.508"}
	json_path = tmp_path / "test.json"

	write_metadata(json_path, metadata)

	assert read_metadata(json_path) == metadata
