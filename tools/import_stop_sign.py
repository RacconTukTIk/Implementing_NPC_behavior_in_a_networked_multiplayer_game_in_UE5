"""Import the stop-sign FBX and the mirrored textures into the project."""

import os
import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\stop_sign_import.log"
FBX_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\source\Stop Sign.fbx"
TEXTURE_DIR = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\textures"
MESH_PATH = "/Game/StopSign/Meshes"
TEXTURE_PATH = "/Game/StopSign/Textures"
MATERIAL_PATH = "/Game/StopSign/Materials"
TEXTURE_FILES = [
    "NullSurface_Color.png",
    "Null.1Surface_Color.png",
    "Null.2Surface_Color.png",
]


def log(message):
    unreal.log("[StopSign] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def import_files(filenames, destination, options=None):
    tasks = []
    for filename in filenames:
        task = unreal.AssetImportTask()
        task.filename = filename
        task.destination_path = destination
        task.automated = True
        task.replace_existing = True
        task.save = True
        if options is not None:
            task.options = options
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for task in tasks:
        log("imported {0} -> {1}".format(os.path.basename(task.filename), list(task.imported_object_paths)))
    return tasks


def make_material(name, texture):
    asset_path = MATERIAL_PATH + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        unreal.EditorAssetLibrary.delete_asset(asset_path)
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, MATERIAL_PATH, unreal.Material, unreal.MaterialFactoryNew())
    sample = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionTextureSample, -350, 0)
    sample.set_editor_property("texture", texture)
    unreal.MaterialEditingLibrary.connect_material_property(
        sample, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    material.set_editor_property("two_sided", True)
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_asset(asset_path)
    log("material " + asset_path)
    return material


def material_for_mesh(mesh_name, clean, bloody, alternate):
    lowered = mesh_name.lower()
    if "bloody" in lowered:
        return bloody
    if "stop" in lowered and "post" not in lowered:
        if "copy" in lowered:
            return alternate
        return clean
    return None


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    texture_files = [os.path.join(TEXTURE_DIR, name) for name in TEXTURE_FILES]
    import_files(texture_files, TEXTURE_PATH)

    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    static_data = options.get_editor_property("static_mesh_import_data")
    static_data.set_editor_property("combine_meshes", False)
    static_data.set_editor_property("auto_generate_collision", True)
    static_data.set_editor_property("generate_lightmap_u_vs", True)
    options.set_editor_property("static_mesh_import_data", static_data)
    import_files([FBX_PATH], MESH_PATH, options)

    textures = {}
    for asset_path in unreal.EditorAssetLibrary.list_assets(TEXTURE_PATH, recursive=True):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if isinstance(asset, unreal.Texture):
            textures[asset.get_name()] = asset
            log("texture " + asset.get_name())

    def texture_named(token):
        for name, asset in textures.items():
            if token in name.replace(".", ""):
                return asset
        raise RuntimeError("missing texture " + token + " in " + ", ".join(textures))

    clean = make_material("M_StopSign", texture_named("NullSurface_Color"))
    bloody = make_material("M_StopSign_Bloody", texture_named("Null1Surface_Color"))
    alternate = make_material("M_StopSign_Alt", texture_named("Null2Surface_Color"))

    assigned = 0
    for asset_path in unreal.EditorAssetLibrary.list_assets(MESH_PATH, recursive=True):
        mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(mesh, unreal.StaticMesh):
            log("skip " + asset_path)
            continue
        material = material_for_mesh(mesh.get_name(), clean, bloody, alternate)
        slots = mesh.get_editor_property("static_materials")
        log("mesh {0} slots={1}".format(mesh.get_name(), len(slots)))
        if material is None:
            continue
        for index in range(len(slots)):
            mesh.set_material(index, material)
        unreal.EditorAssetLibrary.save_asset(mesh.get_path_name())
        assigned += 1
    log("assigned {0}".format(assigned))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    main()
