# This file is part of OpenModelica.
#
# Copyright (c) 1998-2026, Open Source Modelica Consortium (OSMC),
# c/o Linköpings universitet, Department of Computer and Information Science,
# SE-58183 Linköping, Sweden.
#
# All rights reserved.
#
# THIS PROGRAM IS PROVIDED UNDER THE TERMS OF AGPL VERSION 3 LICENSE OR
# THIS OSMC PUBLIC LICENSE (OSMC-PL) VERSION 1.8.
# ANY USE, REPRODUCTION OR DISTRIBUTION OF THIS PROGRAM CONSTITUTES
# RECIPIENT'S ACCEPTANCE OF THE OSMC PUBLIC LICENSE OR THE GNU AGPL
# VERSION 3, ACCORDING TO RECIPIENTS CHOICE.
#
# The OpenModelica software and the OSMC (Open Source Modelica Consortium)
# Public License (OSMC-PL) are obtained from OSMC, either from the above
# address, from the URLs:
# http://www.openmodelica.org or
# https://github.com/OpenModelica/ or
# http://www.ida.liu.se/projects/OpenModelica,
# and in the OpenModelica distribution.
#
# GNU AGPL version 3 is obtained from:
# https://www.gnu.org/licenses/licenses.html#GPL
#
# This program is distributed WITHOUT ANY WARRANTY; without
# even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE, EXCEPT AS EXPRESSLY SET FORTH
# IN THE BY RECIPIENT SELECTED SUBSIDIARY LICENSE CONDITIONS OF OSMC-PL.
#
# See the full OSMC Public License conditions for more details.

"""Gives the wheel the tag py3-none-<platform>.

The package loads the OMSimulator library with ctypes, so the wheel suits every
Python 3 on the platform the library was built for.
"""

import os
import platform
import sysconfig

from setuptools import Distribution, setup
from setuptools.command.bdist_wheel import bdist_wheel


def platform_tag():
  tag = os.environ.get('OMS_PIP_PLATFORM_TAG')
  if tag:
    return tag
  if platform.system() == 'Darwin':
    # The library runs on macOS versions from its deployment target on,
    # not from the one of the Python that builds the wheel.
    target = os.environ.get('MACOSX_DEPLOYMENT_TARGET') or platform.mac_ver()[0]
    major, minor = (target.split('.') + ['0'])[:2]
    if int(major) >= 11:
      minor = '0'
    return f'macosx_{major}_{minor}_{platform.machine()}'
  return sysconfig.get_platform().replace('-', '_').replace('.', '_')


class BinaryDistribution(Distribution):
  """Puts the package into platlib: it contains the OMSimulator library."""
  def has_ext_modules(self):
    return True


class PlatformWheel(bdist_wheel):
  def get_tag(self):
    return 'py3', 'none', platform_tag()


setup(distclass=BinaryDistribution, cmdclass={'bdist_wheel': PlatformWheel})
