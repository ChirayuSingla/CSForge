FROM mongo:8.0
COPY execution/mongo_playground.js /opt/csforge/mongo_playground.js
COPY execution/mongo-entrypoint.sh /opt/csforge/mongo-entrypoint.sh
ENTRYPOINT ["/bin/sh", "/opt/csforge/mongo-entrypoint.sh"]
