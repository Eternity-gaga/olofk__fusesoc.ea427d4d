import logging
import os

logger = logging.getLogger(__name__)


def flatten_vlnv(vlnv):
    """Convert a VLNV identifier to a flattened string format.
    
    Args:
        vlnv: The VLNV identifier which can be a string, dict, list, or tuple.
              Examples:
              - String: "vendor:library:name:version"
              - Dict: {"vendor": "v", "library": "l", "name": "n", "version": "ver"}
              - List/Tuple: ["v", "l", "n", "ver"]
    
    Returns:
        str: The flattened VLNV string (components joined by underscores)
    """
    if isinstance(vlnv, str):
        return vlnv.replace(':', '_')
    elif isinstance(vlnv, dict):
        return f"{vlnv.get('vendor', '')}_{vlnv.get('library', '')}_{vlnv.get('name', '')}_{vlnv.get('version', '')}"
    elif isinstance(vlnv, (list, tuple)):
        return '_'.join(str(x) for x in vlnv)
    else:
        return str(vlnv).replace(':', '_')


class Splitlib:
    def run(self, edam, work_root):
        libdeps = {}
        for k, v in edam["dependencies"].items():
            libdeps[flatten_vlnv(k)] = [flatten_vlnv(x) for x in v]

        libdeps.update(edam["flow_options"].get("library_dependencies", {}))

        edam["library_dependencies"] = libdeps
        for f in edam["files"]:
            if not "logical_name" in f:
                f["logical_name"] = flatten_vlnv(f["core"])
        return edam
