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
        """Download and extract a GitHub repository archive to local_dir"""
        user = self.config.get("user")
        repo = self.config.get("repo")
        version = self.config.get("version")

        if not all([user, repo, version]):
            raise RuntimeError("Missing required GitHub provider parameters (user, repo, version)")

        url = URL.format(user=user, repo=repo, version=version)
        logger.info("Downloading from " + url)

        try:
            # Download the file
            response = urllib.urlopen(url)
            if response.getcode() != 200:
                raise RuntimeError(f"Failed to download {url}: HTTP {response.getcode()}")

            # Extract the tar.gz file
            with tarfile.open(fileobj=response, mode="r|gz") as tar:
                if _HAS_TAR_FILTER:
                    tar.extraction_filter = tarfile.tar_filter  # Security filter for Python 3.12+
                tar.extractall(path=local_dir)

            # GitHub archives have a top-level directory named repo-version, which we want to remove
            # by moving its contents to local_dir
            archive_root = os.path.join(local_dir, f"{repo}-{version}")
            if os.path.exists(archive_root):
                for item in os.listdir(archive_root):
                    os.rename(
                        os.path.join(archive_root, item),
                        os.path.join(local_dir, item),
                    )
                os.rmdir(archive_root)

        except URLError as e:
            raise RuntimeError(f"Failed to download {url}: {str(e)}")
        except tarfile.TarError as e:
            raise RuntimeError(f"Failed to extract archive: {str(e)}")
