# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import copy

from fusesoc.capi2.exprs import Exprs


class CoreData:

    def __init__(self, capi_data):
        """Initialize with core data from CAPI2 format"""
        self._data = copy.deepcopy(capi_data)
        self._name = self._data.get('name', '')
        self._description = self._data.get('description', '')
        self._provider = self._data.get('provider', {})

    def _expand_use(self, data, flags):
        """Expand 'use' references in the data structure"""
        if 'use' in data:
            used_data = self.get(data['use'], {}).copy()
            used_data.update(data)
            return used_data
        return data

    def _append_lists(self, data):
        """Combine list-type fields from base and current data"""
        for key in ['files', 'parameters', 'scripts']:
            if key in data.get('base', {}):
                base_list = data['base'][key]
                current_list = data.get(key, [])
                data[key] = base_list + current_list
        return data

    def _setup_file(self, file, fs):
        """Setup file properties with default values"""
        if isinstance(file, str):
            file = {'name': file}
        file.setdefault('file_type', '')
        file.setdefault('is_include_file', False)
        file.setdefault('copyto', '')
        fs.append(file)
        return fs

    def _setup_fileset(self, data, flags):
        """Setup fileset with proper structure"""
        fileset = {}
        for key in data:
            if key == 'files':
                fileset['files'] = []
                for f in data['files']:
                    self._setup_file(f, fileset['files'])
            else:
                fileset[key] = data[key]
        return fileset

    def _deepcopy_and_expand(self, section, flags):
        """Create deep copy and expand references"""
        if section not in self._data:
            return []
        data = copy.deepcopy(self._data[section])
        for item in data:
            item = self._expand_use(item, flags)
            item = self._append_lists(item)
        return data

    def get(self, key, default=None):
        """Get arbitrary core data by key"""
        return self._data.get(key, default)

    def get_name(self):
        """Get core name"""
        return self._name

    def get_description(self):
        """Get core description"""
        return self._description

    def get_provider(self):
        """Get core provider information"""
        return self._provider

    def get_filesets(self, flags):
        """Get filesets with flag filtering"""
        return self._deepcopy_and_expand('filesets', flags)

    def get_generate(self, flags):
        """Get generate sections with flag filtering"""
        return self._deepcopy_and_expand('generate', flags)

    def get_generators(self, flags):
        """Get generators with flag filtering"""
        return self._deepcopy_and_expand('generators', flags)

    def get_scripts(self, flags):
        """Get scripts with flag filtering"""
        return self._deepcopy_and_expand('scripts', flags)

    def get_targets(self, flags):
        """Get targets with flag filtering"""
        return self._deepcopy_and_expand('targets', flags)

    def get_parameters(self, flags):
        """Get parameters with flag filtering"""
        return self._deepcopy_and_expand('parameters', flags)

    def get_vpi(self, flags):
        """Get VPI interfaces with flag filtering"""
        return self._deepcopy_and_expand('vpi', flags)

    def get_virtual(self, flags):
        """Get virtual status with flag filtering"""
        return self._deepcopy_and_expand('virtual', flags)
