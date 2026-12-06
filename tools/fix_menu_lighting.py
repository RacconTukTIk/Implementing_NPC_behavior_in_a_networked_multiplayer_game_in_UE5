"""Light the menu room from the ceiling panels instead of a flat wash."""

import unreal

LOG_PATH = r"D:\GitHub\Developing_a_multiplayer_game_in_UE5\CoopHorror\Saved\menu_lights_fix.log"


def log(message):
    unreal.log("[MenuLightFix] " + message)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def set_prop(obj, name, value):
    obj.set_editor_property(name, value)


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("start\n")

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    existing = [
        actor for actor in actors.get_all_level_actors()
        if actor.actor_has_tag("MenuFluorescent") or actor.actor_has_tag("MenuExposure")
    ]
    for actor in existing:
        actors.destroy_actor(actor)
    log("removed {0} previous menu lights".format(len(existing)))

    panels = []
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor) and actor.get_actor_label().startswith("Light_Panel"):
            panels.append(actor)
    log("panels {0}".format(len(panels)))

    color = unreal.Color(r=255, g=246, b=228, a=255)
    created = 0
    for panel in panels:
        origin, extent = panel.get_actor_bounds(False)
        width = max(extent.x, extent.y) * 1.6
        height = min(max(extent.x, 10.0), max(extent.y, 10.0)) * 1.6
        location = unreal.Vector(origin.x, origin.y, origin.z - extent.z - 2.0)
        rotation = unreal.Rotator(pitch=-90.0, yaw=0.0, roll=0.0)
        light = actors.spawn_actor_from_class(unreal.RectLight, location, rotation)
        light.set_actor_label("Fluorescent_" + panel.get_actor_label())
        light.tags.append("MenuFluorescent")
        component = light.get_component_by_class(unreal.RectLightComponent)
        set_prop(component, "mobility", unreal.ComponentMobility.MOVABLE)
        set_prop(component, "intensity", 2800.0)
        set_prop(component, "light_color", color)
        set_prop(component, "source_width", max(width, 40.0))
        set_prop(component, "source_height", max(height, 40.0))
        set_prop(component, "attenuation_radius", 550.0)
        set_prop(component, "cast_shadows", True)
        set_prop(component, "indirect_lighting_intensity", 1.4)
        set_prop(component, "specular_scale", 0.35)
        set_prop(component, "volumetric_scattering_intensity", 0.15)
        created += 1
        log("light {0} at {1} size {2:.0f}x{3:.0f}".format(
            light.get_actor_label(), location, width, height))

    volume = actors.spawn_actor_from_class(
        unreal.PostProcessVolume, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator())
    volume.set_actor_label("MenuExposure")
    volume.tags.append("MenuExposure")
    set_prop(volume, "unbound", True)
    set_prop(volume, "priority", 10.0)
    settings = volume.get_editor_property("settings")
    set_prop(settings, "override_auto_exposure_method", True)
    set_prop(settings, "auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    set_prop(settings, "override_auto_exposure_bias", True)
    set_prop(settings, "auto_exposure_bias", 0.8)
    set_prop(volume, "settings", settings)
    log("exposure locked, lights {0}".format(created))

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    log("saved")


if __name__ == "__main__":
    main()
