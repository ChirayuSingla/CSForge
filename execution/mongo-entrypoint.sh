#!/bin/sh
set -eu
mongod --bind_ip 127.0.0.1 --port 27017 --dbpath /data/db --replSet csforge --wiredTigerCacheSizeGB 0.25 --wiredTigerEngineConfigString 'log=(file_max=10MB,prealloc=false)' --setParameter indexBuildMinAvailableDiskSpaceMB=16 --noscripting --fork --logpath /tmp/mongod.log >/tmp/startup.log 2>&1
exec mongosh --quiet --norc --file /opt/csforge/mongo_playground.js
