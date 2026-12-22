import bpy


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
