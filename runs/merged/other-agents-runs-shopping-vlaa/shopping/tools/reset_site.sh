#!/usr/bin/env bash
# Reset the Shopping site: replace its container with a fresh one from WebArena-Verified's slim image.
# Based on the `shopping` step of other_agents/reset_sites.sh. Last line: "shopping from here: http <code>".
set -uo pipefail
IMAGE=am1n3e/webarena-verified-shopping
URL=http://localhost:7770/
code() { curl -s -m 60 -o /dev/null -w '%{http_code}' "$URL" || true; }
wait_for() {  # wait_for <seconds> <regex of accepted codes>
    local end=$((SECONDS + $1)) c
    while [ $SECONDS -lt $end ]; do
        c=$(code); [[ $c =~ ^($2)$ ]] && return 0
        sleep 5
    done
    return 1
}
fail() { echo "$1"; echo "shopping from here: http $(code)"; exit 1; }

docker stop shopping >/dev/null 2>&1; docker rm -v shopping >/dev/null 2>&1
docker create --name shopping -p 7770:80 -p 7771:8877 "$IMAGE" >/dev/null || fail "docker create failed"
if [ ! -e /proc/net/if_inet6 ]; then   # no IPv6 in this kernel: nginx refuses to start with "listen [::]:80"
    tmp=$(mktemp -d)
    for f in $(cat /root/sh_vlaa_driver/nginx_ipv6_files.txt); do
        docker cp -q "shopping:$f" "$tmp/c.conf" && sed -i '/listen[[:space:]]*\[::\]/d' "$tmp/c.conf" \
            && docker cp -q "$tmp/c.conf" "shopping:$f" || fail "nginx fix failed for $f"
    done
    rm -rf "$tmp"
fi
docker start shopping >/dev/null || fail "docker start failed"
wait_for 600 '200|30[12378]' || fail "site not up after 600 s"

# Only if the site redirects to another host: set the base URL, as reset_sites.sh does.
loc=$(curl -sI -m 60 "$URL" | tr -d '\r' | awk 'tolower($1)=="location:"{print $2}')
if [ -n "$loc" ] && [[ $loc != http://localhost:7770/* ]]; then
    echo "redirects to $loc: setting the base URL"
    M=/var/www/magento2/bin/magento
    docker exec shopping $M setup:store-config:set --base-url='http://localhost:7770' &&
    docker exec shopping mysql -u magentouser -pMyPassword magentodb -e 'UPDATE core_config_data SET value="http://localhost:7770/" WHERE path = "web/secure/base_url";' &&
    docker exec shopping $M cache:flush || fail "setting the base URL failed"
fi
wait_for 300 200 || fail "no http 200"
echo "shopping from here: http $(code)"
