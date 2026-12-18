# A C++ program built against the llnl-conduit-libs wheel:
#   cmake -S . -B build -DConduit_DIR=$(python -m conduit_libs --cmake-dir)
cmake_minimum_required(VERSION 3.21)
project(conduit_consumer CXX)
set(CMAKE_CXX_STANDARD 14)
find_package(Conduit REQUIRED)
add_executable(consumer consumer.cpp)
# conduit::conduit brings libconduit, libconduit_relay and libconduit_blueprint
target_link_libraries(consumer PRIVATE conduit::conduit)
