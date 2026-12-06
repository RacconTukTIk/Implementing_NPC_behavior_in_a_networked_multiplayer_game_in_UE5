"""Soften the menu lights into pools under the ceiling panels."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\menu_lights_tune.log"


def log(message):
    unreal.log("[MenuLightTune] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    tuned = 0
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.RectLight):
            component = actor.get_component_by_class(unreal.RectLightComponent)
            component.set_editor_property("intensity", 4200.0)
            component.set_editor_property("attenuation_radius", 380.0)
            component.set_editor_property("source_width", 90.0)
            component.set_editor_property("source_height", 55.0)
            component.set_editor_property("indirect_lighting_intensity", 1.15)
            tuned += 1
        if actor.get_actor_label() == "MenuExposure":
            settings = actor.get_editor_property("settings")
            settings.set_editor_property("auto_exposure_bias", 0.15)
            actor.set_editor_property("settings", settings)
            log("bias 0.15")
    log("tuned {0}".format(tuned))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    log("saved")


if __name__ == "__main__":
    main()
