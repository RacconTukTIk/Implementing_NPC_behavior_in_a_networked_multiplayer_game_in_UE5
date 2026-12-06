"""Put the mirrored sign textures on the imported stop-sign meshes."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\stop_sign_assign.log"
MESH_PATH = "/Game/StopSign/Meshes"
MATERIAL_PATH = "/Game/StopSign/Materials"


def log(message):
    unreal.log("[StopSignAssign] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def make_material(name, texture):
    asset_path = MATERIAL_PATH + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        return unreal.load_asset(asset_path)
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
    return material


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    textures = {}
    for asset_path in unreal.EditorAssetLibrary.list_assets("/Game/StopSign/Textures", True):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if isinstance(asset, unreal.Texture):
            textures[asset.get_name()] = asset
    clean = make_material("M_StopSign", textures["NullSurface_Color"])
    bloody = make_material("M_StopSign_Bloody", textures["Null_1Surface_Color"])
    alternate = make_material("M_StopSign_Alt", textures["Null_2Surface_Color"])

    sign_index = 0
    for asset_path in sorted(unreal.EditorAssetLibrary.list_assets(MESH_PATH, True)):
        mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(mesh, unreal.StaticMesh):
            continue
        slots = mesh.get_editor_property("static_materials")
        names = []
        for slot in slots:
            names.append(str(slot.get_editor_property("material_slot_name")))
        bounds = mesh.get_bounding_box()
        log("{0} slots={1} bounds={2}".format(mesh.get_name(), ",".join(names), bounds))
        joined = " ".join(names).lower()
        material = None
        if "blood" in joined:
            material = bloody
        elif "null.2" in joined or "null_2" in joined:
            material = alternate
        elif mesh.get_name().startswith("Cylinder"):
            # The octagonal boards. Spread the three mirrored textures across them.
            material = (clean, bloody, alternate)[sign_index % 3]
            sign_index += 1
        if material is None:
            continue
        for index in range(len(slots)):
            mesh.set_material(index, material)
        unreal.EditorAssetLibrary.save_asset(mesh.get_path_name())
        log("assigned {0} -> {1}".format(mesh.get_name(), material.get_name()))

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


if __name__ == "__main__":
    main()
