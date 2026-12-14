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

"""Builds the wheel of the OMSimulator Python package from an install tree.

The pip_wheel and pip_install targets of src/pip/CMakeLists.txt call it.
"""

import argparse
import glob
import os
import shutil
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--package', help='the installed OMSimulator Python package')
parser.add_argument('--gui', help='the installed OMSimulatorGui package')
parser.add_argument('--library', help='the installed OMSimulator library')
parser.add_argument('--project', nargs='+', default=[], help='files for the top of the project: pyproject.toml, setup.py, ...')
parser.add_argument('--staging', help='directory for the project, deleted first')
parser.add_argument('--outdir', help='directory for the wheel')
parser.add_argument('--install', metavar='DIST', help='only pip install the wheel in DIST')
args = parser.parse_args()

if args.install:
  wheels = glob.glob(os.path.join(args.install, '*.whl'))
  if len(wheels) != 1:
    sys.exit(f'Expected one wheel in {args.install}, found {len(wheels)}')
  subprocess.run([sys.executable, '-m', 'pip', 'install', '--force-reinstall', wheels[0]], check=True)
  sys.exit()

for path in [args.package, args.gui, args.library]:
  if not os.path.exists(path):
    sys.exit(f'{path} is missing: build the target install first')

shutil.rmtree(args.staging, ignore_errors=True)
ignore = shutil.ignore_patterns('__pycache__', '*.pyc')
shutil.copytree(args.package, os.path.join(args.staging, 'OMSimulator'), ignore=ignore)
shutil.copytree(args.gui, os.path.join(args.staging, 'OMSimulatorGui'), ignore=ignore)
# capi.py first looks for the library next to itself.
shutil.copy(args.library, os.path.join(args.staging, 'OMSimulator'))
for path in args.project:
  shutil.copy(path, args.staging)

subprocess.run([sys.executable, '-m', 'build', '--wheel', '--outdir', args.outdir, args.staging], check=True)
