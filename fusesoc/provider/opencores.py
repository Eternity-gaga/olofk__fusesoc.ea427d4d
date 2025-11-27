# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import sys

from fusesoc.provider.provider import Provider
from fusesoc.utils import Launcher, cygpath, is_mingw

logger = logging.getLogger(__name__)

REPO_PATH = "http://opencores.org/ocsvn/{}/{}/{}"


class Opencores(Provider):

    def _checkout(self, local_dir):
        """Checkout code from OpenCores repository using SVN"""
        repo_name = self.config.get('repo_name')
        repo_root = self.config.get('repo_root')
        repo_path = self.config.get('repo_path', 'trunk')
        
        if not repo_name or not repo_root:
            raise RuntimeError("Missing required configuration for OpenCores provider. Need 'repo_name' and 'repo_root'")
        
        repo_url = REPO_PATH.format(repo_name, repo_root, repo_path)
        
        if is_mingw():
            repo_url = cygpath(repo_url)
            local_dir = cygpath(local_dir)
        
        # Use -q for quiet mode to reduce output
        args = ['svn', 'checkout', '-q', repo_url, local_dir]
        
        status = Launcher(args).run()
        if status != 0:
            raise RuntimeError("Failed to checkout OpenCores repository")
