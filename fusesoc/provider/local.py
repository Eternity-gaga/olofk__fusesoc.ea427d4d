# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os.path

from fusesoc.provider.provider import Provider

logger = logging.getLogger(__name__)


class Local(Provider):
    @staticmethod
    def init_library(library):
        """TODO: Implement this function"""
        if not os.path.exists(library['location']):
            logger.info("Directory {} does not exist. Creating it".format(library['location']))
            try:
                os.makedirs(library['location'])
                return True
            except OSError as e:
                logger.error("Failed to create directory {}: {}".format(library['location'], e))
                return False
        else:
            logger.info("Directory {} already exists".format(library['location']))
            return True

    def _checkout(self, local_dir):
        pass

    @staticmethod
    def update_library(library):
        pass
