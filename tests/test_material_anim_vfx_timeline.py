"""TDD tests for IMaterialSystem, IAnimationSystem, IVFXSystem, ITimelineSystem."""
from __future__ import annotations

import pytest


# --- IMaterialSystem ---

def test_material_system_cannot_instantiate_directly():
    from biome_editor.interfaces.materials import IMaterialSystem
    with pytest.raises(TypeError):
        IMaterialSystem()


def test_material_property_type_enum_values():
    from biome_editor.interfaces.materials import MaterialPropertyType
    assert MaterialPropertyType.COLOR == "color"
    assert MaterialPropertyType.FLOAT == "float"
    assert MaterialPropertyType.TEXTURE == "texture"
    assert MaterialPropertyType.VECTOR == "vector"
    assert MaterialPropertyType.BOOL == "bool"
    assert MaterialPropertyType.INT == "int"


def test_material_property_info_dataclass():
    from biome_editor.interfaces.materials import MaterialPropertyInfo, MaterialPropertyType
    info = MaterialPropertyInfo(name="_Color", type=MaterialPropertyType.COLOR, value=(1, 0, 0, 1))
    assert info.name == "_Color"
    assert info.type == MaterialPropertyType.COLOR
    assert info.value == (1, 0, 0, 1)


def test_material_property_info_frozen():
    from biome_editor.interfaces.materials import MaterialPropertyInfo, MaterialPropertyType
    info = MaterialPropertyInfo(name="_Color", type=MaterialPropertyType.COLOR)
    with pytest.raises((AttributeError, TypeError)):
        info.name = "other"  # type: ignore[misc]


def test_material_property_info_default_value_none():
    from biome_editor.interfaces.materials import MaterialPropertyInfo, MaterialPropertyType
    info = MaterialPropertyInfo(name="x", type=MaterialPropertyType.FLOAT)
    assert info.value is None


def test_material_system_partial_impl_raises():
    from biome_editor.interfaces.materials import IMaterialSystem

    class Partial(IMaterialSystem):
        async def create_material(self, path, shader=None): return {}

    with pytest.raises(TypeError):
        Partial()


def test_material_system_full_impl_instantiates():
    from biome_editor.interfaces.materials import IMaterialSystem

    class Concrete(IMaterialSystem):
        async def create_material(self, path, shader=None): return {}
        async def get_material(self, path=None, object_path=None, slot=0): return {}
        async def set_material_property(self, path, prop, value): return {}
        async def assign_material(self, object_path, material_path, slot=0): return {}
        async def list_material_properties(self, path): return []

    assert Concrete() is not None


# --- IAnimationSystem ---

def test_animation_system_cannot_instantiate_directly():
    from biome_editor.interfaces.animation import IAnimationSystem
    with pytest.raises(TypeError):
        IAnimationSystem()


def test_animation_system_partial_impl_raises():
    from biome_editor.interfaces.animation import IAnimationSystem

    class Partial(IAnimationSystem):
        async def list_animations(self, object_path): return []

    with pytest.raises(TypeError):
        Partial()


def test_animation_system_full_impl_instantiates():
    from biome_editor.interfaces.animation import IAnimationSystem

    class Concrete(IAnimationSystem):
        async def list_animations(self, object_path): return []
        async def get_animation(self, object_path, name): return {}
        async def play_animation(self, object_path, name, speed=1.0): return {}
        async def stop_animation(self, object_path): return {}
        async def set_animation_property(self, object_path, name, prop, value): return {}

    assert Concrete() is not None


# --- IVFXSystem ---

def test_vfx_system_cannot_instantiate_directly():
    from biome_editor.interfaces.vfx import IVFXSystem
    with pytest.raises(TypeError):
        IVFXSystem()


def test_vfx_system_partial_impl_raises():
    from biome_editor.interfaces.vfx import IVFXSystem

    class Partial(IVFXSystem):
        async def get_particle_system(self, object_path): return {}
        async def play_particles(self, object_path): return {}

    with pytest.raises(TypeError):
        Partial()


def test_vfx_system_full_impl_instantiates():
    from biome_editor.interfaces.vfx import IVFXSystem

    class Concrete(IVFXSystem):
        async def get_particle_system(self, object_path): return {}
        async def set_particle_property(self, object_path, prop, value): return {}
        async def play_particles(self, object_path): return {}
        async def stop_particles(self, object_path): return {}

    assert Concrete() is not None


# --- ITimelineSystem ---

def test_timeline_system_cannot_instantiate_directly():
    from biome_editor.interfaces.timeline import ITimelineSystem
    with pytest.raises(TypeError):
        ITimelineSystem()


def test_timeline_system_partial_impl_raises():
    from biome_editor.interfaces.timeline import ITimelineSystem

    class Partial(ITimelineSystem):
        async def list_tracks(self, object_path): return []
        async def add_track(self, object_path, track_type, target): return {}

    with pytest.raises(TypeError):
        Partial()


def test_timeline_system_full_impl_instantiates():
    from biome_editor.interfaces.timeline import ITimelineSystem

    class Concrete(ITimelineSystem):
        async def list_tracks(self, object_path): return []
        async def add_track(self, object_path, track_type, target): return {}
        async def set_keyframe(self, object_path, track, time, value): return {}
        async def get_keyframes(self, object_path, track): return []
        async def remove_track(self, object_path, track): return {}
        async def play_timeline(self, object_path, from_time=0.0): return {}
        async def stop_timeline(self, object_path): return {}

    assert Concrete() is not None


# --- Exports from interfaces package ---

def test_interfaces_package_exports_new_interfaces():
    from biome_editor.interfaces import (
        IMaterialSystem,
        IAnimationSystem,
        IVFXSystem,
        ITimelineSystem,
        MaterialPropertyType,
        MaterialPropertyInfo,
    )
    assert IMaterialSystem is not None
    assert IAnimationSystem is not None
    assert IVFXSystem is not None
    assert ITimelineSystem is not None
    assert MaterialPropertyType is not None
    assert MaterialPropertyInfo is not None


def test_top_level_exports_new_interfaces():
    import biome_editor
    for name in [
        "IMaterialSystem", "IAnimationSystem", "IVFXSystem",
        "ITimelineSystem", "MaterialPropertyType", "MaterialPropertyInfo",
    ]:
        assert hasattr(biome_editor, name), f"biome_editor missing: {name}"
