# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os

from fusesoc.provider.provider import get_provider

logger = logging.getLogger(__name__)


class Library:
    def __init__(
        self,
        name,
        location,
        sync_type=None,
        sync_uri=None,
        sync_version=None,
        auto_sync=True,
    ):
        if sync_type and not sync_type in ["local", "git"]:
            raise ValueError(
                "Library {} ({}) Invalid sync-type '{}'".format(
                    name, location, sync_type
                )
            )

        if sync_type in ["git"]:
            if not sync_uri:
                raise ValueError(
                    "Library {} ({}) sync-uri must be set when using sync_type 'git'".format(
                        name, location
                    )
                )

        self.name = name
        self.location = location
        self.sync_type = sync_type or "local"
        self.sync_uri = sync_uri
        self.sync_version = sync_version
        self.auto_sync = auto_sync

    def update(self, force=False):
        """Update the library contents from its source"""
        if not self.auto_sync and not force:
            logger.debug(f"Skipping library {self.name} (auto_sync disabled)")
            return

        if not os.path.exists(self.location):
            os.makedirs(self.location)

        if self.sync_type == "local":
            if not os.path.exists(self.sync_uri):
                raise RuntimeError(
                    f"Local library {self.name} path {self.sync_uri} does not exist"
                )
            logger.debug(f"Library {self.name} is local. Nothing to update")
        else:
            provider = get_provider(self.sync_type)
            provider.update_library(
                library_name=self.name,
                library_path=self.location,
                library_sync_uri=self.sync_uri,
                library_version=self.sync_version,
            )


class LibraryManager:

    def __init__(self, library_root):
        """Initialize the library manager with a root directory for libraries"""
        self.library_root = library_root
        self.libraries = {}

    def add_library(self, library):
        """Add a library to the manager"""
        if library.name in self.libraries:
            raise ValueError(f"Library {library.name} already exists")
        self.libraries[library.name] = library

    def get_library(self, value, key='name'):
        """Get a library by searching for a specific attribute value"""
        if key == 'name':
            return self.libraries.get(value)
        else:
            for library in self.libraries.values():
                if getattr(library, key, None) == value:
                    return library
            return None

    def get_libraries(self):
        """Get all libraries as a dictionary"""
        return self.libraries

    def update(self, library_names):
        """Update specified libraries or all libraries if none specified"""
        if library_names:
            for name in library_names:
                if name in self.libraries:
                    self.libraries[name].update()
                else:
                    logger.warning(f"Library {name} not found")
        else:
            for library in self.libraries.values():
                library.update()
