# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import logging
import os

from okonomiyaki.versions import EnpkgVersion
from simplesat.constraints import PrettyPackageStringParser, Requirement
from simplesat.dependency_solver import DependencySolver
from simplesat.errors import NoPackageFound, SatisfiabilityError
from simplesat.pool import Pool
from simplesat.repository import Repository
from simplesat.request import Request

from fusesoc.capi2.coreparser import Core2Parser
from fusesoc.core import Core
from fusesoc.librarymanager import LibraryManager

logger = logging.getLogger(__name__)


class DependencyError(Exception):
    def __init__(self, value, msg=""):
        self.value = value
        self.msg = msg

    def __str__(self):
        return repr(self.value)


class CoreDB:
    def __init__(self):
        self._cores = {}
        self._solver_cache = {}

    # simplesat doesn't allow ':', '-' or leading '_'
    def _package_name(self, vlnv):
        _name = f"{vlnv.vendor}_{vlnv.library}_{vlnv.name}".lstrip("_")
        return _name.replace("-", "__")

    def _package_version(self, vlnv):
        return f"{vlnv.version}-{vlnv.revision}"

    def _parse_depend(self, depends):
        # FIXME: Handle conflicts
        deps = []
        _s = "{} {} {}"
        for d in depends:
            for simple in d.simpleVLNVs():
                deps.append(
                    _s.format(
                        self._package_name(simple),
                        simple.relation,
                        self._package_version(simple),
                    )
                )
        return ", ".join(deps)

    def _parse_virtual(self, virtuals):
        package_names = []
        for virtual in virtuals:
            for simple in virtual.simpleVLNVs():
                package_names.append("{}".format(self._package_name(simple)))
        return ", ".join(package_names)

    def add(self, core, library):
        self._solver_cache_invalidate_all()

        name = str(core.name)
        logger.debug("Adding core " + name)
        if name in self._cores:
            _s = "Replacing {} in {} with the version found in {}"
            logger.warning(
                _s.format(name, self._cores[name]["core"].core_root, core.core_root)
            )
        self._cores[name] = {"core": core, "library": library}

    def find(self, vlnv=None):
        if vlnv:
            found = self._solve(vlnv, only_matching_vlnv=True)[-1]
        else:
            found = list([core["core"] for core in self._cores.values()])
        return found

    def _solver_cache_lookup(self, key):
        if key in self._solver_cache:
            return self._solver_cache[key]
        return False

    def _solver_cache_store(self, key, value):
        self._solver_cache[key] = value

    def _solver_cache_invalidate(self, key):
        if key in self._solver_cache:
            del self._solver_cache[key]

    def _solver_cache_invalidate_all(self):
        self._solver_cache = {}

    def _hash_flags_dict(self, flags):
        """Hash the flags dict.

        Python's mutable sequences, like dict, are not generally hashable. For
        the dict we're using for the flags, we can simply implement hashing
        ourselves without the need to worry about nested dicts.
        """
        h = 0
        for pair in sorted(flags.items()):
            h ^= hash(pair)
        return h

    def solve(self, top_core, flags):
        return self._solve(top_core, flags)

    def _get_conflict_map(self):
        """Return a map of cores to their conflicts

        Only one core that implements a virtual VLNV may be selected in a
        dependency tree. For each core that implements a virtual VLNV, create a
        set representing all other cores that implement one of the same virtual
        VLNVs. In the resulting package definitions, these must get "conflicts"
        constraints.
        """
        conflict_map = {}
        virtual_map = {}
        for core_data in self._cores.values():
            core = core_data["core"]
            _virtuals = core.get_virtuals()
            for virtual in _virtuals:
                for simple in virtual.simpleVLNVs():
                    virtual_pkg = self._package_name(simple)
                    # FIXME: The real package should include version info
                    real_pkg = self._package_name(core.name)
                    virtual_set = virtual_map.setdefault(virtual_pkg, set())
                    virtual_set.add(real_pkg)
        for virtual_pkg, virtual_set in virtual_map.items():
            for real_pkg in virtual_set:
                conflict_set = conflict_map.setdefault(real_pkg, set())
                conflict_set |= virtual_set
        for real_pkg, conflict_set in conflict_map.items():
            conflict_set.remove(real_pkg)
        return conflict_map

    def _solve(self, top_core, flags={}, only_matching_vlnv=False):
        def eq_vln(this, that):
            return (
                this.vendor == that.vendor
                and this.library == that.library
                and this.name == that.name
            )

        # Try to return a cached result
        solver_cache_key = (top_core, self._hash_flags_dict(flags), only_matching_vlnv)
        cached_solution = self._solver_cache_lookup(solver_cache_key)
        if cached_solution:
            return cached_solution

        repo = Repository()
        _flags = flags.copy()
        cores = [x["core"] for x in self._cores.values()]
        conflict_map = self._get_conflict_map()

        for core in cores:
            if only_matching_vlnv:
                if not any(
                    [eq_vln(core.name, top_core)]
                    + [
                        eq_vln(virtual_vlnv, top_core)
                        for virtual_vlnv in core.get_virtuals(_flags)
                    ]
                ):
                    continue

            # Build a "pretty" package string in a format expected by
            # PrettyPackageStringParser()
            package_str = "{} {}-{}".format(
                self._package_name(core.name),
                core.name.version,
                core.name.revision,
            )

            _virtuals = core.get_virtuals(_flags)
            if _virtuals:
                _s = "; provides ( {} )"
                package_str += _s.format(self._parse_virtual(_virtuals))
            conflict_set = conflict_map.get(self._package_name(core.name), set())
            if len(conflict_set) > 0:
                _s = "; conflicts ( {} )"
                package_str += _s.format(", ".join(list(conflict_set)))

            # Add dependencies only if we want to build the whole dependency
            # tree.
            if not only_matching_vlnv:
                _flags["is_toplevel"] = core.name == top_core
                _depends = core.get_depends(_flags)
                if _depends:
                    _s = "; depends ( {} )"
                    package_str += _s.format(self._parse_depend(_depends))

            parser = PrettyPackageStringParser(EnpkgVersion.from_string)

            package = parser.parse_to_package(package_str)
            package.core = core

            repo.add_package(package)

        request = Request()
        _top_dep = "{} {} {}".format(
            self._package_name(top_core),
            top_core.relation,
            self._package_version(top_core),
        )
        request.install(Requirement._from_string(_top_dep))

        installed_repository = Repository()
        pool = Pool([repo])
        pool.add_repository(installed_repository)
        solver = DependencySolver(pool, [repo], installed_repository)

        try:
            transaction = solver.solve(request)
        except SatisfiabilityError as e:
            raise DependencyError(top_core.name, msg=e.unsat.to_string(pool))
        except NoPackageFound as e:
            raise DependencyError(top_core.name)

        virtual_selection = {}
        objdict = {}
        if len(transaction.operations) > 1:
            for op in transaction.operations:
                package_name = self._package_name(op.package.core.name)
                virtuals = op.package.core.get_virtuals(_flags)
                for p in op.package.provides:
                    for virtual in virtuals:
                        if p[0] == self._package_name(virtual):
                            # Add virtual core selection to dictionary
                            virtual_selection[package_name] = (
                                op.package.core.name,
                                virtual,
                            )
                    objdict[p[0]] = str(op.package.core.name)
                for p in op.package.install_requires:
                    if p[0] in virtual_selection:
                        # If package that implements a virtual core is required, remove from the dictionary
                        del virtual_selection[p[0]]
                op.package.core.direct_deps = [
                    objdict[n[0]] for n in op.package.install_requires
                ]
        # Print a warning for all virtual selections that has no concrete requirement selection
        for virtual in virtual_selection.values():
            logger.warning(
                "Non-deterministic selection of virtual core {} selected {}".format(
                    virtual[1], virtual[0]
                )
            )

        result = [op.package.core for op in transaction.operations]

        # Cache the solution for further lookups
        self._solver_cache_store(solver_cache_key, result)

        return result


class CoreManager:

    def __init__(self, config, library_manager=None):
        self.config = config
        self.db = CoreDB()
        self.library_manager = library_manager or LibraryManager()
        self._cores = {}
        self._generators = {}

    def find_cores(self, library, ignored_dirs):
        """Find all cores in a library directory, excluding ignored directories"""
        cores = []
        for root, dirs, files in os.walk(library.location):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for f in files:
                if f.endswith('.core'):
                    cores.append(os.path.join(root, f))
        return cores

    def _detect_capi_version(self, core_file) -> int:
        """Detect the CAPI version in a .core file"""
        with open(core_file) as f:
            first_line = f.readline().strip()
            if first_line.startswith('CAPI=2'):
                return 2
            return 1

    def _load_cores(self, library, ignored_dirs):
        """Load all cores from a library"""
        core_files = self.find_cores(library, ignored_dirs)
        for core_file in core_files:
            try:
                version = self._detect_capi_version(core_file)
                if version == 2:
                    core = Core2Parser().parse(core_file, library.name)
                    self.db.add(core, library.name)
                    if hasattr(core, 'generator'):
                        self._generators[core.name] = core.generator
            except Exception as e:
                logger.warning(f"Failed to parse {core_file}: {str(e)}")

    def add_library(self, library, ignored_dirs):
        """Register a library and load its cores"""
        self.library_manager.add_library(library)
        self._load_cores(library, ignored_dirs)

    def get_libraries(self):
        """Get all registered libraries"""
        return self.library_manager.get_libraries()

    def get_depends(self, core, flags):
        """Get an ordered list of all dependencies of a core"""
        return self.db.solve(core.name, flags)

    def get_cores(self):
        """Get a dict with all cores, indexed by the core name"""
        return {str(core.name): core for core in self.db.find()}

    def get_core(self, name):
        """Get a core with a given name"""
        cores = self.db.find(name)
        return cores[0] if cores else None

    def get_generators(self):
        """Get a dict with all registered generators, indexed by name"""
        return self._generators
