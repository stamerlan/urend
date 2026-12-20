#!/usr/bin/env python3
import os
import sys
from ninja.ninja_syntax import Writer

srctree = os.path.dirname(os.path.abspath(__file__))
config = "stm32f429"
builddir = (os.path.join(srctree, "bin", config)
            if os.path.samefile(os.getcwd(), srctree) else os.getcwd())

arch = [
    "-mcpu=cortex-m4", "-mthumb", "-mfpu=fpv4-sp-d16", "-mfloat-abi=hard",
]
cxxflags = arch + [
    "-std=c++23", "-O3", "-g",
    "-Wall", "-Wextra", "-Wpedantic",
    "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-ffunction-sections",
    "-fdata-sections", "-fno-threadsafe-statics", "-fno-use-cxa-atexit",
]
ldscript = "$srctree/src/stm32f429.ld"
ldflags = arch + ["-nostdlib", "-Wl,--gc-sections", f"-T{ldscript}"]

os.makedirs(builddir, exist_ok=True)
with open(os.path.join(builddir, "build.ninja"), "w", newline="\n") as f:
    n = Writer(f)
    n.variable("srctree", srctree)
    n.newline()

    n.variable("python", sys.executable)
    n.variable("cxx", "arm-none-eabi-g++")
    n.newline()

    n.variable("cxxflags", cxxflags)
    n.variable("ldflags", ldflags)
    n.newline()

    n.rule("configure", "$python $srctree/configure.py", generator=True,
           description="CONFIGURE $out")
    n.rule("cxx", "$cxx -MMD -MF $out.d $cxxflags -c $in -o $out",
           depfile="$out.d", deps="gcc", description="CXX $out")
    n.rule("ld", "$cxx $ldflags $in -o $out -lgcc", description="LD $out")
    n.newline()

    n.build("build.ninja", "configure", implicit="$srctree/configure.py")
    n.newline()

    objs = []
    objs += n.build("src/startup.o", "cxx", "$srctree/src/startup.cc")
    objs += n.build("src/main.o",    "cxx", "$srctree/src/main.cc")
    n.build("urend.elf", "ld", objs, implicit=ldscript)
