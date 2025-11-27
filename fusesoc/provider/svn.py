# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging

from fusesoc.provider.provider import Provider
from fusesoc.utils import Launcher, cygpath, is_mingw

logger = logging.getLogger(__name__)


class Svn(Provider):
    def _checkout(self, local_dir):
        """Checkout code from SVN repository to local directory"""
        repo = self.config.get('repo')
        revision = self.config.get('revision')
    
        if not repo:
            raise RuntimeError("No repository URL specified for SVN provider")
    
        # Handle Windows paths if needed
        if is_mingw():
            local_dir = cygpath(local_dir)
            repo = cygpath(repo)
    
        # Build the SVN command
        cmd = ['svn', 'checkout']
        if revision:
            cmd += ['-r', str(revision)]
        cmd += [repo, local_dir]
    
        # Run the command
        logger.info("Checking out {} to {}".format(repo, local_dir))
        status = Launcher(cmd).run()
        if status != 0:
            raise RuntimeError("SVN checkout failed")
