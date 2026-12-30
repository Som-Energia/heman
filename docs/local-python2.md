# Run the Python 2 API locally

This Docker environment uses Python 2.7.17 and a cleaned-up dependency inventory
based on testing. Retained packages keep their original versions. Database access
requires your VPN and the corresponding permissions.

## Start

1. Connect the VPN.
2. Fill in `MONGO_URI` and `POSTGRESQL_URI` in `.env.local` at the repository root.
   If that file does not exist, copy `.env.local.example` to `.env.local`.
   Include the database name in both URLs. Use URL-encoded credentials where
   necessary. Match the backend settings to testing if it overrides the defaults.
3. Build and start from the repository root:

   ```sh
   docker compose up --build
   ```

The API is published at `http://127.0.0.1:5000`. Stop it with Ctrl+C, then remove
the stopped container with `docker compose down`.

`.env.local` is excluded from Git and the image. Compose reads its values
literally (requires Compose 2.30 or later), including `$` in credentials. Do not
paste `docker compose config` output: it can include the environment values.

## Check the environment

```sh
docker compose run --rm api python --version
docker compose run --rm api python -m pip --version
docker compose run --rm api python -m pip show setuptools wheel
docker compose run --rm api python -m pip check
docker compose run --rm api python docker-check-dependencies.py
docker compose run --rm api python docker-entrypoint.py --check
```

The launcher checks URL shape, DNS and TCP connectivity without printing URLs or
underlying connection errors. This does **not** verify database authentication,
permissions, queries, or that PostgreSQL has the expected schema. Those are
verified by making a known API request using your own testing token.

Compare the HTTP status and parsed JSON against the same request on testing,
including curve ordering, values and timestamps. Do not put tokens in Git.

## What this reproduces

| Component | Source |
| --- | --- |
| Python | `2.7.17` |
| pip / setuptools / wheel | `20.3.4` / `44.1.1` / `0.36.2` |
| Dependencies | `requirements-testing-py2.txt`, the post-cleanup testing inventory |
| Original inventory | `requirements-testing-py2-original.txt`, preserved for reference |
| Application | The checkout used as the Docker build context |
| Databases | Your URLs in `.env.local` |

The application is loaded directly from `/app`; its `setup.py` is not executed,
so it cannot reintroduce the different constraints from `requirements.txt`.
The distro metadata entry `pkg-resources==0.0.0` and the editable Git installation
of heman are omitted from the inventory. Transitive requirements missing from
the supplied inventory may still be resolved during installation; use `pip
freeze` inside the container to inspect the effective environment.

The post-cleanup inventory removes `amoniak`, `empowering`, `rq`, `redis`,
`marshmallow`, `arrow`, `mock`, `ERPpeek`, `libsaas`, `modeldict`, and `times`.
These packages are not required by the retained application or its dependency
graph. The original inventory is a historical reference, not the Docker install
input. Rebuild the image to apply the cleanup; existing images retain the old
packages.

To rebuild and check dependencies without starting the API or accessing databases:

```sh
docker compose build api
docker compose run --rm api python docker-check-dependencies.py
```

### Known conflict inherited from testing

`Flask-PyMongo==2.3.0` declares `PyMongo>=3.3`, whereas testing has
`pymongo==2.9.5`. The image deliberately preserves both supplied versions.
`pip check` therefore exits with an error for this exact conflict. The build's
`docker-check-dependencies.py` permits only that specific conflict and rejects
any other dependency errors. Application creation has been smoke-tested with a
dummy MongoDB URL; authenticated database requests still need your VPN and URLs.
The base image's incidental `virtualenv` package is removed because it is absent
from the testing inventory and introduces an unrelated metadata conflict.

The editable reference supplied from testing was `704e499fd776b914c984f6aab59c7ca3620e1ad5`.
That object is not present locally. Confirm `git rev-parse HEAD` and
`git status --short` in testing before claiming an exact application match.
This configuration runs the current checkout; it does not fetch or switch code.
Rebuild after code changes. Python 3 and Poetry are the next migration phase.

## Troubleshooting

- **Missing or invalid URL:** fill in `.env.local`, including a database name.
- **TCP failure:** check the VPN, DNS and firewall from Docker. Host access alone
  does not establish container access.
- **Authentication or query failure:** TCP connectivity is insufficient; verify
  database credentials, permissions, schema and the backend settings locally.
- **Build failure:** retain the failing package name and build error. Python 2
  dependencies may need native compilation; do not silently update pinned versions.
- **Tests cannot import `testdata.curves`:** the repository's `testdata` link is
  unresolved in this checkout and is excluded from the image. The existing
  integration suite needs its dataset before it can validate the application.
