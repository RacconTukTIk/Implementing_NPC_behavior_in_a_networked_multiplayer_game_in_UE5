"""Lock the menu view to the placed cine camera instead of a falling pawn."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\menu_camera.log"
PAWN_PATH = "/Game/Menu/BP_MenuCameraPawn"
MODE_PATH = "/Game/Menu/BP_MenuGameMode"
MENU_LEVEL = "/Game/Menu/Lvl_MainMenu"


def log(message):
    unreal.log("[MenuCamera] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def load_or_create_blueprint(asset_path, asset_name, package_path, parent_class):
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        blueprint = unreal.load_asset(asset_path)
        log("exists " + asset_path)
        return blueprint
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", parent_class)
    blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        asset_name, package_path, unreal.Blueprint, factory)
    log("created " + asset_path)
    return blueprint


def ensure_camera_component(blueprint):
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = subsystem.k2_gather_subobject_data_for_blueprint(blueprint)
    root_handle = None
    for handle in handles:
        data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        if unreal.SubobjectDataBlueprintFunctionLibrary.is_root_component(data):
            root_handle = handle
        associated = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(data)
        if isinstance(associated, unreal.CameraComponent):
            log("camera component already present")
            return
    if root_handle is None:
        raise RuntimeError("menu pawn has no root component")
    handle, reason = subsystem.add_new_subobject(unreal.AddNewSubobjectParams(
        root_handle, unreal.CameraComponent, blueprint))
    if not reason.is_empty():
        raise RuntimeError(str(reason))
    subsystem.rename_subobject(handle=handle, new_name=unreal.Text("MenuCamera"))
    log("added camera component")


def find_menu_camera(actors):
    fallback = None
    for actor in actors.get_all_level_actors():
        if not isinstance(actor, unreal.CameraActor):
            continue
        label = actor.get_actor_label()
        if label == "MenuCamera" or "MenuCamera" in actor.get_name():
            return actor
        if fallback is None:
            fallback = actor
    return fallback


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    current = level_editor.get_current_level()
    log("open " + current.get_path_name())

    camera = find_menu_camera(actors)
    if camera is None and MENU_LEVEL not in current.get_path_name():
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        level_editor.load_level(MENU_LEVEL)
        current = level_editor.get_current_level()
        camera = find_menu_camera(actors)
        log("loaded " + current.get_path_name())
    if camera is None:
        raise RuntimeError("no camera actor in the open level")

    component = camera.get_component_by_class(unreal.CameraComponent)
    location = component.get_world_location()
    rotation = component.get_world_rotation()
    log("camera {0} at {1} {2}".format(camera.get_actor_label(), location, rotation))

    pawn_blueprint = load_or_create_blueprint(
        PAWN_PATH, "BP_MenuCameraPawn", "/Game/Menu", unreal.Pawn)
    ensure_camera_component(pawn_blueprint)
    unreal.BlueprintEditorLibrary.compile_blueprint(pawn_blueprint)

    pawn_class = pawn_blueprint.generated_class()
    pawn_defaults = unreal.get_default_object(pawn_class)
    pawn_defaults.set_editor_property("use_controller_rotation_pitch", False)
    pawn_defaults.set_editor_property("use_controller_rotation_yaw", False)
    pawn_defaults.set_editor_property("use_controller_rotation_roll", False)
    for camera_component in pawn_defaults.get_components_by_class(unreal.CameraComponent):
        camera_component.set_editor_property("use_pawn_control_rotation", False)
    unreal.EditorAssetLibrary.save_asset(PAWN_PATH)

    mode_blueprint = load_or_create_blueprint(
        MODE_PATH, "BP_MenuGameMode", "/Game/Menu", unreal.GameModeBase)
    unreal.BlueprintEditorLibrary.compile_blueprint(mode_blueprint)
    mode_defaults = unreal.get_default_object(mode_blueprint.generated_class())
    mode_defaults.set_editor_property("default_pawn_class", pawn_class)
    mode_defaults.set_editor_property("player_controller_class", unreal.PlayerController)
    unreal.BlueprintEditorLibrary.compile_blueprint(mode_blueprint)
    unreal.EditorAssetLibrary.save_asset(MODE_PATH)
    log("game mode pawn " + pawn_class.get_name())

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world_settings = world.get_world_settings()
    world_settings.set_editor_property("default_game_mode", mode_blueprint.generated_class())
    log("world game mode set")

    player_start = None
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.PlayerStart):
            player_start = actor
            break
    if player_start is None:
        player_start = actors.spawn_actor_from_class(unreal.PlayerStart, location, rotation)
        player_start.set_actor_label("MenuPlayerStart")
        log("spawned player start")
    else:
        player_start.set_actor_location(location, False, True)
        player_start.set_actor_rotation(rotation, False)
        log("moved player start " + player_start.get_actor_label())

    level_editor.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    main()
