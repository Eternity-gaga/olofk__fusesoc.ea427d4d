# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import copy
from functools import total_ordering


@total_ordering
class Vlnv:

    def __init__(self, s, default_relation='>='):
        """Parse a VLNV string into its components"""
        parts = s.split(':')
        if len(parts) != 4:
            raise ValueError("VLNV must have exactly 4 components separated by colons")
        self.vendor = parts[0]
        self.library = parts[1]
        self.name = parts[2]
        self.version = parts[3]
        self.default_relation = default_relation

    def __str__(self):
        """Return the VLNV as a string"""
        return f"{self.vendor}:{self.library}:{self.name}:{self.version}"

    def __hash__(self):
        """Return a hash of the VLNV string"""
        return hash(str(self))

    def depstr(self):
        """Return dependency string with default relation"""
        return f"{self.default_relation}{str(self)}"

    def simpleVLNVs(self):
        """Return list containing just this VLNV"""
        return [self]

    def __eq__(self, other):
        """Check if two Vlnv objects are equal"""
        if not isinstance(other, Vlnv):
            return NotImplemented
        return (self.vendor == other.vendor and
                self.library == other.library and
                self.name == other.name and
                self.version == other.version)

    def __lt__(self, other):
        """Check if this Vlnv is less than another"""
        if not isinstance(other, Vlnv):
            return NotImplemented
        if self.vendor != other.vendor:
            return self.vendor < other.vendor
        if self.library != other.library:
            return self.library < other.library
        if self.name != other.name:
            return self.name < other.name
        return self.version < other.version
