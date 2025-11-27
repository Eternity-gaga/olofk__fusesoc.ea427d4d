# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os
from importlib import import_module

from fusesoc.config import Config
from fusesoc.coremanager import CoreManager, DependencyError
from fusesoc.edalizer import Edalizer
from fusesoc.librarymanager import Library, LibraryManager
from fusesoc.utils import Launcher, setup_logging, yaml_fread
from fusesoc.vlnv import Vlnv

try:
    from edalize.edatool import get_edatool
except ImportError:
    from edalize import get_edatool

logger = logging.getLogger(__name__)


class Fusesoc:

    def __init__(self, config):
        """Initialize Fusesoc with configuration"""
        self.config = config
        self.core_manager = CoreManager()
        self.library_manager = LibraryManager()
        self._register_libraries()

    def _register_libraries(self):
        """Register libraries from configuration"""
        for library in self.config.libraries:
            self.library_manager.add_library(library)

    @staticmethod
    def init_logging(verbose, monochrome, log_file=None):
        """
        Call before instantiation of fusesoc.Fusesoc or fusesoc.Config classes if logging is required.
        """
        setup_logging(verbose, monochrome, log_file)

    def add_library(self, library):
        """Add a library to the manager"""
        self.library_manager.add_library(library)

    def get_library(self, library_name):
        """Get a library by name"""
        return self.library_manager.get_library(library_name)

    def update_libraries(self, library_names):
        """Update specified libraries or all if none specified"""
        if library_names:
            for name in library_names:
                library = self.get_library(name)
                library.sync()
        else:
            for library in self.library_manager.get_libraries():
                library.sync()

    def get_libraries(self):
        """Get all libraries"""
        return self.library_manager.get_libraries()

    def get_core(self, name):
        """Get a core by name"""
        return self.core_manager.get_core(name)

    def get_cores(self):
        """Get all cores"""
        return self.core_manager.get_cores()

    def find_cores(self, library):
        """Find cores in a library"""
        return self.core_manager.find_cores(library)

    def get_generators(self):
        """Get all generators"""
        return self.core_manager.get_generators()

    def get_work_root(self, core, flags):
        """Get work root directory for a core"""
        edalizer = Edalizer(core, flags, self.core_manager, self.library_manager)
        return edalizer.work_root

    def get_backend(self, core, flags, backendargs=[]):
        """Get backend for a core"""
        edalizer = Edalizer(core, flags, self.core_manager, self.library_manager)
        edalizer.run()
        return get_edatool(edalizer.eda_api)(edalizer.eda_api, backendargs)
