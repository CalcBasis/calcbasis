# Releasing the Python packages

`calcbasis` and `calcbasis-mechanical` are published to PyPI together, always in the same version. The hosted service
does not depend on this: it is deployed from `main` with every merge.

A version on PyPI is final. It can be hidden from new installations ("yanked") but never replaced or used again.

## Which version

| Change since the last release | Next version |
| --- | --- |
| New or corrected calculations, better texts or search | patch: 0.1.0 → 0.1.1 |
| The Python API, the MCP tools or the format of a result changed | minor: 0.1.1 → 0.2.0 |
| The interface is stable and the beta is over | 1.0.0 |

Plain versions are used in the beta, not `0.1.0b1`. The placeholder 0.0.1 is a normal version, so
`pip install calcbasis` would install the placeholder rather than a pre-release. The beta is stated by the version
below 1.0 and by the classifier "Development Status :: 4 - Beta".

A calculation keeps its own version, independent of the version of the package.

## Steps

1. In a pull request, set the version in both `pyproject.toml` files (in the pack also the `calcbasis==` dependency),
   in `packages/calcbasis/src/calcbasis/_version.py` and in
   `packages/calcbasis-mechanical/src/calcbasis_mechanical/__init__.py`. Then run `uv lock` and
   `uv run python -m calcbasis.catalog --pack calcbasis_mechanical --cases validation`. CI fails if one was missed.
2. After the merge, start [Release](https://github.com/calcbasis/calcbasis/actions/workflows/release.yml) on `main`
   with the version and without `publish`. It builds the packages, checks their contents, installs them in a clean
   environment and runs all verification cases there.
3. Start it again with `publish` ticked. It repeats the checks, publishes the engine and then the pack, and creates
   the tag and the GitHub release.

If the pack fails after the engine was published, use "Re-run failed jobs". Do not start the workflow anew: PyPI
refuses the engine a second time.

## One-time setup

- **PyPI.** Add the same publisher to
  [calcbasis](https://pypi.org/manage/project/calcbasis/settings/publishing/) and
  [calcbasis-mechanical](https://pypi.org/manage/project/calcbasis-mechanical/settings/publishing/): GitHub, owner
  `calcbasis`, repository `calcbasis`, workflow `release.yml`, environment `pypi`. No token is needed.
- **GitHub.** Create the environment `pypi` in
  [Settings → Environments](https://github.com/calcbasis/calcbasis/settings/environments), limit it to the branch
  `main` and add a required reviewer. Each of the two uploads then
  waits for that person's approval.
