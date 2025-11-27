# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import sys

from fusesoc import utils


class Generator:
    filesets = {}
    parameters = {}
    targets = {}

    def __init__(self, data=None, resolve_env_vars=False):
        if data is None:
            data = utils.yaml_fread(sys.argv[1], resolve_env_vars)

        self.config = data.get("parameters")
        self.files_root = data.get("files_root")
        self.vlnv = data.get("vlnv")

        # Edalize decide core_file dir. generator creates file
        self.core_file = self.vlnv.split(":")[2] + ".core"

    def add_files(self, files, fileset='rtl', targets=['default'], file_type='',
        logical_name=''):
        """TODO: Implement this function"""
        if not fileset in self.filesets:
            self.filesets[fileset] = []
    
        for f in files:
            file_entry = {'name': f}
            if file_type:
                file_entry['file_type'] = file_type
            if logical_name:
                file_entry['logical_name'] = logical_name
            if targets != ['default']:
                file_entry['targets'] = targets
        
            # Only add the file if it's not already in the fileset
            if file_entry not in self.filesets[fileset]:
                self.filesets[fileset].append(file_entry)

    def add_parameter(self, parameter, data={}, targets=["default"]):
        self.parameters[parameter] = data

        for target in targets:
            if not target in self.targets:
                self.targets[target] = {}
            if not "parameters" in self.targets[target]:
                self.targets[target]["parameters"] = []
            if not parameter in self.targets[target]["parameters"]:
                self.targets[target]["parameters"].append(parameter)

    def write(self):
        coredata = {
            "name": self.vlnv,
            "filesets": self.filesets,
            "parameters": self.parameters,
            "targets": self.targets,
        }
        return utils.yaml_fwrite(self.core_file, coredata, "CAPI=2:")
