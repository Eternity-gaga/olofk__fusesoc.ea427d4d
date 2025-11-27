import logging
import os

logger = logging.getLogger(__name__)


def flatten_vlnv(vlnv):
    return str(vlnv).lstrip(":").replace(":", "_").replace(".", "_")


class Splitlib:
    def run(self, edam, work_root):
        libdeps = {}

        libdeps.update(edam["flow_options"].get("library_dependencies", {}))

        edam["library_dependencies"] = libdeps
        return edam
