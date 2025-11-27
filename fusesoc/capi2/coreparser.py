# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

# FIXME: Read schema from file or internet instead
from fusesoc.capi2.json_schema import capi2_schema
from fusesoc.parser.coreparser import CoreParser


class Core2Parser(CoreParser):

    def __init__(self, resolve_env_vars=False, allow_additional_properties=
        False):
        """TODO: Implement this function"""
        super().__init__()
        self.resolve_env_vars = resolve_env_vars
        self.allow_additional_properties = allow_additional_properties
        self.schema = capi2_schema
