---
title: Deploy a task manager with S3, EC2, and RDS MySQL
diataxis: Tutorial
domain: cloud-infrastructure
topic: aws
source: DEV.to Tech News
source_url: https://dev.to/nivetha_001/from-code-to-cloud-my-first-aws-full-stack-deployment-ec2-s3-rds-5463
date: 2027-01-01
keywords:
- knowledge-base
- aws
- cloud-infrastructure
- tutorials
---
# Deploy a task manager with S3, EC2, and RDS MySQL

This tutorial summarizes a hands-on walkthrough for a Flask task manager with a static frontend in S3, a backend on EC2, and MySQL in RDS. The architecture is:

```text
Browser → S3 static frontend → EC2: Nginx → Gunicorn → Flask → RDS MySQL
```

![AWS task manager architecture](aws-task-manager-ec2-s3-rds.svg)

## 1. Create the VPC and subnets

The walkthrough uses a VPC with CIDR `10.0.0.0/16` in `ap-south-1` and three subnets across two Availability Zones:

- Public: `10.0.1.0/24` in `ap-south-1a`
- Private 1: `10.0.2.0/24` in `ap-south-1a`
- Private 2: `10.0.3.0/24` in `ap-south-1b`

Place EC2 in the public subnet and RDS across the private subnets.

## 2. Configure routing

Attach an Internet Gateway and associate route tables as follows:

- Public route table: `0.0.0.0/0` points to the Internet Gateway.
- Private route tables: retain the local VPC route and add no direct Internet Gateway route.

## 3. Restrict security groups

The example creates an EC2 security group with inbound SSH port 22 and HTTP port 80. The RDS security group allows MySQL port 3306 only when the source is the EC2 security group, rather than opening the database to the public internet.

For production, also restrict SSH to an administrator CIDR or use a managed access path, enable HTTPS, and store database credentials in a secrets manager.

## 4. Prepare the EC2 backend

The example launches Amazon Linux 2023 on a `t3.micro` instance. It installs Python, Git, Nginx, and MySQL client tooling:

```shell
sudo dnf install python3 python3-pip git nginx -y
sudo dnf install python3-virtualenv -y
```

Clone the application, create a virtual environment, and install dependencies:

```shell
git clone https://github.com/NivethaG-01/Task-Manager-RDS.git
cd Task-Manager-RDS/Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install python-dotenv gunicorn
```

The Flask application exposes `GET /tasks` and `POST /tasks`.

## 5. Create the private database

The walkthrough configures RDS MySQL 8.4 with:

- instance class `db.t3.micro`;
- database name `taskdb`;
- 20 GiB storage;
- public access disabled;
- private DB subnet group.

## 6. Connect the frontend and backend

Host the static HTML, CSS, and JavaScript in S3 and configure the frontend to call the EC2 backend. Nginx receives requests and forwards them to Gunicorn; Flask uses MySQL Connector to access RDS.

Test the API with the EC2 address:

```text
http://<ec2-address>/tasks
```

A JSON response of `[]` confirms reachability and an empty task list. Also open the S3 website endpoint to verify that the frontend loads.

## References

- [From Code to Cloud: My First AWS Full-Stack Deployment](https://dev.to/nivetha_001/from-code-to-cloud-my-first-aws-full-stack-deployment-ec2-s3-rds-5463) — original RSS article
- [Task-Manager-RDS source repository linked by the article](https://github.com/NivethaG-01/Task-Manager-RDS)
