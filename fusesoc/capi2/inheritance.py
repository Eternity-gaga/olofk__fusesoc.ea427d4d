# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import copy
import re

from fusesoc import utils


class Inheritance:
    MERGE_OPERATOR = '<<__FUSESOC_MERGE_OVERLOAD__<<'

    def yaml_merge_2_fusesoc_merge(capi):
        """
        Replace YAML merge key operator (<<) with FuseSoC merge operator
        """
        if isinstance(capi, dict):
            new_dict = {}
            for key, value in capi.items():
                if key == '<<':
                    new_dict[Inheritance.MERGE_OPERATOR] = yaml_merge_2_fusesoc_merge(value)
                else:
                    new_dict[key] = yaml_merge_2_fusesoc_merge(value)
            return new_dict
        elif isinstance(capi, list):
            return [yaml_merge_2_fusesoc_merge(item) for item in capi]
        else:
            return capi

    def elaborate_inheritance(capi):
        """TODO: Implement this function"""
        if isinstance(capi, dict):
            result = {}
            for key, value in capi.items():
                if key == Inheritance.MERGE_OPERATOR:
                    base = elaborate_inheritance(value)
                    result = utils.merge_dict(result, base)
                else:
                    result[key] = elaborate_inheritance(value)
            return result
        elif isinstance(capi, list):
            return [elaborate_inheritance(item) for item in capi]
        else:
            return capi
