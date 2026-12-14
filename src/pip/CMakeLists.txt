project(pip)

# The wheel of the OMSimulator Python package: the Python package with the
# schemas, the GUI and the OMSimulator library, taken from the install tree.
#   cmake -S . -B build -DOMS_ENABLE_PIP=ON
#   cmake --build build --target install
#   cmake --build build --target pip_wheel    # -> build/src/pip/dist/*.whl
#   cmake --build build --target pip_install  # pip install of that wheel
# The Python that CMake finds builds the wheel and needs the module `build`.

set(OMS_PIP_PLATFORM_TAG "" CACHE STRING
    "Platform tag of the wheel, e.g. win_amd64. Empty: the tag of the build platform")

find_package(Python COMPONENTS Interpreter REQUIRED)
execute_process(COMMAND "${Python_EXECUTABLE}" -c "import build"
                RESULT_VARIABLE OMS_PIP_HAVE_BUILD OUTPUT_QUIET ERROR_QUIET)
if(NOT OMS_PIP_HAVE_BUILD EQUAL 0)
  message(FATAL_ERROR "OMS_ENABLE_PIP needs the Python 'build' module, which is missing from ${Python_EXECUTABLE}. "
                      "Install it (pip install build, or pacman -S mingw-w64-ucrt-x86_64-python-build on MSYS2) "
                      "or select another interpreter with -DPython_EXECUTABLE=<path>.")
endif()

configure_file("${CMAKE_CURRENT_SOURCE_DIR}/pyproject.toml" "${CMAKE_CURRENT_BINARY_DIR}/pyproject.toml" @ONLY)

if(IS_ABSOLUTE "${CMAKE_INSTALL_LIBDIR}")
  set(_oms_pip_libdir "${CMAKE_INSTALL_LIBDIR}")
else()
  set(_oms_pip_libdir "${CMAKE_INSTALL_PREFIX}/${CMAKE_INSTALL_LIBDIR}")
endif()
if(WIN32)
  set(_oms_pip_library "${CMAKE_INSTALL_FULL_BINDIR}/$<TARGET_FILE_NAME:OMSimulatorLib>")
else()
  set(_oms_pip_library "${_oms_pip_libdir}/$<TARGET_FILE_NAME:OMSimulatorLib>")
endif()

set(OMS_PIP_DIST_DIR "${CMAKE_CURRENT_BINARY_DIR}/dist")
add_custom_target(pip_wheel
  COMMAND ${CMAKE_COMMAND} -E rm -rf "${OMS_PIP_DIST_DIR}"
  COMMAND ${CMAKE_COMMAND} -E env
          "OMS_PIP_PLATFORM_TAG=${OMS_PIP_PLATFORM_TAG}"
          "MACOSX_DEPLOYMENT_TARGET=${CMAKE_OSX_DEPLOYMENT_TARGET}"
          "${Python_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/build_wheel.py"
          --package "${_oms_pip_libdir}/OMSimulator"
          --gui "${_oms_pip_libdir}/OMSimulatorGui"
          --library "${_oms_pip_library}"
          --project "${CMAKE_CURRENT_BINARY_DIR}/pyproject.toml"
                    "${CMAKE_CURRENT_SOURCE_DIR}/setup.py"
                    "${CMAKE_CURRENT_SOURCE_DIR}/README.md"
                    "${CMAKE_SOURCE_DIR}/OSMC-License.txt"
          --staging "${CMAKE_CURRENT_BINARY_DIR}/staging"
          --outdir "${OMS_PIP_DIST_DIR}"
  COMMENT "Building the OMSimulator wheel from ${CMAKE_INSTALL_PREFIX}"
  USES_TERMINAL
)

add_custom_target(pip_install
  COMMAND "${Python_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/build_wheel.py" --install "${OMS_PIP_DIST_DIR}"
  DEPENDS pip_wheel
  USES_TERMINAL
)
