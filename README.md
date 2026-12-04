# Lab: Deploy and Scale a Containerized Web Application Using Amazon ECS

## Lab overview and objectives

In this lab, you will deploy a containerized Flask web application from Docker Hub to Amazon Elastic Container Service (ECS) using AWS Fargate. You will run one task, access the application, and scale the service to four tasks.
Each task runs the same Flask application on port 8080 and displays its container hostname. The tasks run in an existing public subnet in the default VPC. Each task has its own network interface, private IP and public IP.

![ECS architecture](architecture/lab_architecture.png)


## Task 1: Create a security group

1. Search for **VPC** in the AWS Console and open **Security groups**.
2. Choose **Create security group**.
3. Configure the following:

| Setting | Value |
|---|---|
| Security group name | `ecs-web-sg` |
| Description | Allow access to the web application |
| VPC | Existing default VPC |

Under **Inbound rules**, choose **Add rule**:

| Type | Port range | Source type |
|---|---|---|
| Custom TCP | 8080 | Anywhere-IPv4 (`0.0.0.0/0`) |

Under **Outbound rules**, retain the default rule:

| Type | Destination type |
|---|---|
| All traffic | Anywhere-IPv4 (`0.0.0.0/0`) |

4. Choose **Create security group**.

> **Security note:** Inbound access from anywhere is used only for this short-lived lab with non-sensitive content. Prefer My IP or an authorized client CIDR Do not use unrestricted access for a production deployment. Delete the lab resources when finished.


## Task 2: Create an ECS cluster

1. Search for **Elastic Container Service** and open Amazon ECS.
2. Choose **Clusters → Create cluster**.
3. Configure:

| Setting | Value |
|---|---|
| Cluster name | `cloud-lab-cluster` |
| Infrastructure | Fargate only |
| Monitoring | Default; do not enable additional monitoring |

4. Leave the remaining settings unchanged and choose **Create**.


## Task 3: Create a task definition

1. In Amazon ECS, choose **Task definitions → Create new task definition**.
2. Configure the task definition:

| Setting | Value |
|---|---|
| Task definition family | `web-app` |
| Launch type | AWS Fargate |
| Operating system / architecture | Linux/X86_64 |
| Network mode | `awsvpc` |
| CPU | 0.25 vCPU |
| Memory | 0.5 GB |
| Task role | None |
| Task execution role | LabRole |

3. Under **Container details**, configure:

| Setting | Value |
|---|---|
| Name | `web-app` |
| Image URI | `yevdokimova/cloud-computing-lab:v2` |
| Essential container | Yes |
| Private registry authentication | Disabled |
| Container port | 8080 |
| Protocol | TCP |
| Port name  | `web-app-8080-tcp` |
| App protocol | HTTP |

Remove any default port 80 mapping. Disable optional log collection and leave the other settings unchanged. Choose **Create**.

The task definition should appear as `web-app:1` (or the latest revision if the family already exists). A task definition describes how to run a container; it does not start one by itself.

The image is available on [Docker Hub](https://hub.docker.com/r/yevdokimova/cloud-computing-lab/tags). Its source code is in `/app`.


## Task 4: Create an ECS service

1. Open **ECS → Clusters → cloud-lab-cluster → Services**.
2. Choose **Create** (not Create with Express Mode).
3. Configure:

| Setting | Value |
|---|---|
| Task definition family | `web-app` |
| Revision | Latest |
| Service name | `web-service` |
| Compute option | Launch type |
| Launch type | FARGATE |
| Platform version | LATEST |
| Scheduling strategy | Replica |
| Desired tasks | 1 |
| Deployment strategy | Rolling update |

4. Under **Networking**, configure:

| Setting | Value |
|---|---|
| VPC | Existing default VPC |
| Subnets | Select one existing public subnet; remove the others |
| Security group | Use existing `ecs-web-sg`; remove the default group if selected |
| Public IP | Turned on |

A public subnet has a route `0.0.0.0/0` to an Internet Gateway (`igw-...`). To verify, open **VPC → Subnets**, select the subnet and inspect its route table.

5. Leave load balancing, Service Connect, service discovery, service auto scaling and ECS Exec disabled. Choose **Create**.
6. Open the service and verify that one task reaches **Running**.


## Task 5: Access the web application

1. Open `web-service` and select the **Tasks** tab.
2. Select the running task and locate its **Public IP** under **Networking**.
3. Open `http://<PUBLIC-IP>:8080` in a browser (replace the placeholder with the actual IP). Alternatively, select the container and open its external link under **Network bindings**.

Expected output:

```text
AUA Cloud Computing Lab
Hello from Amazon ECS!
Container hostname: ip-<private-ip>.ec2.internal
```

A health status of Unknown is expected when no container health check is configured.


## Task 6: Scale the ECS service

1. Return to `web-service` and choose **Update service**.
2. Change **Desired tasks** from `1` to `4`.
3. Leave the other settings unchanged and choose **Update**.
4. Open the **Tasks** tab and confirm that four tasks reach **Running**.
5. Open each task's public IP address on port 8080 and compare the container hostnames.

All four tasks should serve the same web content, with different public IP addresses and hostnames. This is manual horizontal scaling of the ECS service. Without a load balancer, each task has a separate endpoint.


## Task 7: [REQUIRED] Clean up resources

Fargate charges for allocated resources while tasks run, even without requests. Public IPv4 addresses also incur charges while allocated.

1. Update `web-service` and set **Desired tasks** to `0`.
2. Confirm that the cluster shows **0 running** and **0 pending** tasks.
3. Select `web-service` and choose **Delete service**. Select `Force delete` service. Enter `delete` and confirm.
4. Open `cloud-lab-cluster` and choose **Actions → Delete cluster**.
5. Under **Task definitions**, select the revision of `web-app` created for this lab and choose **Actions → Deregister**.
6. Open **VPC → Security groups** and delete `ecs-web-sg`.
7. End the lab session.