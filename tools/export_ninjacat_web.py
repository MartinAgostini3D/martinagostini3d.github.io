import bpy
import numpy as np


OUTPUT = r"C:\Users\marti\Documents\Codex\2026-12-22\new-chat-3\work\website\assets\models\ninjacat.glb"
MODEL_OBJECTS = {
    "Body_Low.001",
    "Eyes_L.001",
    "Eyes_R.001",
    "Hakama_Low.001",
    "Kimono_Low.001",
    "Obi_Low.001",
    "Shoes_Low.001",
    "Shoes_Low.002",
    "Socks_Low.001",
    "Socks_Low.002",
    "katana_low.001",
    "Funda_Low.001",
}


bpy.context.scene.frame_set(1)
for scene_object in bpy.context.scene.objects:
    scene_object.select_set(False)

missing = MODEL_OBJECTS.difference(bpy.data.objects.keys())
if missing:
    raise RuntimeError(f"Missing NinjaCat objects: {sorted(missing)}")

for name in MODEL_OBJECTS:
    bpy.data.objects[name].select_set(True)

# Work on Blender's in-memory copy only. The source .blend is never saved.
# 1K WebP textures are enough for the on-page viewer and keep the first load sane.
for image in bpy.data.images:
    if image.type != "IMAGE" or not image.has_data:
        continue
    width, height = image.size
    longest = max(width, height)
    if longest > 1024:
        scale = 1024 / longest
        image.scale(max(1, round(width * scale)), max(1, round(height * scale)))


def image_node_by_suffix(material, suffix):
    for node in material.node_tree.nodes:
        if node.type != "TEX_IMAGE" or not node.image:
            continue
        if suffix.lower() in node.image.name.lower():
            return node
    raise RuntimeError(f"{material.name}: missing texture {suffix}")


def pixels_as_array(image):
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape((-1, 4))


def prepare_gltf_material(material):
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    principled = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    albedo = image_node_by_suffix(material, "_Albedo")
    metallic = image_node_by_suffix(material, "_Metallic")
    normal = image_node_by_suffix(material, "_Normal")

    width, height = metallic.image.size
    metal_pixels = pixels_as_array(metallic.image)
    packed_pixels = np.ones_like(metal_pixels)
    packed_pixels[:, 0] = 1.0
    packed_pixels[:, 1] = 1.0 - metal_pixels[:, 3]
    packed_pixels[:, 2] = metal_pixels[:, 0]

    packed = bpy.data.images.new(
        f"{material.name}_ORM_Web",
        width=width,
        height=height,
        alpha=False,
    )
    packed.colorspace_settings.name = "Non-Color"
    packed.pixels.foreach_set(packed_pixels.ravel())
    packed.pack()

    orm = nodes.new("ShaderNodeTexImage")
    orm.name = "Web ORM"
    orm.image = packed
    separate = nodes.new("ShaderNodeSeparateColor")
    separate.name = "Web ORM Channels"
    normal_map = next(
        node
        for node in nodes
        if node.type == "NORMAL_MAP" and node.outputs["Normal"].is_linked
    )

    for socket_name in ("Base Color", "Metallic", "Roughness", "Normal"):
        socket = principled.inputs[socket_name]
        for link in list(socket.links):
            links.remove(link)

    links.new(albedo.outputs["Color"], principled.inputs["Base Color"])
    links.new(orm.outputs["Color"], separate.inputs["Color"])
    links.new(separate.outputs["Blue"], principled.inputs["Metallic"])
    links.new(separate.outputs["Green"], principled.inputs["Roughness"])
    links.new(normal.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], principled.inputs["Normal"])


model_materials = {
    slot.material
    for name in MODEL_OBJECTS
    for slot in bpy.data.objects[name].material_slots
    if slot.material and slot.material.use_nodes
}
for model_material in model_materials:
    prepare_gltf_material(model_material)

bpy.context.view_layer.objects.active = bpy.data.objects["Body_Low.001"]
bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_animations=False,
    export_materials="EXPORT",
    export_image_format="WEBP",
    export_image_quality=82,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
    export_texcoords=True,
    export_normals=True,
    export_tangents=True,
    export_yup=True,
)

print(f"NINJACAT_WEB_EXPORT={OUTPUT}")
