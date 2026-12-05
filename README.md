# Kaia Vale Control Center

Kaia is a Streamlit dashboard for reviewing versions of creative assets. A reviewer can inspect a preview and its quality checks, request changes or approve a version, and track publication requests. The dashboard reads workflow records from a separate GitHub repository and writes reviewer decisions there. A separate worker processes those requests.

## Try a review offline

From the root of this repository, run the command below with Python 3. It reads a fictional verdict using the same function as the dashboard’s inspector. It uses only the Python standard library and does not need credentials, a network connection, or media files.

```sh
python -m kaia_review examples/review_verdict.json
```

The sample represents a studio image whose clothing and technical checks passed. The backdrop failed review. The other checks have no recorded verdict.

```text
Identity: unassessed
Anatomy: unassessed
Skin: unassessed
Hands: unassessed
Clothing: pass
Scene: fail (fondo: Backdrop differs from the storyboard.)
Technical: pass
```

Change the sample’s scene status from `FAIL` to `PASS` and rerun the command to see how the inspector interprets the revised record. You can also import `qc_status` from `kaia_review` in your own Python code. The function returns a mapping from each check to a pair containing its status (`True`, `False`, or `None`) and any detail.

## Run the dashboard locally

Use Python 3.14 in a virtual environment. From the repository root, install the dashboard dependencies and start Streamlit.

```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

For a connected deployment, create `.streamlit/secrets.toml` locally. Set `DASHBOARD_PASSWORD` to a unique password, `GITHUB_TOKEN` to a token scoped to your own workflow-data repository, and `SYNC_REPO` to its owner and name. Set `SYNC_BRANCH` if your branch differs from `main`. The dashboard needs repository contents read access for previews and write access to record decisions. The local secrets file is excluded from Git.

A connected workflow also needs data from a compatible producer. Use the offline example above to inspect the verdict format before connecting a data source. When reporting a problem, share a minimal fictional record that reproduces it.

## License

The dashboard is distributed under the [Apache License 2.0](LICENSE). Bundled third-party tools retain their own notices.
