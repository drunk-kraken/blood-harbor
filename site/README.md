# Blood Harbor (unofficial)

**by The Drunk Kraken**

Live: https://drunk-kraken.github.io/blood-harbor/

Blood Harbor is a Hugging Face-style community hub for the [Blood](https://github.com/anomalyco/blood) programming language (v0.0.25). Deposit your packages.

- **Packages**: first-party packages from `anomalyco/blood/pkg` plus community packages, searchable and filterable. Each card shows the license, the kind, the repository and a copyable `blood pkg add ...` command. Each package has a page with its README, rendered from the repository at build time.
- **Spaces**: Blood demos that run in the browser, with thumbnails and a Play button.
- **Examples**: [Blood by Example](https://drunk-kraken.github.io/blood-by-example/) and [Awesome Blood](https://github.com/drunk-kraken/awesome-blood).
- **Kits**: ready-made Blood material by The Drunk Kraken.
- **Submit**: add a package or Space with a pull request.

## Data

- [`data/packages.json`](data/packages.json): the package list (name, kind, description, license, repo, install command, and for community packages the pin and folder).
- [`data/spaces.json`](data/spaces.json): the Spaces list.
- [`data/kits.json`](data/kits.json): the Kits cards.

## Build

```sh
python3 scripts/build.py   # writes _site/
python3 -m http.server -d _site 8000
```

No dependencies beyond Python 3. Set `GITHUB_TOKEN` to raise the GitHub API rate limit when stars are fetched.

## Deploy

`.github/workflows/pages.yml` builds and deploys to GitHub Pages on every push to `main`, on demand, and once a day (05:17 UTC) to refresh READMEs, stars and last-push dates.

## Add a package or Space

Open a pull request that adds an entry to `data/packages.json` or `data/spaces.json`, or [open an issue](https://github.com/drunk-kraken/blood-harbor/issues/new?template=add-package.yml). See the [Submit page](https://drunk-kraken.github.io/blood-harbor/submit/).

## License

MIT, copyright The Drunk Kraken. Package names, descriptions, READMEs and demos belong to their authors. Outfit is used under the SIL Open Font License.

---

Unofficial. Not affiliated with Anomaly or the Blood team. By The Drunk Kraken.
