# Copyright (c) Lawrence Livermore National Security, LLC and other Conduit
# Project developers. See top-level LICENSE AND COPYRIGHT files for dates and
# other details. No copyright assignment is required to contribute to Conduit.

####################################
# Simple CMake setup for civetweb
####################################

#
# civetweb sources
#


set(civetweb_headers
    include/civetweb.h
    include/CivetServer.h
    )

set(civetweb_sources
    src/civetweb.c
    src/CivetServer.cpp
    )

add_definitions(-DUSE_WEBSOCKET)



############################################
# disable ssl support for the static case
############################################
# We don't want to rely on dlopen NO_SSL_DL and we don't require a
# openssl install.
if(NOT BUILD_SHARED_LIBS)
    add_definitions(-DNO_SSL_DL -DNO_SSL)
endif()


include_directories(${CMAKE_CURRENT_SOURCE_DIR}/include)


add_compiled_library(NAME   conduit_civetweb
                     OBJECT
                     HEADERS ${civetweb_headers}
                     SOURCES ${civetweb_sources}
                     FOLDER thirdparty_builtin)

# civetweb is compiled into Conduit's own libraries: keep its symbols out of
# their exported symbol tables (gcc/clang), so that they cannot clash with
# another copy of civetweb in the same process. Nothing outside the library it
# is compiled into uses them. (Windows DLLs export only what is marked.)
set_target_properties(conduit_civetweb PROPERTIES
                      C_VISIBILITY_PRESET hidden
                      CXX_VISIBILITY_PRESET hidden
                      VISIBILITY_INLINES_HIDDEN ON)
# civetweb.h marks its API visibility("default") with gcc/clang, which
# overrides the preset: define CIVETWEB_API empty, as it already is on
# Windows unless CIVETWEB_DLL_EXPORTS is set. (conduit_relay, which includes
# the civetweb headers, does the same.)
target_compile_definitions(conduit_civetweb PRIVATE "CIVETWEB_API=")

#  avoid unknown pragma warnings when compiling civetweb with clang
if("${CMAKE_CXX_COMPILER_ID}" MATCHES "Clang")
    target_compile_options(conduit_civetweb
        PRIVATE -Wno-unknown-pragmas)
endif()


