cmake_minimum_required(VERSION 3.21)
project(cursor-studio VERSION 0.4.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
find_package(Qt6 REQUIRED COMPONENTS Core Gui Network Qml Quick QuickControls2)
find_package(Python3 3.12 REQUIRED COMPONENTS Interpreter)
include(GNUInstallDirs)
include(CTest)

get_filename_component(STUDIO_SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)
set(STUDIO_PRESETS "${CMAKE_CURRENT_BINARY_DIR}/presets" CACHE PATH "Generated palette library directory")
file(RELATIVE_PATH STUDIO_DATA_RELATIVE "${CMAKE_INSTALL_FULL_BINDIR}" "${CMAKE_INSTALL_FULL_DATADIR}/cursor-studio")

file(GLOB_RECURSE STUDIO_ARTWORK CONFIGURE_DEPENDS "${STUDIO_SOURCE}/vendor/bibata/*")
add_custom_command(OUTPUT "${STUDIO_PRESETS}/.built"
  COMMAND "${Python3_EXECUTABLE}" "${STUDIO_SOURCE}/tools/studio.py" presets "${STUDIO_PRESETS}"
  COMMAND "${CMAKE_COMMAND}" -E touch "${STUDIO_PRESETS}/.built"
  DEPENDS ${STUDIO_ARTWORK} "${STUDIO_SOURCE}/tools/studio.py" "${STUDIO_SOURCE}/tools/build.py"
    "${STUDIO_SOURCE}/tools/presets.json" "${STUDIO_SOURCE}/tools/validate.py"
    "${STUDIO_SOURCE}/LICENSE" "${STUDIO_SOURCE}/NOTICE.md"
  VERBATIM)
add_custom_target(studio-presets ALL DEPENDS "${STUDIO_PRESETS}/.built")

add_library(cursor-studio_core STATIC src/backend.cpp src/theme.cpp src/translator.cpp)
target_include_directories(cursor-studio_core PUBLIC src)
target_link_libraries(cursor-studio_core PUBLIC
  Qt6::Core Qt6::Gui Qt6::Network Qt6::Qml Qt6::Quick Qt6::QuickControls2)
target_compile_options(cursor-studio_core PUBLIC -Wall -Wextra)
target_compile_definitions(cursor-studio_core PUBLIC
  STUDIO_SOURCE="${STUDIO_SOURCE}" STUDIO_PRESETS="${STUDIO_PRESETS}" STUDIO_DATA_RELATIVE="${STUDIO_DATA_RELATIVE}")

add_executable(cursor-studio src/main.cpp src/resources.qrc)
target_link_libraries(cursor-studio PRIVATE cursor-studio_core)
add_dependencies(cursor-studio studio-presets)

if(BUILD_TESTING)
  find_package(Qt6 REQUIRED COMPONENTS Test)
  add_executable(cursor-studio_tests tests/cursor-studio_tests.cpp src/resources.qrc)
  target_link_libraries(cursor-studio_tests PRIVATE cursor-studio_core Qt6::Test)
  add_dependencies(cursor-studio_tests studio-presets)
  add_test(NAME cursor-studio_ui COMMAND cursor-studio_tests)
  set_tests_properties(cursor-studio_ui PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen;QT_QUICK_BACKEND=software")
  add_test(NAME cursor-studio_workflows
    COMMAND "${Python3_EXECUTABLE}" "${STUDIO_SOURCE}/app/tests/workflows.py" "${STUDIO_PRESETS}")
  add_test(NAME cursor-studio_contrast
    COMMAND "${Python3_EXECUTABLE}" "${STUDIO_SOURCE}/app/tests/contrast.py" "${STUDIO_PRESETS}")
endif()

set(STUDIO_DATA "${CMAKE_INSTALL_DATADIR}/cursor-studio")
install(TARGETS cursor-studio RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES share/cursor-studio.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/applications)
install(FILES share/cursor-studio.svg DESTINATION ${CMAKE_INSTALL_DATADIR}/icons/hicolor/scalable/apps)
install(FILES LICENSE-MIT "${STUDIO_SOURCE}/LICENSE" "${STUDIO_SOURCE}/NOTICE.md" DESTINATION "${STUDIO_DATA}")
install(DIRECTORY "${STUDIO_SOURCE}/vendor" DESTINATION "${STUDIO_DATA}" PATTERN "__pycache__" EXCLUDE)
install(FILES "${STUDIO_SOURCE}/tools/studio.py" "${STUDIO_SOURCE}/tools/presets.json"
  "${STUDIO_SOURCE}/tools/build.py" "${STUDIO_SOURCE}/tools/validate.py" DESTINATION "${STUDIO_DATA}/tools")
install(DIRECTORY "${STUDIO_PRESETS}/" DESTINATION "${STUDIO_DATA}/presets" PATTERN ".*" EXCLUDE)
