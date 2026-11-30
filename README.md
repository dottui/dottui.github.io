# dottui.net

The source of `dottui.net`, served by GitHub Pages from this repository.

| Path | Comes from |
|---|---|
| `/` and the 404 page | `home/` |
| `/dottui/` | The guide and API reference, built from [dottui/dottui](https://github.com/dottui/dottui) at the commit in `dottui.ref` |

`.github/workflows/pages.yml` builds the site on every pull request and deploys it from `main`.

## Build it here

You need [mise](https://mise.jdx.dev) and the .NET 10 SDK.

```sh
git clone https://github.com/dottui/dottui .dottui
git -C .dottui checkout "$(cat dottui.ref)"
(cd .dottui && mise trust && MISE_DISABLE_TOOLS=ffmpeg mise run docs:build)
python3 assemble.py --docs .dottui/artifacts/docs-site --out out
```

`mise run check` tests the assembly script and the home page's links without building the documentation.

MIT licensed. See [LICENSE](LICENSE).
