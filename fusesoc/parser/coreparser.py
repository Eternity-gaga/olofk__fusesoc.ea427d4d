# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import fastjsonschema
import yaml

from fusesoc import utils


class CoreParser:

    def __init__(self, preamble, schema, version, resolve_env_vars=False,
        allow_additional_properties=False):
        """Initialize the core parser with schema and configuration"""
        self._preamble = preamble
        self._schema = schema
        self._version = version
        self._resolve_env_vars = resolve_env_vars
        self._allow_additional_properties = allow_additional_properties
        self._validator = None
        if not self._allow_additional_properties:
            self._set_additional_properties(self._schema, False)

    def _set_additional_properties(self, schema, val):
        """Recursively set additionalProperties in schema"""
        if isinstance(schema, dict):
            if 'additionalProperties' in schema:
                schema['additionalProperties'] = val
            for k, v in schema.items():
                self._set_additional_properties(v, val)
        elif isinstance(schema, list):
            for item in schema:
                self._set_additional_properties(item, val)

    def read(self, core_file, validate_core=True):
        """Read and parse a core file"""
        with open(core_file, 'r') as f:
            data = yaml.safe_load(f)
        
        if self._resolve_env_vars:
            data = utils.resolve_env_vars(data)
        
        if validate_core:
            self.validate(data)
        
        return data

    def write(self, core_file, capi_data, validate_core=True):
        """Write core data to a file"""
        if validate_core:
            self.validate(capi_data)
        
        with open(core_file, 'w') as f:
            if self._preamble:
                f.write(self._preamble + '\n')
            yaml.dump(capi_data, f, default_flow_style=False)

    def validate(self, capi_data):
        """Validate core data against schema"""
        if self._validator is None:
            self._validator = fastjsonschema.compile(self._schema)
        self._validator(capi_data)

    def get_version(self):
        """Get the schema version"""
        return self._version

    def get_preamble(self):
        """Get the preamble text"""
        return self._preamble

    def get_schema(self):
        """Get the schema"""
        return self._schema

    def get_allow_additional_properties(self):
        """Get whether additional properties are allowed"""
        return self._allow_additional_properties
