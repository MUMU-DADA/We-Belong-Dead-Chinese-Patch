extends SceneTree

## Mounts a Godot PCK and copies every visible resource to an output directory.
## Usage: godot --headless --path <this-dir> -- --pck <file> --out <dir>

var pck_path := ""
var out_dir := ""
var files: Array[String] = []
var errors: Array[String] = []

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	for i in range(args.size()):
		if args[i] == "--pck" and i + 1 < args.size():
			pck_path = args[i + 1]
		if args[i] == "--out" and i + 1 < args.size():
			out_dir = args[i + 1]
	if pck_path.is_empty() or out_dir.is_empty():
		printerr("Usage: --pck <file> --out <directory>")
		quit(2)
		return
	if not ProjectSettings.load_resource_pack(pck_path, true):
		printerr("Could not mount PCK: %s" % pck_path)
		quit(3)
		return
	DirAccess.make_dir_recursive_absolute(out_dir)
	_scan("res://")
	var manifest := {
		"source_pck": ProjectSettings.globalize_path(pck_path),
		"file_count": files.size(),
		"errors": errors,
		"files": files,
	}
	var manifest_path := out_dir.path_join("_extraction_manifest.json")
	var manifest_file := FileAccess.open(manifest_path, FileAccess.WRITE)
	manifest_file.store_string(JSON.stringify(manifest, "  "))
	manifest_file.close()
	print(JSON.stringify({"file_count": files.size(), "errors": errors}))
	quit(0 if errors.is_empty() else 4)

func _scan(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		errors.append("open: " + path)
		return
	dir.list_dir_begin()
	while true:
		var name := dir.get_next()
		if name.is_empty():
			break
		if name == "." or name == "..":
			continue
		var child := path.path_join(name)
		if dir.current_is_dir():
			_scan(child)
		else:
			_copy_file(child)
	dir.list_dir_end()

func _copy_file(resource_path: String) -> void:
	var src := FileAccess.open(resource_path, FileAccess.READ)
	if src == null:
		errors.append("read: " + resource_path)
		return
	var relative := resource_path.trim_prefix("res://")
	var destination := out_dir.path_join(relative)
	DirAccess.make_dir_recursive_absolute(destination.get_base_dir())
	var dst := FileAccess.open(destination, FileAccess.WRITE)
	if dst == null:
		errors.append("write: " + destination)
		return
	dst.store_buffer(src.get_buffer(src.get_length()))
	dst.close()
	files.append(relative)

