import pytest

from biome_editor.public_names import public_vocabulary, validate_public_catalog


def test_engine_catalog_has_one_public_spelling_per_capability():
    names = public_vocabulary("unreal")
    assert names["get_particle_system"] == "get_niagara"
    assert names["execute_batch"] == "batch"
    assert names["set_world_transform"] == "set_transform"
    validate_public_catalog("unreal", [*names, "engine_specialist_tool"])
    validate_public_catalog("unreal", {name: {"effect": "RO"} for name in names})
    with pytest.raises(ValueError, match="retired.*get_niagara"):
        validate_public_catalog("unreal", [*names, "get_niagara"])
    with pytest.raises(ValueError, match="missing.*get_particle_system"):
        validate_public_catalog("unreal", names.keys() - {"get_particle_system"})
    with pytest.raises(ValueError, match="duplicate.*execute_batch"):
        validate_public_catalog("unreal", [*names, "execute_batch"])


def test_same_native_spelling_can_have_a_different_scope_in_another_engine():
    assert public_vocabulary("godot")["set_transform"] == "move_node_transform"
    assert public_vocabulary("libgdx")["set_transform"] is None
    with pytest.raises(ValueError, match="Unknown engine"):
        public_vocabulary("browser")
