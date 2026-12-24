#!/usr/bin/env bash
# Reset the reddit site: replace container "forum" with a fresh one from WebArena-Verified's slim image.
# Based on the forum step of other_agents/reset_sites.sh.
set -uo pipefail
IMAGE=am1n3e/webarena-verified-reddit
U=MarvelsGrantMan136
docker rm -f -v forum >/dev/null 2>&1 || true
docker create --name forum -p 9999:80 -p 9998:8877 "$IMAGE" >/dev/null || { echo "docker create failed"; exit 1; }
# This machine has no IPv6, so nginx refuses to start with "listen [::]:80": use its config without those lines.
if [ ! -e /proc/net/if_inet6 ]; then
    T=$(mktemp -d)
    for d in http.d conf.d; do
        docker cp -q "forum:/etc/nginx/$d/default.conf" "$T/$d" && sed -i '/listen *\[::\]/d' "$T/$d" &&
            docker cp -q "$T/$d" "forum:/etc/nginx/$d/default.conf" || { echo "nginx config fix failed"; exit 1; }
    done
    rm -rf "$T"
fi
docker start forum >/dev/null || { echo "docker start failed"; exit 1; }
code=000
for i in $(seq 1 120); do   # up to 10 minutes: the slim image unpacks its data on first start
    code=$(curl -s -m 20 -o /dev/null -w '%{http_code}' http://localhost:9999/ || true)
    [ "$code" = 200 ] && { echo "forum up (http 200) after ~$((i*5))s"; break; }
    sleep 5
done
if [ "$code" = 200 ]; then
    # Trusted-account step of the original setup; only if the slim image has the same database.
    if docker exec -u postgres forum psql postmill -qAtc 'SELECT 1' >/dev/null 2>&1; then
        r=$(docker exec -u postgres forum psql postmill -qAt -c "UPDATE users SET trusted = true WHERE username = '$U' RETURNING 'trusted: ' || username" 2>&1)
        echo "trusted-account step: ${r:-no such user}"
        case "$r" in "trusted: $U") ;; *) echo "trusted-account step FAILED";; esac
    else
        echo "trusted-account step skipped: no 'psql postmill' in this image"
    fi
fi
code=$(curl -s -m 60 -o /dev/null -w '%{http_code}' http://localhost:9999/ || true)
echo "reddit from here: http $code"
[ "$code" = 200 ]
