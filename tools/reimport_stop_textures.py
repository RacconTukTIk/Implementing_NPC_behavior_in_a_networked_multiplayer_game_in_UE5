"""Reimport the stop-sign textures after the letter P was mirrored."""

import os
import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\stop_texture_reimport.log"
TEXTURE_DIR = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures"
TEXTURE_PATH = "/Game/StopSign/Textures"
FILES = [
    "NullSurface_Color.png",
    "Null.1Surface_Color.png",
    "Null.2Surface_Color.png",
]


def log(message):
    unreal.log("[StopSignTex] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")
    tasks = []
    for name in FILES:
        task = unreal.AssetImportTask()
        task.filename = os.path.join(TEXTURE_DIR, name)
        task.destination_path = TEXTURE_PATH
        task.automated = True
        task.replace_existing = True
        task.save = True
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for task in tasks:
        log("imported {0} -> {1}".format(os.path.basename(task.filename), list(task.imported_object_paths)))
        for asset_path in task.imported_object_paths:
            unreal.EditorAssetLibrary.save_asset(asset_path)
    log("done")


if __name__ == "__main__":
    main()
