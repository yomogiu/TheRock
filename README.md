# TheRock PR #4991 SDK wheel backtest

On Linux x86-64 with the gfx950 SDK packages, the historical packaging replay passed on the branch point, failed on the submitted head and passed after the revert on CPython 3.11.18. All three CPython 3.12.16 controls passed. The failure was a single error from the unchanged SDK test loading the shipped rocisa extension. [Controlled fork run](https://github.com/yomogiu/TheRock/actions/runs/47034987965) · [Results and log excerpts](results.json)

| TheRock revision | Python 3.11 | Python 3.12 |
|---|---|---|
| Branch point `94675052` | [Pass](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008829547) | [Pass](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008829173) |
| Submitted `9920b8da` | [Fail](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008829507) | [Pass](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008829562) |
| Revert `50e0903c` | [Pass](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008829487) | [Pass](https://github.com/yomogiu/TheRock/actions/runs/47034987965/job/144008830121) |

The controlled matrix started with identical May 29 production wheel payloads. For each exact checkout, the replay evaluated the hipBLASLt install option and guard from its pinned submodule with the CI testing setting. It ran the checkout’s artifact tool and BLAS descriptor on the staged TensileLite payload and installed the selected native-library subtree into the otherwise identical environment. Only the submitted revision selected `_rocisa.abi3.so`. Its SHA-256 was `4aa0f0d5a0baf68aa53265644a9877c112b1561b76c4a5999bf9f10d0ff55e47`. Python 3.11 reported `undefined symbol: PyType_FromMetaclass`. Every leg verified the SDK test file against the revision and ran the complete `ROCmLibrariesTest.testSharedLibrariesLoad` method. [Replay implementation](replay_packaging.py) · [Original issue](https://github.com/ROCm/TheRock/issues/5516)

An independent run installed the published gfx950 SDK packages dated May 28, 29 and 30 without changing any of their files. Those dates yielded the same six outcomes and the same exception on May 29. The corresponding dates bracket the upstream merge and revert. The exact historical CI wheel prefixes checked were empty, so an end-to-end rebuild of the full SDK at each SHA remains unverified. [Published-wheel fork run](https://github.com/yomogiu/TheRock/actions/runs/47034653545)

An exploratory run selected only the artifact’s test component. That left the extension out of the submitted revision and gave an uninformative pass. The controlled run above uses the native library component and records which binary the artifact tool selected. The expected failing job retains its original red conclusion.
