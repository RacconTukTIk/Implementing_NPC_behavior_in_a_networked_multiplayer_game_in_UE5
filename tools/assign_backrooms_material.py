"""Assign the already imported backrooms material and frame the open level."""

import unreal

MATERIAL_PATH = "/Game/Backrooms/Materials/M_Backrooms_Main"
MESH_PATH = "/Game/Backrooms/Meshes"
LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\backrooms_assign.log"


def log(message):
    unreal.log("[BackroomsAssign] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")
    material = unreal.load_asset(MATERIAL_PATH)
    if material is None:
        raise RuntimeError("missing " + MATERIAL_PATH)

    mesh_count = 0
    for asset_path in unreal.EditorAssetLibrary.list_assets(MESH_PATH, recursive=True):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(asset, unreal.StaticMesh):
            continue
        slots = asset.get_editor_property("static_materials")
        for index in range(len(slots)):
            asset.set_material(index, material)
        mesh_count += 1
    log("meshes {0}".format(mesh_count))

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor_count = 0
    minimum = [1e12, 1e12, 1e12]
    maximum = [-1e12, -1e12, -1e12]
    for actor in actors.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor):
            continue
        component = actor.static_mesh_component
        mesh = component.static_mesh
        if mesh is None:
            continue
        slot_count = len(mesh.get_editor_property("static_materials"))
        for index in range(max(slot_count, 1)):
            component.set_material(index, material)
        origin, extent = actor.get_actor_bounds(False)
        for index, value in enumerate((origin.x, origin.y, origin.z)):
            half = (extent.x, extent.y, extent.z)[index]
            minimum[index] = min(minimum[index], value - half)
            maximum[index] = max(maximum[index], value + half)
        actor_count += 1
    log("actors {0} min={1} max={2}".format(actor_count, minimum, maximum))

    if actor_count:
        center = [(minimum[index] + maximum[index]) * 0.5 for index in range(3)]
        extents = [maximum[index] - minimum[index] for index in range(3)]
        location = unreal.Vector(center[0] - extents[0] * 0.2, minimum[1] - 200.0, minimum[2] + 160.0)
        look_at = unreal.Vector(center[0], center[1], minimum[2] + 140.0)
        rotation = unreal.MathLibrary.find_look_at_rotation(location, look_at)
        unreal.EditorLevelLibrary.set_level_viewport_camera_info(location, rotation)
        log("camera {0}".format(location))

    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    level_editor.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    main()
