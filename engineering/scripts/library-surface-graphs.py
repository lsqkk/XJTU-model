"""Record authored Blender surface sockets omitted by the USD material converter."""
import hashlib
from pathlib import Path
import re
import shutil

import bpy


class SurfaceGraphs:
    def __init__(self, output):
        self.images = {}
        self.output = output / "surface-maps"
        self.output.mkdir(exist_ok=True)
        self.missing = set()

    def image(self, image):
        if image is None:
            return None
        if image in self.images:
            return self.images[image]
        location = Path(bpy.path.abspath(image.filepath, library=image.library))
        packed = image.packed_file
        payload = packed.data if packed else None
        extension = location.suffix.lower()
        if payload:
            if payload.startswith(b"\x89PNG\r\n\x1a\n"):
                extension = ".png"
            elif payload.startswith(b"\xff\xd8\xff"):
                extension = ".jpg"
            elif payload[:4] == b"RIFF" and payload[8:12] == b"WEBP":
                extension = ".webp"
            elif payload.startswith(bytes((118, 47, 49, 1))):
                extension = ".exr"
            elif payload.startswith(b"BM"):
                extension = ".bmp"
        if extension not in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".exr"}:
            if image.file_format == "OPEN_EXR":
                extension = ".exr"
            elif image.file_format in {"PNG", "JPEG", "WEBP", "BMP"}:
                extension = "." + image.file_format.lower()
            else:
                self.missing.add(image.name)
                return None
        key = f"{image.library.filepath if image.library else ''}/{image.name}/{image.filepath}"
        suffix = hashlib.sha256(key.encode()).hexdigest()[:12]
        stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", location.stem).strip("-")[:48]
        name = f"{stem or 'map'}-{suffix}{extension}"
        result = {"path": f"surface-maps/{name}", "color": image.colorspace_settings.name.casefold().startswith("srgb")}
        target = self.output / name
        if payload:
            target.write_bytes(payload)
        elif location.is_file():
            shutil.copyfile(location, target)
        else:
            self.missing.add(image.name)
            return None
        self.images[image] = result
        return result

    @staticmethod
    def value(socket):
        if not hasattr(socket, "default_value"):
            return None
        value = socket.default_value
        if isinstance(value, (float, int, bool, str)):
            return value
        if hasattr(value, "__len__"):
            return list(value)
        return None

    def material(self, material):
        if not material.use_nodes:
            return None
        tree = material.node_tree
        output = next((node for node in tree.nodes if node.type == "OUTPUT_MATERIAL"
                       and node.is_active_output and node.target in {"ALL", "CYCLES"}), None)
        if output is None or not output.inputs["Surface"].is_linked:
            return None
        ids, nodes = {}, []

        def source_ref(node, socket, parents):
            if node.type == "GROUP" and node.node_tree:
                outlet = next((n for n in node.node_tree.nodes if n.type == "GROUP_OUTPUT"
                               and n.is_active_output), None)
                plug = next((port for port in outlet.inputs if port.identifier == socket.identifier), None) if outlet else None
                if plug is not None:
                    return socket_data(plug, parents + (node,))
            if node.type == "GROUP_INPUT" and parents:
                outer = next((port for port in parents[-1].inputs if port.identifier == socket.identifier), None)
                if outer is not None:
                    return socket_data(outer, parents[:-1])
            return {"link": visit(node, parents), "out": socket.name}

        def socket_data(socket, parents=()):
            if socket.is_linked:
                link = socket.links[0]
                if link.is_valid and not link.is_muted:
                    return {**source_ref(link.from_node, link.from_socket, parents), "socket": socket.type}
            return {"value": self.value(socket), "socket": socket.type}

        def visit(node, parents):
            key = (node, parents)
            if key in ids:
                return ids[key]
            index = len(nodes)
            ids[key] = index
            item = {"type": node.type}
            nodes.append(item)
            if node.mute:
                item["muted"] = {link.to_socket.name: link.from_socket.name for link in node.internal_links}
            item["inputs"] = [
                {"name": socket.name, **socket_data(socket, parents)} for socket in node.inputs if socket.enabled
            ]
            for key in ("operation", "blend_type", "data_type", "clamp_factor", "clamp_result", "use_clamp",
                        "use_alpha", "noise_dimensions", "normalize", "noise_type", "distribution", "interpolation", "interpolation_type",
                        "extension", "projection", "projection_blend", "vector_type", "invert", "uv_map", "layer_name",
                        "attribute_name", "mode", "clamp", "offset", "offset_frequency", "squash", "squash_frequency"):
                if hasattr(node, key):
                    value = getattr(node, key)
                    if isinstance(value, (str, float, int, bool)):
                        item[key] = value
            if node.type in {"TEX_IMAGE", "TEX_ENVIRONMENT"}:
                item["image"] = self.image(node.image)
            if node.type == "VALTORGB":
                ramp = node.color_ramp
                item["ramp"] = {"mode": ramp.interpolation, "space": ramp.color_mode,
                                "stops": [[stop.position, list(stop.color)] for stop in ramp.elements]}
            if node.type in {"RGB", "VALUE"}:
                item["value"] = self.value(node.outputs[0])
            return index

        root = socket_data(output.inputs["Surface"])
        return {"root": root, "nodes": nodes}
