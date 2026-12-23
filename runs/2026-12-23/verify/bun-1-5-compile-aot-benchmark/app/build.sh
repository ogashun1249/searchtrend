#!/bin/bash
# 各サーバーを bundle(JIT用) と bun compile で作る
cd "$(dirname "$0")"; B=./node_modules/.bin/bun
t(){ local s=$(date +%s%N); "$@" > out/build.txt 2>&1; local r=$?; local e=$(date +%s%N); echo "exit=$r $(( (e-s)/1000000 ))ms : $*"; tail -4 out/build.txt; }
for s in express http hono-bun; do
  t $B build src/$s.ts --target=bun --minify --production --outfile=dist/$s.bun.js
  t $B compile src/$s.ts --outfile=dist/$s.aot
  t $B compile --trim src/$s.ts --outfile=dist/$s.trim
  t $B compile --no-aot src/$s.ts --outfile=dist/$s.noaot
done
for s in express http hono-node; do t $B build src/$s.ts --target=node --minify --production --outfile=dist/$s.node.mjs; done
ls -l dist
