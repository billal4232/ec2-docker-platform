#!/bin/bash

dnf update -y
dnf install -y docker

systemctl enable --now docker
REGISTRY=$(echo ${ecr_uri} | cut -d'/' -f1)
aws ecr get-login-password --region ${aws_region} | docker login --username AWS --password-stdin $REGISTRY
docker pull ${ecr_uri}
docker run -d --restart unless-stopped -p 5000:5000 ${ecr_uri}