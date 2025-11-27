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
        """Initialize a local library by verifying its location exists"""
        if not os.path.exists(library['location']):
            raise OSError(f"Library location '{library['location']}' not found")
        logger.info(f"Initialized local library at {library['location']}")

    def _checkout(self, local_dir):
        """Verify the local library exists at the specified location"""
        if not os.path.exists(local_dir):
            raise OSError(f"Local library not found at {local_dir}")
        logger.info(f"Using local library at {local_dir}")
        return True

    @staticmethod
    def update_library(library):
        """No update needed for local libraries"""
        logger.info(f"Local library at {library['location']} not updated")
        return False
