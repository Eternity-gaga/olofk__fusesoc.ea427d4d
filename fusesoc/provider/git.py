# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os.path
import shutil
import subprocess

from fusesoc.provider.provider import Provider
from fusesoc.utils import Launcher

logger = logging.getLogger(__name__)


class Git(Provider):
    @staticmethod
    def _checkout_library_version(library):
        git_args = ["-C", library.location, "checkout", "-q", library.sync_version]

        if library.sync_version:
            logger.info(
                "Checkout out {} at version {}".format(
                    library.name, library.sync_version
                )
            )
            Launcher("git", git_args).run()

    @staticmethod
    def init_library(library):
        logger.info(f"Cloning library into {library.location}")
        git_args = ["clone", library.sync_uri, library.location]
        try:
            Launcher("git", git_args).run()
            Git._checkout_library_version(library)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(str(e))

    @staticmethod
    def update_library(library):
        git_args = ["-C", library.location, "pull"]
        try:
            Git._checkout_library_version(library)
            Launcher("git", git_args).run()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(str(e))

    def _checkout(self, local_dir):
        """TODO: Implement this function"""
        if not os.path.exists(local_dir):
            logger.info(f"Cloning {self.url} into {local_dir}")
            git_args = ["clone", self.url, local_dir]
            try:
                Launcher("git", git_args).run()
            except subprocess.CalledProcessError as e:
                raise RuntimeError(str(e))
    
        if hasattr(self, 'version') and self.version:
            logger.info(f"Checking out {self.version} in {local_dir}")
            git_args = ["-C", local_dir, "checkout", "-q", self.version]
            try:
                Launcher("git", git_args).run()
            except subprocess.CalledProcessError as e:
                raise RuntimeError(str(e))
