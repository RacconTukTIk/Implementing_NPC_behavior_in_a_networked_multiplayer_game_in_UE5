"""Import source/Backrooms_Layer_0_modular_trim.fbx and the two textures next to it.

The FBX is a placed modular layer (floor, walls, ceiling, trim) with one material.
Textures live in ../textures and are not at the absolute path baked into the file,
so they are imported separately and assigned by hand.
"""

import os
import traceback

import unreal

ROOT = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5"
FBX_PATH = os.path.join(ROOT, "source", "Backrooms_Layer_0_modular_trim.fbx")
BASE_COLOR_FILE = os.path.join(ROOT, "textures", "Main_BaseColor.png")
EMISSIVE_FILE = os.path.join(ROOT, "textures", "Main_Emissive.png")
LOG_PATH = os.path.join(ROOT, "CoopHorror", "Saved", "backrooms_import.log")

CONTENT = "/Game/Backrooms"
TEX_PATH = CONTENT + "/Textures"
MAT_PATH = CONTENT + "/Materials"
MESH_PATH = CONTENT + "/Meshes"
LEVEL_PATH = CONTENT + "/Lvl_Layer0"
MATERIAL_NAME = "M_Backrooms_Main"


def log(message):
    unreal.log("[BackroomsImport] " + message)
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def set_prop(obj, name, value):
    try:
        obj.set_editor_property(name, value)
        return True
    except Exception as exc:
        log("property {0} failed: {1}".format(name, exc))
        return False


def import_texture(filename, asset_name, srgb):
    task = unreal.AssetImportTask()
    task.filename = filename
    task.destination_path = TEX_PATH
    task.destination_name = asset_name
    task.automated = True
    task.save = True
    task.replace_existing = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    asset_path = task.imported_object_paths[0] if task.imported_object_paths else "{0}/{1}".format(TEX_PATH, asset_name)
    texture = unreal.load_asset(asset_path)
    if texture is None:
        raise RuntimeError("texture import failed: " + filename)
    set_prop(texture, "srgb", srgb)
    log("texture {0} -> {1}".format(asset_name, texture.get_path_name()))
    return texture


def make_material(base_color, emissive):
    full_path = "{0}/{1}".format(MAT_PATH, MATERIAL_NAME)
    if unreal.EditorAssetLibrary.does_asset_exist(full_path):
        unreal.EditorAssetLibrary.delete_asset(full_path)

    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        MATERIAL_NAME, MAT_PATH, unreal.Material, unreal.MaterialFactoryNew()
    )
    set_prop(material, "shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    set_prop(material, "blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    set_prop(material, "two_sided", False)

    library = unreal.MaterialEditingLibrary
    base_sample = library.create_material_expression(material, unreal.MaterialExpressionTextureSample, -500, -80)
    base_sample.texture = base_color
    library.connect_material_property(base_sample, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)

    emit_sample = library.create_material_expression(material, unreal.MaterialExpressionTextureSample, -500, 180)
    emit_sample.texture = emissive
    strength = library.create_material_expression(material, unreal.MaterialExpressionConstant, -500, 360)
    set_prop(strength, "r", 8.0)
    multiply = library.create_material_expression(material, unreal.MaterialExpressionMultiply, -200, 220)
    library.connect_material_expressions(emit_sample, "RGB", multiply, "A")
    library.connect_material_expressions(strength, "", multiply, "B")
    library.connect_material_property(multiply, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

    library.recompile_material(material)
    library.layout_material_expressions(material)
    log("material " + material.get_path_name())
    return material


def build_pipeline():
    pipeline = unreal.InterchangeGenericAssetsPipeline()
    set_prop(pipeline, "import_offset_uniform_scale", 1.0)
    mesh_pipeline = pipeline.get_editor_property("mesh_pipeline")
    set_prop(mesh_pipeline, "combine_static_meshes_behavior", unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE)
    set_prop(mesh_pipeline, "build_nanite", False)
    set_prop(mesh_pipeline, "collision", True)
    set_prop(mesh_pipeline, "generate_lightmap_u_vs", True)
    common = pipeline.get_editor_property("common_meshes_properties")
    set_prop(common, "force_all_mesh_as_type", unreal.InterchangeForceMeshType.IFMT_STATIC_MESH)
    set_prop(common, "bake_meshes", True)
    material_pipeline = pipeline.get_editor_property("material_pipeline")
    set_prop(material_pipeline, "import_materials", False)
    return pipeline


def import_scene(pipeline, level):
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    source_data = unreal.InterchangeManager.create_source_data(FBX_PATH)
    params = unreal.ImportAssetParameters()
    set_prop(params, "is_automated", True)
    set_prop(params, "replace_existing", True)
    set_prop(params, "force_show_dialog", False)
    set_prop(params, "import_level", level)

    stack = unreal.InterchangePipelineStackOverride()
    stack.add_pipeline(pipeline)
    override_paths = stack.get_editor_property("override_pipelines")
    set_prop(params, "override_pipelines", override_paths)

    ok = manager.import_scene(MESH_PATH, source_data, params)
    log("import_scene returned {0}".format(ok))
    return ok


def assign_material(material):
    actors_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mesh_count = 0
    for asset_path in unreal.EditorAssetLibrary.list_assets(MESH_PATH, recursive=True):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(asset, unreal.StaticMesh):
            continue
        slots = asset.get_editor_property("static_materials")
        for index in range(len(slots)):
            asset.set_material(index, material)
        unreal.EditorAssetLibrary.save_loaded_asset(asset)
        mesh_count += 1
        log("mesh {0} slots={1}".format(asset.get_name(), len(slots)))

    for actor in actors_subsystem.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor):
            continue
        component = actor.static_mesh_component
        mesh = component.static_mesh
        if mesh is None:
            continue
        slot_count = len(mesh.get_editor_property("static_materials"))
        for index in range(max(slot_count, 1)):
            component.set_material(index, material)
    log("assigned material on {0} static meshes".format(mesh_count))
    return mesh_count


def combined_bounds(actors_subsystem):
    minimum = [1e12, 1e12, 1e12]
    maximum = [-1e12, -1e12, -1e12]
    found = False
    for actor in actors_subsystem.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor):
            continue
        origin, extent = actor.get_actor_bounds(False)
        found = True
        for index, value in enumerate((origin.x, origin.y, origin.z)):
            half = (extent.x, extent.y, extent.z)[index]
            minimum[index] = min(minimum[index], value - half)
            maximum[index] = max(maximum[index], value + half)
    if not found:
        raise RuntimeError("no static mesh actors after import")
    return minimum, maximum


def rescale_if_tiny(actors_subsystem, minimum, maximum):
    extents = [maximum[index] - minimum[index] for index in range(3)]
    log("bounds min={0} max={1} ext={2}".format(minimum, maximum, extents))
    if max(extents) >= 50.0:
        return minimum, maximum
    log("scene is in meters, scaling actors by 100")
    for actor in actors_subsystem.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor):
            actor.set_actor_scale3d(unreal.Vector(100.0, 100.0, 100.0))
    return combined_bounds(actors_subsystem)


def frame_camera(actors_subsystem, minimum, maximum):
    extents = [maximum[index] - minimum[index] for index in range(3)]
    up_axis = min(range(3), key=lambda index: extents[index])
    long_axis = max(range(3), key=lambda index: extents[index])
    center = [(minimum[index] + maximum[index]) * 0.5 for index in range(3)]
    eye = list(center)
    target = list(center)
    eye[up_axis] = minimum[up_axis] + 160.0
    target[up_axis] = minimum[up_axis] + 140.0
    eye[long_axis] = maximum[long_axis] - min(400.0, extents[long_axis] * 0.25)
    target[long_axis] = minimum[long_axis] + extents[long_axis] * 0.45
    location = unreal.Vector(eye[0], eye[1], eye[2])
    look_at = unreal.Vector(target[0], target[1], target[2])
    rotation = unreal.MathLibrary.find_look_at_rotation(location, look_at)

    camera = actors_subsystem.spawn_actor_from_class(unreal.CineCameraActor, location, rotation)
    camera.set_actor_label("Layer0Camera")
    camera.get_cine_camera_component().current_focal_length = 24.0

    sky = actors_subsystem.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0.0, 0.0, 300.0))
    sky.set_actor_label("Layer0SkyLight")
    sky.light_component.set_intensity(1.0)

    sun = actors_subsystem.spawn_actor_from_class(
        unreal.DirectionalLight,
        unreal.Vector(0.0, 0.0, 400.0),
        unreal.Rotator(pitch=-50.0, yaw=30.0, roll=0.0),
    )
    sun.set_actor_label("Layer0Sun")
    sun.light_component.set_intensity(3.0)

    unreal.EditorLevelLibrary.set_level_viewport_camera_info(location, rotation)
    try:
        unreal.EditorLevelLibrary.pilot_level_actor(camera)
    except Exception as exc:
        log("pilot skipped: " + str(exc))
    log("camera at {0}, up axis {1}".format(location, up_axis))


def main():
    if os.path.exists(LOG_PATH):
        os.remove(LOG_PATH)
    log("start")
    for folder in (TEX_PATH, MAT_PATH, MESH_PATH):
        unreal.EditorAssetLibrary.make_directory(folder)

    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if level_editor.is_in_play_in_editor():
        level_editor.editor_request_end_play()
    level_editor.save_current_level()
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        if not level_editor.load_level(LEVEL_PATH):
            raise RuntimeError("failed to load " + LEVEL_PATH)
    elif not level_editor.new_level(LEVEL_PATH):
        raise RuntimeError("failed to create " + LEVEL_PATH)

    base_color = import_texture(BASE_COLOR_FILE, "T_Main_BaseColor", True)
    emissive = import_texture(EMISSIVE_FILE, "T_Main_Emissive", True)
    material = make_material(base_color, emissive)

    import_scene(build_pipeline(), level_editor.get_current_level())
    mesh_count = assign_material(material)
    if mesh_count == 0:
        raise RuntimeError("FBX import produced no static meshes")

    actors_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    minimum, maximum = rescale_if_tiny(actors_subsystem, *combined_bounds(actors_subsystem))
    frame_camera(actors_subsystem, minimum, maximum)

    level_editor.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
