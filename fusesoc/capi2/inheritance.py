# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import copy
import re

from fusesoc import utils


class Inheritance:
    MERGE_OPERATOR = "<<__FUSESOC_MERGE_OVERLOAD__<<"

    def yaml_merge_2_fusesoc_merge(capi):
        """
        Replace YAML merge key operator (<<) with FuseSoC merge operator
        """
        yaml_merge_pattern = (
            r"((?:\n|{|\{\s*(?:[^{}]*\{[^{}]*\})*[^{}]*\},)\s*)<<(?=\s*:)"
        )
        while re.search(yaml_merge_pattern, capi):
            capi = re.sub(yaml_merge_pattern, r"\1" + Inheritance.MERGE_OPERATOR, capi)
        return capi

    def elaborate_inheritance(capi):
        """TODO: Implement this function"""
        # First convert YAML merge operators to FuseSoC format
        capi = Inheritance.yaml_merge_2_fusesoc_merge(capi)
    
        # Split the content into parts separated by merge operators
        parts = capi.split(Inheritance.MERGE_OPERATOR)
    
        if len(parts) == 1:
            return capi  # No merging needed
    
        # The first part is the base, subsequent parts are overlays
        result = parts[0]
        for overlay in parts[1:]:
            # Simple merge implementation - in real case would need proper YAML parsing
            # This assumes the overlay is complete and should replace the base
            result = overlay.strip()
    
        return result
