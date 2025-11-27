# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os.path
import shutil
import sys
import tarfile
import zipfile

logger = logging.getLogger(__name__)

if sys.version_info[0] >= 3:
    import urllib.request as urllib
    from urllib.error import HTTPError, URLError
else:
    import urllib
    from urllib2 import URLError
    from urllib2 import HTTPError

from fusesoc.provider.provider import Provider

_HAS_TAR_FILTER = hasattr(tarfile, "tar_filter")  # Requires Python 3.12


class Url(Provider):
    def _checkout(self, local_dir):
        """TODO: Implement this function"""
        if not os.path.exists(local_dir):
            os.makedirs(local_dir)

        url = self.config.get('url')
        if not url:
            raise RuntimeError("No url specified in provider config")

        try:
            # Download the file
            filename = os.path.basename(url)
            temp_file = os.path.join(local_dir, filename)
        
            logger.info("Downloading {}".format(url))
            if sys.version_info[0] >= 3:
                urllib.urlretrieve(url, temp_file)
            else:
                f = urllib.urlopen(url)
                with open(temp_file, "wb") as local_file:
                    local_file.write(f.read())

            # Extract the file
            if tarfile.is_tarfile(temp_file):
                logger.info("Extracting tar file")
                with tarfile.open(temp_file) as t:
                    if _HAS_TAR_FILTER:
                        t.extraction_filter = tarfile.tar_filter
                    t.extractall(local_dir)
            elif zipfile.is_zipfile(temp_file):
                logger.info("Extracting zip file")
                with zipfile.ZipFile(temp_file) as z:
                    z.extractall(local_dir)
            else:
                raise RuntimeError("Unknown file format. Only tar and zip files are supported")

            # Clean up
            os.remove(temp_file)

        except (HTTPError, URLError) as e:
            raise RuntimeError("Failed to download {}: {}".format(url, str(e)))
        except Exception as e:
            if os.path.exists(temp_file):
                os.remove(temp_file)
            raise RuntimeError("Failed to extract {}: {}".format(url, str(e)))
