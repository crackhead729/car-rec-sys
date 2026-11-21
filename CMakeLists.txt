cmake_minimum_required(VERSION 3.20)

project(carrec
    VERSION 0.1
    LANGUAGES CXX
)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# fetch content...

# executable, why add all .cc?
add_executable(carrec
    src/main.cc
    src/ranker.cc
    src/algorithms/weighted_sum.cc
)

# why need to know where .h files are?
target_include_directories(carrec PRIVATE
    src
)

# do i need external yet?
target_link_libraries(carrec PRIVATE
    nlohmann_json::nlohmann_json
)

# ??
if(MSVC)
    target_compile_options(carrec PRIVATE /W4)
else()
    target_compile_options(carrec PRIVATE -Wall -Wextra -Wpedantic)
endif()
