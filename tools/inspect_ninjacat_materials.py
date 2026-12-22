import bpy


OBJECT_NAMES = {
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


materials = {}
for object_name in sorted(OBJECT_NAMES):
    obj = bpy.data.objects[object_name]
    for slot in obj.material_slots:
        if slot.material:
            materials[slot.material.name] = slot.material

for material_name, material in sorted(materials.items()):
    print(f"MATERIAL_BEGIN|{material_name}")
    if not material.use_nodes:
        print("NO_NODES")
        continue
    for node in material.node_tree.nodes:
        if node.type == "TEX_IMAGE":
            image = node.image
            print(
                "IMAGE|{}|{}|{}|{}".format(
                    node.name,
                    image.name if image else "NONE",
                    image.filepath if image else "NONE",
                    image.colorspace_settings.name if image else "NONE",
                )
            )
        elif node.type == "BSDF_PRINCIPLED":
            print(f"PRINCIPLED|{node.name}")
            for input_name in ("Base Color", "Metallic", "Roughness", "Alpha", "Normal"):
                socket = node.inputs.get(input_name)
                if not socket:
                    continue
                source = socket.links[0].from_node.name if socket.is_linked else "UNLINKED"
                print(f"INPUT|{input_name}|{source}|{socket.default_value}")
    for link in material.node_tree.links:
        print(
            "LINK|{}|{}|{}|{}".format(
                link.from_node.name,
                link.from_socket.name,
                link.to_node.name,
                link.to_socket.name,
            )
        )
    print(f"MATERIAL_END|{material_name}")
