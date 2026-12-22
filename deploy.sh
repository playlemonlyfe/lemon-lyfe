#!/bin/bash
# Deploys the server code (Cloud Functions), the database rules and the indexes.
# Run from Cloud Shell: cd ~/lemon-lyfe && git pull && bash deploy.sh
set -eo pipefail
cd "$(dirname "$0")"
(cd functions && npm ci --silent && node test.js)
firebase deploy --only functions,firestore --project lemon-lyfe 2>&1 | tail -20
echo "DEPLOY FINISHED"
