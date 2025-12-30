#!/usr/bin/env bash
set -euo pipefail

REDIS_PASSWORD="${REDIS_PASSWORD:-zjsj123}"
CONTAINER_NAME="${CONTAINER_NAME:-redis-master}"
IMAGE="${IMAGE:-redis:7}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Please install Docker first."
  exit 1
fi

echo "Pulling image ${IMAGE}..."
docker pull "${IMAGE}"

if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
  echo "Container ${CONTAINER_NAME} exists. Stopping and removing..."
  docker stop "${CONTAINER_NAME}" || true
  docker rm "${CONTAINER_NAME}" || true
fi

echo "Starting Redis container ${CONTAINER_NAME} on port 6379..."
docker run -d \
  --name "${CONTAINER_NAME}" \
  -p 6379:6379 \
  --restart always \
  "${IMAGE}" \
  redis-server \
  --requirepass "${REDIS_PASSWORD}" \
  --protected-mode no \
  --bind 0.0.0.0 \
  --appendonly yes

echo "Redis started."
echo "Connect from local with:"
echo "  redis-cli -h <server-ip> -p 6379 -a ${REDIS_PASSWORD}"
