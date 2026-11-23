# Linux x86-64 executables

The four executables were built from the accompanying C++17 source in Release mode on Debian 13 with GCC 14.2. They import glibc symbols up to version 2.38. See the [build provenance](../results/v14/build_provenance.txt) for their hashes. The main search and long-graph programs resolve the original paceval runtime dynamically. The selfplay supervisor and referee can start without it. The deployment ZIP provides the same executables and the match controller at its root.
