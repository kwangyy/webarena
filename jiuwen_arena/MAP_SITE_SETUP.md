# Setting up the WebArena map site from scratch

This guide builds the OpenStreetMap site that WebArena's map tasks use, on a fresh Linux server with Docker. It records what worked for us in December 2026, after the original data sources went offline, and the fixes the setup needed before tasks could run.

**Time:** about 1.5–2 days end to end, almost all of it unattended. The Nominatim search import alone took about 27 hours on a shared 4-CPU server.
**Disk:** reserve at least 350 GB free during setup. The finished site uses about 230 GB.

## 1. What the map site is

WebArena's map site is the OpenStreetMap website plus four back-end services, all built from one OpenStreetMap extract of the US Northeast:

| Part | Software | What it does | Data |
|---|---|---|---|
| Website | openstreetmap-website (Rails) | The pages: map, search, directions | Small Postgres database |
| Map tiles | mod_tile / renderd | Draws the map images | Tile database (Postgres + PostGIS) |
| Routing | OSRM (car, bike, foot) | Directions and travel times | Three routing data folders |
| Search | Nominatim 4.2 | Place search and addresses | Nominatim database (Postgres + PostGIS) |

We use the single-container image from WebArena-Verified, `am1n3e/webarena-verified-map:latest` (about 1.2 GB). It runs all of these behind one Apache on container port 8080:

- `/` is the website.
- `/tile/` serves map tiles.
- `/osrm/routed-{car,bike,foot}/` serves routing.
- `/nominatim/` serves search.

The image carries the software but not the data. The data lives in Docker volumes that you fill yourself (sections 3–5).

## 2. Where the data comes from

The original data was in the S3 bucket `s3://webarena-map-server-data/`, but it has returned **403 Access Denied** to anonymous downloads since about 2026-11-18. See `ServiceNow/webarena-verified#63` and `web-arena-x/webarena#279`, and check them before you start: if the bucket is open again, prefer it, especially for `nominatim_volumes.tar`.

Until then, use the unofficial Hugging Face mirror **`kkzhii/webarena-images`** (no checksums are published):

| File | Size | Use it? | Contents |
|---|---|---|---|
| `osm_tile_server.tar` | 41.3 GB | Yes | Tile database. Its size matches the original. |
| `osrm_routing.tar` | 21.3 GB | Yes | Routing data for car, bike and foot. Its size matches the original. |
| `osm_dump.tar` | 1.88 GB | Yes | `us-northeast-latest.osm.pbf` (2023-07-01) and `wikimedia-importance.sql.gz`, the inputs for rebuilding search. |
| `nominatim_volumes.tar` | 1.13 GB | **No** | Truncated: `tar` stops with "Unexpected EOF". This is why search has to be rebuilt (section 5). |

Base URL: `https://huggingface.co/datasets/kkzhii/webarena-images/resolve/main/<file>`

## 3. Download

Download on the server, never on a laptop. Use a working folder with plenty of space; ours was `/home/kwangyang/webarena-images/map`.

```bash
M=/path/to/webarena-images/map   # your working folder
mkdir -p $M && cd $M
for f in osm_tile_server.tar osrm_routing.tar osm_dump.tar; do
  wget -c --show-progress --progress=dot:giga \
    https://huggingface.co/datasets/kkzhii/webarena-images/resolve/main/$f
done
docker pull am1n3e/webarena-verified-map:latest
docker pull mediagis/nominatim:4.2
```

- `wget -c` resumes an interrupted download.
- Run long downloads with `nohup` or inside `tmux`, so they survive a dropped SSH session.

## 4. Unpack the tile and routing data into volumes

The volume names must be exactly these, because section 6 mounts them by name:

```bash
M=/path/to/webarena-images/map
x() { vol=$1; tarf=$2; path=$3; strip=$4
  docker volume create $vol >/dev/null
  docker run --rm -v $vol:/dst -v $M:/src:ro alpine \
    sh -c "tar xf /src/$tarf -C /dst --strip-components=$strip $path"
  echo "done $vol"; }
x webarena_verified_map_routing_car  osrm_routing.tar car  1
x webarena_verified_map_routing_bike osrm_routing.tar bike 1
x webarena_verified_map_routing_foot osrm_routing.tar foot 1
x webarena_verified_map_tile_db osm_tile_server.tar projects/ogma3/docker/volumes/osm-data/_data 6
```

After this finishes, you can delete the two large tars to free about 63 GB.

## 5. Rebuild the search database (Nominatim)

This step is the long one. It imports the same 2023 extract into Nominatim 4.2, the same version the original site used.

```bash
M=/path/to/webarena-images/map
mkdir -p $M/osm_dump && tar xf $M/osm_dump.tar -C $M/osm_dump --strip-components=1
ls $M/osm_dump   # expect us-northeast-latest.osm.pbf and wikimedia-importance.sql.gz
# If the files land in a subfolder, adjust --strip-components or the -v path below.

docker volume create webarena_verified_map_nominatim_db
docker volume create webarena_verified_map_nominatim_flatnode
docker run -d --name nominatim-import --shm-size=1g \
  -e IMPORT_STYLE=extratags \
  -e PBF_PATH=/nominatim/data/us-northeast-latest.osm.pbf \
  -e IMPORT_WIKIPEDIA=/nominatim/data/wikimedia-importance.sql.gz \
  -e THREADS=4 \
  -v $M/osm_dump:/nominatim/data \
  -v webarena_verified_map_nominatim_db:/var/lib/postgresql/14/main \
  -v webarena_verified_map_nominatim_flatnode:/nominatim/flatnode \
  mediagis/nominatim:4.2
```

- `IMPORT_STYLE=extratags` keeps tags such as phone, website, opening hours and operator, which some tasks ask about.
- `THREADS` should match your CPU count. More CPUs and RAM make this much faster.

Follow progress with `docker logs -f nominatim-import`. Our timings on a busy 4-CPU, 31 GB server:

| Stage | Time | What happens |
|---|---|---|
| osm2pgsql load | about 2 h | Reads the extract. Every point's coordinates go into the 82 GB flatnode file, and every named or addressable object into a raw `place` table. |
| Indexing, rank 0 to 30 | **about 24 h** | Computes each place's full address and search terms. Rank 30 alone is 11.4 million places. |
| Postcodes and search indexes | about 40 min | Builds the postcode table and the word indexes. |

The import is done when the log says **"Nominatim is ready to accept requests"**. Then remove the import container; the data stays in the two volumes:

```bash
docker stop nominatim-import && docker rm nominatim-import
```

**Recommended extras.** We did not run these; see section 9.

```bash
# Make "restaurants near X"-style searches work. Our build lacks this, and agents waste many steps on it.
docker exec nominatim-import nominatim special-phrases --import-from-wiki --project-dir /nominatim
# Optional, once you are sure no OSM updates will ever be applied: drop the update-only tables,
# after which the 82 GB flatnode volume is no longer needed.
docker exec nominatim-import nominatim freeze --project-dir /nominatim
```

Run both **before** removing the import container. Special phrases are fetched from the OSM wiki, so the server needs internet access. Restart the import container afterwards if the commands need the database running.

## 6. Start the map site

```bash
docker run -d --name webarena-verified-map --restart unless-stopped \
  -p 3000:8080 -p 3001:8877 \
  -v webarena_verified_map_tile_db:/data/database \
  -v webarena_verified_map_routing_car:/data/routing/car \
  -v webarena_verified_map_routing_bike:/data/routing/bike \
  -v webarena_verified_map_routing_foot:/data/routing/foot \
  -v webarena_verified_map_nominatim_db:/data/nominatim/postgres \
  -v webarena_verified_map_nominatim_flatnode:/data/nominatim/flatnode \
  -v webarena_verified_map_website_db:/var/lib/postgresql/14/main \
  -v webarena_verified_map_tiles:/data/tiles \
  -v webarena_verified_map_style:/data/style \
  am1n3e/webarena-verified-map:latest
until curl -sf -o /dev/null http://localhost:3000/; do sleep 15; done; echo "site up"
```

- `website_db`, `tiles` and `style` don't need to be created first: Docker creates them, and the image fills them on first start.
- The site is then at `http://<server-ip>:3000`. Port 3001 is the container's control endpoint.

## 7. Required fixes

The image needs these before the Directions page and restarts work. They live inside the container, so **redo them whenever the container is recreated** (`docker rm` + `docker run`), or build them into your own image (section 9).

### 7.1 Stale compressed JavaScript breaks Directions

The image corrects the site's JavaScript to use relative `/nominatim/` and `/osrm/` paths, but only in the plain `.js` files. The pre-compressed copies (`.js.gz` and `.js.br`) still point at `http://localhost:8080/...`, and browsers download those. From a browser, `localhost:8080` is the user's own machine. So every typed place name fails to resolve, and Directions says "Couldn't find a route".

Fix: move the stale compressed copies aside, so the corrected plain files are served:

```bash
docker exec webarena-verified-map sh -c '
mkdir -p /app/stale_compressed_assets; cd /app/public/assets
for f in $(ls *.gz); do
  if zcat $f | grep -q localhost:8080; then b=${f%.gz}; mv $f $b.br /app/stale_compressed_assets/ 2>/dev/null; echo "moved $b"; fi
done'
```

**Do not** edit `/app/config/settings.local.yml`. Its `localhost:8080` values are used by the server itself and are correct; changing them breaks sidebar search.

Browsers that loaded the site before the fix keep the broken script cached. Use a hard reload (Ctrl+Shift+R) or a private window. Agent browsers start with an empty cache, so they aren't affected.

### 7.2 Apache won't start after a container restart

After `docker restart`, Apache often refuses to start because of a leftover lock file. The log shows `apache2 entered FATAL state, too many start retries`, and the whole site is unreachable. Fix:

```bash
docker exec webarena-verified-map rm -f /var/run/apache2/apache2.pid
docker restart webarena-verified-map
```

Run the `rm` before every planned restart. If the site is already down, run the same two commands.

## 8. Warm the tile cache and check everything

Pre-render tiles, so that pages load quickly (30 s tile renders time out agents on a busy server):

```bash
docker exec webarena-verified-map python3 /warmup_tiles.py --zoom-max 12 --parallel 4
# We got 33,529 of 33,864 tiles; a few hundred time-outs are fine.
```

Check each service:

```bash
H=http://localhost:3000
curl -s "$H/nominatim/search?q=Carnegie%20Mellon%20University&format=json&limit=1" | head -c 200; echo
for m in car bike foot; do
  curl -s "$H/osrm/routed-$m/route/v1/driving/-79.9436,40.4443;-79.9532,40.4406?overview=false" | head -c 60; echo
done
```

You should see a CMU result, then `{"code":"Ok"` three times. Then check the page itself in a browser (or headless Playwright): open
`http://<server-ip>:3000/directions?engine=fossgis_osrm_car&from=AMC%20Waterfront&to=Carnegie%20Mellon%20University`
It should show a distance, a time and turn-by-turn steps. In the browser console, `OSM.NOMINATIM_URL` must be `"/nominatim/"`; if it shows `localhost:8080`, redo fix 7.1.

Finally, point the task runner at the site: in the WebArena `.env`, set `MAP=<server-ip>:3000`.

## 9. Known differences from the original, and how to save time next time

### Differences from the original site

- **Address strings.** Our rebuilt search computes some addresses differently, so 4 of the 109 runnable map tasks cannot pass:
  - Tasks 7 and 9: the Pittsburgh airport is at "Defense Avenue, Moon Township, 15108"; the reference says "Southern Beltway, Findlay Township, 15231".
  - Task 10: the Buffalo airport is on "Aero Drive"; the reference says "Holtz Drive".
  - Task 762: Carnegie Hall is on "7th Avenue"; the reference says "West 57th Street".

  The places and postcodes for the other tasks we checked all match.
- **"near" searches return nothing,** because special phrases were not imported (see section 5). Category words like "cafe" also don't search by category; they only match words in names.
- **Place pages (`/node/…`, `/way/…`) return 404,** because the website database holds no OSM objects. Search results still show each place's details.
- **Route times** match the references to within a few minutes.

### Save the result

A rebuild costs about 1.5 days, a restore a few hours or less:

1. **Optionally run `nominatim freeze` first** (section 5), so the flatnode volume needn't be kept.
2. **Save the volumes.** Stop the container and archive each `webarena_verified_map_*` volume, e.g. `docker run --rm -v <vol>:/v -v $PWD:/out alpine tar cf /out/<vol>.tar -C /v .`. Record a SHA-256 checksum for each file.
3. **Store them off the server,** e.g. Google Drive via `rclone`. The remote needs the `drive` scope, not `drive.readonly`. Or use a DigitalOcean volume or droplet snapshot, which restores in minutes.
4. **Build fixes 7.1 and 7.2 into your own image:** a small Dockerfile `FROM am1n3e/webarena-verified-map:latest` that deletes the stale `.js.gz`/`.js.br` files and removes `apache2.pid` at startup.

Sizes of the finished volumes: Nominatim database 35 GB, flatnode 82 GB, tile database and routing roughly 60 GB unpacked, plus the tile cache.

## 10. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Directions: "Couldn't find a route" for typed names | Stale compressed JS pointing at `localhost:8080` | Fix 7.1, then hard-reload the browser |
| Whole site unreachable after a restart | Leftover `apache2.pid` | Fix 7.2 |
| Tiles take 30 s or show as 404 | Tiles rendered on demand on a busy server | Warm the cache (section 8) |
| Sidebar search returns nothing after editing settings | `settings.local.yml` was changed | Restore it to the `http://localhost:8080/...` values and restart |
| Search finds a place but its page is 404 | No OSM objects in the website database | Expected; use the search result's text |
| `nominatim_volumes.tar` fails with "Unexpected EOF" | The mirror's copy is truncated | Rebuild (section 5) |
| Agent tasks can't reach the site | `MAP` in `.env` is wrong | Set it to `<server-ip>:3000` |
