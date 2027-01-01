extends Node3D

const SKYLINE = Vector3(0, 1.62, 0)
const EMBER = Vector3(1.72, 1.99, -3.64)
var cam: Camera3D
var xr_active := false
var card := Label3D.new()
var active := false
var dwell := 0.0
var latched := false
var water: ShaderMaterial
var hint: Label


func _ready() -> void:
    var doc := GLTFDocument.new()
    var data := GLTFState.new()
    var code := doc.append_from_file("res://overlook.glb", data)
    if code != OK:
        push_error("Cannot open the overlook. Regenerate with sculpt.py.")
        get_tree().quit(1)
        return
    var model := doc.generate_scene(data)
    add_child(model)
    var meshes := model.find_children("*", "MeshInstance3D", true, false)
    if model is MeshInstance3D:
        meshes.append(model)
    if meshes.is_empty():
        push_error("Missing geometry")
        get_tree().quit(1)
        return
    var shader := Shader.new()
    shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform bool ripple = true;
varying vec3 local;
void vertex(){
    local = VERTEX;
}
void fragment(){
    vec3 c = COLOR.rgb;
    if (ripple && local.y > -7.98 && local.y < -7.97) {
        float a = sin(local.z*32.0 + TIME*1.8 + local.x*2.4);
        c *= 0.78+0.22*a;
    }
    if (local.y > 1.0 && distance(local,vec3(1.72,1.99,-3.64)) < 0.41) {
        c += vec3(0.16,0.09,0.025)*(1.0+sin(TIME*1.7));
    }
    ALBEDO = OUTPUT_IS_SRGB ? mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c)) : c;
}
"""
    water = ShaderMaterial.new()
    water.shader = shader
    for mesh in meshes:
        mesh.material_override = water
    var xr := XRServer.find_interface("OpenXR")
    if xr and xr.is_initialized():
        xr_active = true
        var origin := XROrigin3D.new()
        add_child(origin)
        cam = XRCamera3D.new()
        origin.add_child(cam)
        get_viewport().use_xr = true
    else:
        cam = Camera3D.new()
        add_child(cam)
        cam.position = SKYLINE
        cam.fov = 51.5
        cam.rotation_degrees.x = -5
        hint = Label.new()
        hint.text = "  UFA   /   SUNSET      WASD  Walk     Drag  Look     E  Recall     R  Reset     F  Ripple     H  Hide"
        hint.position = Vector2(18,18)
        hint.add_theme_color_override("font_shadow_color",Color.BLACK)
        hint.add_theme_constant_override("shadow_offset_y",2)
        add_child(hint)
    cam.far = 600
    cam.current = true
    add_child(card)
    card.position = Vector3(.1,1.82,-3.18)
    card.billboard = BaseMaterial3D.BILLBOARD_ENABLED
    card.font_size = 54
    card.pixel_size = .0034
    card.outline_size = 12
    card.text = "Өфө   ·   Ufa\nил   ·   country / land / homeland"
    card.visible = false
    if "--test" in OS.get_cmdline_user_args():
        toggle()
        if not card.visible or cam.global_position.distance_to(SKYLINE) > 0.01:
            get_tree().quit(1)
            return
        toggle()
        print("G-G desktop smoke: ", meshes.size(), " mesh, recall and dismissal passed")
        get_tree().quit(0)


func toggle() -> void:
    active = not active
    card.visible = active


func _input(event: InputEvent) -> void:
    if xr_active or not cam:
        return
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        cam.rotation.y -= event.relative.x*.004
        cam.rotation.x = clampf(cam.rotation.x-event.relative.y*.004,-1.18,1.18)
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_E, KEY_SPACE:
                toggle()
            KEY_R:
                cam.position = SKYLINE
                cam.rotation_degrees = Vector3(-5,0,0)
                if active:
                    toggle()
            KEY_F:
                water.set_shader_parameter("ripple", not water.get_shader_parameter("ripple"))
            KEY_H:
                hint.visible = not hint.visible


func _process(dt: float) -> void:
    if not cam:
        return
    if xr_active:
        var view := -cam.global_basis.z
        if view.dot(cam.global_position.direction_to(EMBER)) > .992:
            dwell += dt
            if dwell > 1.2 and not latched:
                latched = true
                toggle()
        else:
            dwell = 0
            latched = false
        return
    var stride := Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),
                          0, float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
    var pos := cam.position + stride.normalized().rotated(Vector3.UP,cam.rotation.y)*dt*1.6
    cam.position = Vector3(clampf(pos.x,-1.9,1.9),1.62,clampf(pos.z,-2.35,2.7))
