# ec2-docker-platform

A Dockerized Flask web app running on EC2, behind an Application Load Balancer, scaled by an Auto Scaling Group, with the Docker image stored in ECR. All infrastructure deployed with Terraform. Python/boto3 scripts handle deployment automation.

---

## Architecture

```
Internet
    │
    ▼
ALB (public subnets, eu-north-1a + eu-north-1b)
    │
    ▼
ASG Target Group
    │
  ┌─┴─────────────┐
  │               │
EC2 (AZ-a)    EC2 (AZ-b)
[Docker]      [Docker]
  └── pulls image from ECR
```

---

## Services Used

| Service | Purpose |
|---|---|
| VPC | Custom network — 2 public subnets across 2 AZs |
| ECR | Private Docker image registry |
| EC2 | Amazon Linux 2023, runs Docker container via user data |
| ALB | HTTP load balancer, health checks on `/health` port 5000 |
| ASG | Min 1, max 3 instances, CPU-based scaling at 70% |
| IAM | EC2 instance profile — grants ECR pull permission without hardcoded credentials |
| Terraform | Full infrastructure as code, remote state in S3 |
| Python/boto3 | Deployment and health automation scripts |

---

## App Endpoints

| Endpoint | Returns |
|---|---|
| `/` | HTML page confirming app is running |
| `/health` | `{"status": "ok"}` — used by ALB health checks |
| `/info` | `{"hostname": "..."}` — shows which EC2 instance responded |

Hitting `/info` repeatedly behind the ALB returns different hostnames — confirming traffic is distributed across instances.

---

## Project Structure

```
ec2-docker-platform/
├── app/
│   ├── app.py              # Flask app with 3 endpoints
│   ├── requirements.txt    # Flask dependency
│   └── Dockerfile          # Build instructions
├── terraform/
│   ├── main.tf             # All infrastructure resources
│   ├── variables.tf
│   ├── outputs.tf
│   ├── terraform.tfvars
│   ├── providers.tf        # AWS provider + S3 remote state
│   └── user_data.sh        # EC2 bootstrap script
├── scripts/
│   ├── deploy_new_image.py     # Triggers ASG instance refresh after new ECR push
│   ├── asg_health_report.py    # Lists all ASG instances with health status and AZ
│   └── scale_manual.py         # Sets ASG desired capacity manually
└── README.md
```

---

## Deployment Flow

### First deploy

```bash
cd terraform
terraform init
terraform apply
```

### Deploy a new app version

```bash
# 1. Build new image
cd app
docker build -t ec2-docker-platform .

# 2. Push to ECR
docker tag ec2-docker-platform:latest <ecr-uri>:latest
docker push <ecr-uri>:latest

# 3. Trigger instance refresh
cd scripts
python deploy_new_image.py
```

ASG replaces instances one by one. Running instances stay healthy during the rollout.

---

## Known Behaviour — Downtime During Single-Instance Refresh

When ASG is running only 1 instance (scaled down due to low CPU), triggering an instance refresh causes 2–3 minutes of downtime. The single instance is terminated before the replacement is ready.

With 2+ instances and `MinHealthyPercentage: 50`, ASG keeps one instance healthy while replacing the other — zero downtime rolling deployment.

In production, `desired_capacity` should always be at least 2 for zero-downtime deployments.

---

## Scripts

### `deploy_new_image.py`
Triggers an ASG instance refresh after a new Docker image is pushed to ECR. Uses `MinHealthyPercentage: 50` to ensure rolling replacement with no downtime (requires 2+ instances).

### `asg_health_report.py`
Queries the ASG and prints a formatted table of all instances — Instance ID, Availability Zone, Lifecycle State, and Health Status.

### `scale_manual.py`
Sets ASG desired capacity to a specific number. Useful for manually scaling up before expected traffic spikes.

---

## Key Concepts Demonstrated

- Docker image built locally, stored in private ECR, pulled automatically by EC2 on boot
- IAM instance profile grants EC2 permission to pull from ECR — no credentials stored on the instance
- EC2 user data bootstraps Docker and runs the container without any manual SSH
- ALB health checks use the `/health` endpoint to route traffic only to healthy containers
- ASG instance refresh enables zero-downtime deployments when running 2+ instances
- Remote Terraform state stored in S3 with encryption and state locking