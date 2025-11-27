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
        """Checkout specific version of a git library"""
        logger.debug("Checking out version %s of library %s" % (library['version'], library['name']))
        try:
            Launcher('git', 'checkout', library['version'],
                    cwd=library['location']).run()
        except subprocess.CalledProcessError as e:
            raise RuntimeError("Failed to checkout version {} in library {}. {}".format(
                library['version'], library['name'], str(e)))

    @staticmethod
    def init_library(library):
        """Initialize a new git library by cloning it"""
        logger.info("Cloning library %s" % library['name'])
        try:
            Launcher('git', 'clone', library['sync-uri'], library['location']).run()
        except subprocess.CalledProcessError as e:
            raise RuntimeError("Failed to initialize library {}. {}".format(
                library['name'], str(e)))

    @staticmethod
    def update_library(library):
        """Update an existing git library by pulling changes"""
        logger.info("Updating library %s" % library['name'])
        try:
            Launcher('git', 'pull', cwd=library['location']).run()
        except subprocess.CalledProcessError as e:
            raise RuntimeError("Failed to update library {}. {}".format(
                library['name'], str(e)))

    def _checkout(self, local_dir):
        """Checkout the core from git repository"""
        if os.path.exists(local_dir):
            logger.debug("Found local copy in %s. Updating" % local_dir)
            self.update()
        else:
            logger.info("Cloning from %s to %s" % (self.config['repo'], local_dir))
            try:
                Launcher('git', 'clone', self.config['repo'], local_dir).run()
            except subprocess.CalledProcessError as e:
                raise RuntimeError("Failed to clone from {}. {}".format(
                    self.config['repo'], str(e)))
        if 'version' in self.config:
            logger.debug("Checking out version %s" % self.config['version'])
            try:
                Launcher('git', 'checkout', self.config['version'],
                        cwd=local_dir).run()
            except subprocess.CalledProcessError as e:
                raise RuntimeError("Failed to checkout version {}. {}".format(
                    self.config['version'], str(e)))
