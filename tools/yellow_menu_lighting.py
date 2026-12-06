"""Make the menu ceiling lights yellow and stop the room clipping to white."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\menu_lights_yellow.log"


def log(message):
    unreal.log("[MenuLightYellow] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # Warm fluorescent yellow, not white.
    color = unreal.Color(r=255, g=220, b=145, a=255)
    tuned = 0
    for actor in actors.get_all_level_actors():
        if not isinstance(actor, unreal.RectLight):
            continue
        component = actor.get_component_by_class(unreal.RectLightComponent)
        component.set_editor_property("light_color", color)
        component.set_editor_property("intensity", 2100.0)
        component.set_editor_property("attenuation_radius", 520.0)
        component.set_editor_property("indirect_lighting_intensity", 1.5)
        component.set_editor_property("specular_scale", 0.15)
        tuned += 1
        log("{0} color={1} intensity={2}".format(
            actor.get_actor_label(),
            component.get_editor_property("light_color"),
            component.get_editor_property("intensity")))

    for actor in actors.get_all_level_actors():
        if actor.get_actor_label() != "MenuExposure":
            continue
        settings = actor.get_editor_property("settings")
        settings.set_editor_property("override_auto_exposure_method", True)
        settings.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
        settings.set_editor_property("override_auto_exposure_bias", True)
        settings.set_editor_property("auto_exposure_bias", -0.15)
        actor.set_editor_property("settings", settings)
        log("bias -0.15")

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    log("tuned {0} saved".format(tuned))


if __name__ == "__main__":
    main()
