import logging
import os

logger = logging.getLogger(__name__)


class Autotype:
    def run(self, edam, work_root):
        type_map = {
            ".c": "cSource",
            ".cpp": "cppSource",
            ".sv": "systemVerilogSource",
            ".tcl": "tclSource",
            ".v": "verilogSource",
            ".vlt": "vlt",
            ".xdc": "xdc",
        }
        return edam
