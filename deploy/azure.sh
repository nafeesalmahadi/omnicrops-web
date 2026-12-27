#!/usr/bin/env bash
# Sets up OmniCrops with HTTPS on a new Ubuntu server, for example an Azure virtual machine.
# Use inside the project folder on the server:   bash deploy/azure.sh NAME.centralindia.cloudapp.azure.com
# Run it again after "git pull" to update the site. Photos and accounts stay.
set -euo pipefail
cd "$(dirname "$0")/.."
DOMAIN=${1:-$(sed -n 's/^DOMAIN=//p' .env 2>/dev/null || true)}
if ! [[ $DOMAIN =~ ^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; then echo "Give the address of the server without https://, for example:  bash deploy/azure.sh omnicrops.centralindia.cloudapp.azure.com"; exit 1; fi

echo "1/5 Installing Docker ..."
if ! command -v docker >/dev/null || ! sudo docker compose version >/dev/null 2>&1; then
  sudo apt-get update -q && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2 curl
fi
if [ "$(free -m | awk '/^Mem/{print $2}')" -lt 3000 ] && [ ! -f /swapfile ]; then
  echo "    Little memory: adding 2 GB of swap"
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile >/dev/null && sudo swapon /swapfile && echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab >/dev/null
fi

echo "2/5 Getting the model ..."
BASE=$(grep -m1 '^https://' model/MODEL_URL.txt || true)
for f in omninet_lg.onnx model_info.json; do
  if [ ! -s "model/$f" ]; then
    curl -fL --retry 3 -o "model/$f.part" "${BASE%/}/$f" || { rm -f "model/$f.part"; echo "Could not download $f from $BASE. Make the GitHub release first or copy the file into the folder model."; exit 1; }
    mv "model/$f.part" "model/$f"
  fi
done
[ -f model/omninet_lg.onnx.data ] || curl -fsL -o model/omninet_lg.onnx.data "${BASE%/}/omninet_lg.onnx.data" || rm -f model/omninet_lg.onnx.data

echo "3/5 Writing the settings ..."
if [ ! -s .env ]; then
  KEY=$(head -c 48 /dev/urandom | base64 | tr -d '/+=\n')
  if [ -f .env.example ]; then sed "s|^SECRET_KEY=.*|SECRET_KEY=$KEY|; s|^DEBUG=.*|DEBUG=0|" .env.example > .env
  else printf 'SECRET_KEY=%s\nDEBUG=0\n' "$KEY" > .env; fi
  chmod 600 .env
fi
sed -i '/^DOMAIN=/d' .env && echo "DOMAIN=$DOMAIN" >> .env

echo "4/5 Building and starting (a few minutes the first time) ..."
sudo docker compose up -d --build

echo "5/5 Waiting for https://$DOMAIN ..."
JOB="0 3 * * * root cd $PWD && docker compose exec -T web python manage.py delete_old_photos"
echo "$JOB" | sudo tee /etc/cron.d/omnicrops >/dev/null
for _ in $(seq 1 40); do
  if curl -fsS "https://$DOMAIN/api/v1/health/" 2>/dev/null | grep -q '"ready": true'; then
    echo; echo "The site is online:  https://$DOMAIN"
    echo "Make your admin account now:  sudo docker compose exec web python manage.py createsuperuser"; exit 0
  fi
  sleep 5
done
echo "The site does not answer yet. Check that the ports 80 and 443 are open in Azure and that the DNS name is right. Then look here:"
echo "  sudo docker compose logs --tail 50"
exit 1
