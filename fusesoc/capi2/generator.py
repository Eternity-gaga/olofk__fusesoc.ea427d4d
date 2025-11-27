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
        """Initialize the Generator with optional data and environment variable resolution"""
        if data is not None:
            if 'filesets' in data:
                self.filesets = data['filesets']
            if 'parameters' in data:
                self.parameters = data['parameters']
            if 'targets' in data:
                self.targets = data['targets']
        self.resolve_env_vars = resolve_env_vars

    def add_files(self, files, fileset='rtl', targets=['default'],
        file_type='', logical_name=''):
        """Add files to a fileset with optional targets, file type and logical name"""
        if fileset not in self.filesets:
            self.filesets[fileset] = []
        
        if not isinstance(files, list):
            files = [files]
            
        for f in files:
            file_dict = {'name': f}
            if file_type:
                file_dict['file_type'] = file_type
            if logical_name:
                file_dict['logical_name'] = logical_name
            self.filesets[fileset].append(file_dict)
            
        for target in targets:
            if target not in self.targets:
                self.targets[target] = {'filesets': []}
            if fileset not in self.targets[target]['filesets']:
                self.targets[target]['filesets'].append(fileset)

    def add_parameter(self, parameter, data={}, targets=['default']):
        """Add a parameter with associated data to specified targets"""
        self.parameters[parameter] = data
        for target in targets:
            if target not in self.targets:
                self.targets[target] = {'parameters': []}
            if 'parameters' not in self.targets[target]:
                self.targets[target]['parameters'] = []
            if parameter not in self.targets[target]['parameters']:
                self.targets[target]['parameters'].append(parameter)

    def write(self):
        """Return the current configuration state"""
        return {
            'filesets': self.filesets,
            'parameters': self.parameters,
            'targets': self.targets
        }
