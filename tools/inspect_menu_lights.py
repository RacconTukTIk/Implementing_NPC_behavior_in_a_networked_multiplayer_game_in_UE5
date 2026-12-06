"""Dump lights and exposure on the open menu level."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\menu_lights.log"


def log(message):
    unreal.log("[MenuLights] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        classes = (
            unreal.Light,
            unreal.SkyLight,
            unreal.SkyAtmosphere,
            unreal.ExponentialHeightFog,
            unreal.PostProcessVolume,
            unreal.VolumetricCloud,
            unreal.DirectionalLight,
        )
        interesting = isinstance(actor, classes) or "Light" in actor.get_class().get_name()
        if not interesting and "Light_Panel" not in actor.get_actor_label():
            continue
        log("{0} class={1} loc={2}".format(
            actor.get_actor_label(), actor.get_class().get_name(), actor.get_actor_location()))
        if isinstance(actor, unreal.Light):
            component = actor.get_component_by_class(unreal.LightComponent)
            if component:
                log("  intensity={0} color={1} mobility={2} cast={3}".format(
                    component.get_editor_property("intensity"),
                    component.get_editor_property("light_color"),
                    component.get_editor_property("mobility"),
                    component.get_editor_property("cast_shadows")))
        if isinstance(actor, unreal.SkyLight):
            component = actor.get_component_by_class(unreal.SkyLightComponent)
            log("  sky intensity={0} source={1} color={2}".format(
                component.get_editor_property("intensity"),
                component.get_editor_property("source_type"),
                component.get_editor_property("light_color")))
        if isinstance(actor, unreal.PostProcessVolume):
            settings = actor.get_editor_property("settings")
            log("  unbound={0} priority={1} exposure={2} bias={3} min={4} max={5}".format(
                actor.get_editor_property("unbound"),
                actor.get_editor_property("priority"),
                settings.get_editor_property("auto_exposure_method"),
                settings.get_editor_property("auto_exposure_bias"),
                settings.get_editor_property("auto_exposure_min_brightness"),
                settings.get_editor_property("auto_exposure_max_brightness")))

    material = unreal.load_asset("/Game/Backrooms/Materials/M_Backrooms_Main")
    log("material " + str(material))
    if material:
        log("  shading=" + str(material.get_editor_property("shading_model")))


if __name__ == "__main__":
    main()
