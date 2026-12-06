"""Log which meshes the level uses, then delete unreferenced static meshes."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\backrooms_cleanup.log"
MESH_PATH = "/Game/Backrooms/Meshes"


def log(message):
    unreal.log("[BackroomsCleanup] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    used = set()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor):
            continue
        mesh = actor.static_mesh_component.static_mesh
        if mesh is None:
            log("actor {0} has no mesh".format(actor.get_actor_label()))
            continue
        package = mesh.get_path_name().split(".")[0]
        used.add(package)
        log("{0} -> {1}".format(actor.get_actor_label(), package))

    deleted = []
    for asset_path in unreal.EditorAssetLibrary.list_assets(MESH_PATH, recursive=True):
        package = asset_path.split(".")[0]
        name = package.split("/")[-1]
        if package in used:
            continue
        asset = unreal.EditorAssetLibrary.load_asset(package)
        if not isinstance(asset, unreal.StaticMesh):
            log("skip {0} ({1})".format(name, type(asset).__name__))
            continue
        if unreal.EditorAssetLibrary.delete_asset(package):
            deleted.append(name)
        else:
            log("failed {0}".format(name))
    log("deleted {0}: {1}".format(len(deleted), ", ".join(sorted(deleted))))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    main()
