# OMSimulator Python package

The OMSimulator Python package provides the Python bindings for OMSimulator,
together with the OMSimulator library and the standalone OMSimulatorGui.

```bash
pip install OMSimulator
```

PyPI has wheels for Linux (x86_64, glibc 2.28 or newer), Windows (x86_64,
not MSYS2) and macOS (arm64 from macOS 11, x86_64 from macOS 10.15). They work
with every Python 3.10 or newer.

The GUI's own requirements (PySide6, pyqtgraph and scipy) are not installed by
default; install them with the `gui` extra, which is also enough when
OMSimulator is already installed:

```bash
pip install OMSimulator[gui]
```

Then start the GUI with:

```bash
python -m OMSimulatorGui
```

If the requirements are missing, the GUI says so and prints this install command.

## Building the wheel

CMake builds the wheel from the install tree of OMSimulator:

```bash
cmake -S . -B build -DOMS_ENABLE_PIP=ON
cmake --build build --target install
cmake --build build --target pip_wheel
```

The wheel is written to `build/src/pip/dist/`. Building it needs the Python
`build` module (`pip install build`) in the Python that CMake finds; select
another one with `-DPython_EXECUTABLE=<path>`. To install the wheel into that
Python:

```bash
cmake --build build --target pip_install
```

The wheel is tagged `py3-none-<platform>`: the package loads the OMSimulator
library with ctypes, so it doesn't depend on the version of Python. Set the
platform with `-DOMS_PIP_PLATFORM_TAG=<tag>`; by default it is the build
platform. On macOS it follows `CMAKE_OSX_DEPLOYMENT_TARGET`.

The wheels on PyPI are built and uploaded by
`.github/workflows/pypi-release.yml`.
