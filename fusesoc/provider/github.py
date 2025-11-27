# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os.path
import sys
import tarfile

from fusesoc.provider.provider import Provider

_HAS_TAR_FILTER = hasattr(tarfile, "tar_filter")  # Requires Python 3.12

logger = logging.getLogger(__name__)

if sys.version_info[0] >= 3:
    import urllib.request as urllib
    from urllib.error import URLError
else:
    import urllib

    from urllib2 import URLError

URL = "https://github.com/{user}/{repo}/archive/{version}.tar.gz"


class Github(Provider):

    def _checkout(self, local_dir):
        """TODO: Implement this function"""
        user = self.config.get('user')
        repo = self.config.get('repo')
        version = self.config.get('version')
        
        if not all([user, repo, version]):
            raise RuntimeError('Missing required GitHub provider parameters (user, repo, version)')
            
        url = URL.format(user=user, repo=repo, version=version)
        archive = os.path.join(local_dir, os.path.basename(url))
        
        logger.info("Downloading {}/{}@{} to {}".format(user, repo, version, local_dir))
        
        try:
            urllib.urlretrieve(url, archive)
        except URLError as e:
            raise RuntimeError("Failed to download '{}'. '{}'".format(url, e.reason))
            
        try:
            with tarfile.open(archive, mode='r:gz') as tf:
                if _HAS_TAR_FILTER:
                    tf.extractall(local_dir, filter='data')
                else:
                    tf.extractall(local_dir)
        except tarfile.TarError as e:
            raise RuntimeError("Failed to extract '{}'. '{}'".format(archive, str(e)))
        finally:
            if os.path.exists(archive):
                os.remove(archive)
