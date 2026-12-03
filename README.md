# TheRock #5795 packaging backtest

The omitted container-image packaging tests passed at the branch point, failed on the submitted head, and passed after updating the three stale expectations. The later upstream assertion suite also passed. Each row ran three times on Ubuntu 24.04 with Python 3.12. [Fork workflow run](https://github.com/yomogiu/TheRock/actions/runs/47035885684)

| Input | Result in every trial |
|---|---|
| Branch point `4230b2b5` | [5 passed](https://github.com/yomogiu/TheRock/actions/runs/47035885684/job/144011830366) |
| Submitted head `4a2b65aa` | [3 failed, 2 passed](https://github.com/yomogiu/TheRock/actions/runs/47035885684/job/144011830085) |
| Same submitted head, updating only three expected strings | [5 passed](https://github.com/yomogiu/TheRock/actions/runs/47035885684/job/144011830339) |
| Merged #7004 `56adcbaa` | [2 methods passed, covering five profile mappings and CLI output](https://github.com/yomogiu/TheRock/actions/runs/47035885684/job/144011830507) |

The original CI ran pytest from `build_tools`. Its discovery paths omitted `packaging/linux/tests`. The branch-point and submitted-head jobs verified the same test file blob, `746e440292b8f19cf440a9bd910aa077e92c769e`, then ran the five methods of `GetContainerImageTest` directly. Ubuntu mapping, Debian mapping and CLI output expected `ubuntu:24.04`. The intentional switch to `ghcr.io/rocm/no_rocm_image_ubuntu24_04:latest` invalidated all three. The assertion-only control kept the submitted implementation and replaced just those three literals. At #7004, the CLI assertion had moved to another class, so the replay included it explicitly alongside the table-driven profile test. [Original PR](https://github.com/ROCm/TheRock/pull/5795) · [Historical discovery configuration](https://github.com/ROCm/TheRock/blob/4a2b65aa44d196c56912647a1b2b88a265500640/build_tools/pyproject.toml) · [Upstream discovery and assertion update](https://github.com/ROCm/TheRock/pull/7004)
