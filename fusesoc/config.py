# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import configparser
import logging
import os
from configparser import ConfigParser as CP
from pathlib import Path

from fusesoc.librarymanager import Library

logger = logging.getLogger(__name__)


class Config:
    default_section = 'main'

    def __init__(self, path=None):
        """Initialize configuration with optional path to config file"""
        self.cfg = CP()
        self.path = Path(path) if path else None
        if self.path and self.path.exists():
            self.cfg.read(self.path)
        self._libraries = []
        if self.path:
            self._parse_library()

    def _parse_library(self):
        """Parse library configuration from config file"""
        if 'library' in self.cfg.sections():
            for name in self.cfg.options('library'):
                location = self.cfg.get('library', name)
                self._libraries.append(Library(name, location))

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, *args):
        """Context manager exit"""
        self.write()

    def _resolve_path_from_cfg(self, path):
        """Resolve a path from config, handling environment variables"""
        path = os.path.expanduser(path)
        path = os.path.expandvars(path)
        return Path(path).resolve()

    def _path_from_cfg(self, name):
        """Get a single path from config"""
        if self.cfg.has_option(self.default_section, name):
            return self._resolve_path_from_cfg(self.cfg.get(self.default_section, name))
        return None

    def _paths_from_cfg(self, name):
        """Get multiple paths from config (comma-separated)"""
        if self.cfg.has_option(self.default_section, name):
            paths = []
            for path in self.cfg.get(self.default_section, name).split(','):
                paths.append(self._resolve_path_from_cfg(path.strip()))
            return paths
        return []

    def _get_build_root(self):
        """Get build root path from config"""
        return self._path_from_cfg('build_root')

    def _get_cache_root(self):
        """Get cache root path from config"""
        return self._path_from_cfg('cache_root')

    def _get_library_root(self):
        """Get library root path from config"""
        return self._path_from_cfg('library_root')

    def _get_ignored_dirs(self):
        """Get ignored directories from config"""
        return self._paths_from_cfg('ignored_dirs')

    def _set_default_section(self, name, val):
        """Set a value in the default config section"""
        if not self.cfg.has_section(self.default_section):
            self.cfg.add_section(self.default_section)
        self.cfg.set(self.default_section, name, str(val))

    def _arg_or_val(self, arg, val):
        """Helper to prioritize argument over config value"""
        return arg if arg is not None else val

    @property
    def filters(self):
        """Get filters from config"""
        if self.cfg.has_option(self.default_section, 'filters'):
            return self.cfg.get(self.default_section, 'filters')
        return None

    @filters.setter
    def filters(self, val):
        """Set filters in config"""
        self._set_default_section('filters', val)

    @property
    def build_root(self):
        """Get build root path"""
        return self._get_build_root() or Path('build').resolve()

    @build_root.setter
    def build_root(self, val):
        """Set build root path"""
        self._set_default_section('build_root', val)

    @property
    def work_root(self):
        """Get work root path (alias for build_root)"""
        return self.build_root

    @work_root.setter
    def work_root(self, val):
        """Set work root path (alias for build_root)"""
        self.build_root = val

    @property
    def cache_root(self):
        """Get cache root path"""
        return self._get_cache_root() or Path('cache').resolve()

    @cache_root.setter
    def cache_root(self, val):
        """Set cache root path"""
        self._set_default_section('cache_root', val)

    @property
    def library_root(self):
        """Get library root path"""
        return self._get_library_root() or Path('.').resolve()

    @library_root.setter
    def library_root(self, val):
        """Set library root path"""
        self._set_default_section('library_root', val)

    @property
    def cores_root(self):
        """Get cores root paths"""
        return self._paths_from_cfg('cores_root')

    @cores_root.setter
    def cores_root(self, val):
        """Set cores root paths"""
        self._set_default_section('cores_root', ','.join(str(v) for v in val))

    @property
    def ignored_dirs(self):
        """Get ignored directories"""
        return self._get_ignored_dirs()

    @ignored_dirs.setter
    def ignored_dirs(self, val):
        """Set ignored directories"""
        self._set_default_section('ignored_dirs', ','.join(str(v) for v in val))

    @property
    def resolve_env_vars_early(self):
        """Get resolve_env_vars_early flag"""
        if self.cfg.has_option(self.default_section, 'resolve_env_vars_early'):
            return self.cfg.getboolean(self.default_section, 'resolve_env_vars_early')
        return False

    @resolve_env_vars_early.setter
    def resolve_env_vars_early(self, val):
        """Set resolve_env_vars_early flag"""
        self._set_default_section('resolve_env_vars_early', val)

    @property
    def allow_additional_properties(self):
        """Get allow_additional_properties flag"""
        if self.cfg.has_option(self.default_section, 'allow_additional_properties'):
            return self.cfg.getboolean(self.default_section, 'allow_additional_properties')
        return False

    @allow_additional_properties.setter
    def allow_additional_properties(self, val):
        """Set allow_additional_properties flag"""
        self._set_default_section('allow_additional_properties', val)

    @property
    def verbose(self):
        """Get verbose flag"""
        if self.cfg.has_option(self.default_section, 'verbose'):
            return self.cfg.getboolean(self.default_section, 'verbose')
        return False

    @property
    def no_export(self):
        """Get no_export flag"""
        if self.cfg.has_option(self.default_section, 'no_export'):
            return self.cfg.getboolean(self.default_section, 'no_export')
        return False

    @no_export.setter
    def no_export(self, val):
        """Set no_export flag"""
        self._set_default_section('no_export', val)

    @property
    def system_name(self):
        """Get system name"""
        if self.cfg.has_option(self.default_section, 'system_name'):
            return self.cfg.get(self.default_section, 'system_name')
        return None

    @system_name.setter
    def system_name(self, val):
        """Set system name"""
        self._set_default_section('system_name', val)

    def write(self):
        """Write configuration to file"""
        if self.path:
            with open(self.path, 'w') as f:
                self.cfg.write(f)

    def add_library(self, library):
        """Add a library to configuration"""
        if not self.cfg.has_section('library'):
            self.cfg.add_section('library')
        self.cfg.set('library', library.name, str(library.location))
        self._libraries.append(library)
