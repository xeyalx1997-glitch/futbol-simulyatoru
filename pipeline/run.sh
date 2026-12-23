#!/bin/bash
# Usage: copy this folder somewhere empty, then: bash run.sh
# Downloads fresh results and fixtures, rebuilds site/{meta,teams,fixtures,h2h}.json. Exit 0 and "RESULT OK" = safe to publish.
cd "$(dirname "$0")" || exit 1
mkdir -p data/fd data/fdl data/of site; : > failed
get(){ curl -sfL -m 90 --retry 2 -o "$1.tmp" "$2" && [ -s "$1.tmp" ] && mv "$1.tmp" "$1" || { rm -f "$1.tmp"; echo "$2" >> failed; }; }
S=2627; Y=2026; FD=https://football-data.co.uk; GH=https://raw.githubusercontent.com
get data/matches.csv $GH/xgabora/Club-Football-Match-Data-2000-2025/main/data/Matches.csv &
get data/intl.csv $GH/martj42/international_results/master/results.csv &
get data/of/2024-25.uefa.cl.json $GH/openfootball/football.json/master/2024-25/uefa.cl.json &
get data/fixtures.csv $FD/fixtures.csv & get data/fixnew.csv $FD/new_league_fixtures.csv &
for d in E0 E1 E2 E3 EC SC0 SC1 SC2 SC3 D1 D2 I1 I2 SP1 SP2 F1 F2 N1 B1 P1 T1 G1; do get data/fd/$d.csv $FD/mmz4281/$S/$d.csv & done; wait
for d in ARG AUT BRA CHN DNK FIN IRL JPN MEX NOR POL ROU RUS SWE SWZ USA; do get data/fd/$d.csv $FD/new/$d.csv & done
for s in epl championship la-liga serie-a bundesliga ligue-1 ligue-2 eredivisie primeira-liga super-lig scottish-premiership champions-league europa-league; do get data/fdl/$s.json https://fixturedownload.com/feed/json/$s-$Y & done; wait
[ -s failed ] && { echo "RESULT PROBLEM downloads failed:"; cat failed; exit 3; }
python3 build.py
