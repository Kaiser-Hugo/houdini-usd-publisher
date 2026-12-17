from core import *
from pxr import Usd, UsdGeom, Sdf, Gf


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


def test_write_latest(tmp_path):
	version_usd = tmp_path / "publish" / "v003" / "table_v003.usd"
	latest_path = write_latest(tmp_path, "table", version_usd)

	assert latest_path == tmp_path / "table.usd"
	assert latest_path.exists()


def test_read_latest_version(tmp_path):
	version_usd = tmp_path / "publish" / "v003" / "table_v003.usd"

	latest_path = write_latest(tmp_path, "table", version_usd)

	assert read_latest_version(latest_path) == 3


def test_write_latest_overwrite(tmp_path):
	vers_01 = tmp_path / "publish" / "v001" / "table_v001.usd"
	vers_02 = tmp_path / "publish" / "v002" / "table_v002.usd"

	write_latest(tmp_path, "table", vers_01)
	latest_path = write_latest(tmp_path, "table", vers_02)

	assert read_latest_version(latest_path) == 2


def test_read_latest_version_missing(tmp_path):
	assert read_latest_version(tmp_path / "nothing.usd") is None


def test_write_layer_metadata(tmp_path):
	usd_path = tmp_path / "test.usda"
	layer = Sdf.Layer.CreateNew(str(usd_path))
	layer.Save()

	metadata = {"asset": "table",
				"category": "props",
				"version": 3,
				"usd_file": "table_v003.usd",
				"user": "hugo",
				"date": "2026-12-17T12:00:00",
				"source_scene": "Props_kitchen",
				"houdini_version": "22.0.508"}

	write_layer_metadata(usd_path, metadata)
	reloaded = Sdf.Layer.OpenAsAnonymous(str(usd_path))

	assert reloaded.customLayerData == metadata