# AWS Cloud Threat Scenarios & STRIDE Mapping

## 1. STRIDE: Repudiation (Repúdio)
**Concept:** The ability to deny that an action took place.
**Cloud Specifics:**
- **CloudTrail Disabling:** Adversaries often disable or stop AWS CloudTrail logging before performing malicious actions (T1562.001) to avoid detection.
- **Log Manipulation:** Deleting or altering logs in CloudWatch or S3 buckets where logs are stored.
- **Root Cause:** Insufficient protection of log storage (S3 Bucket Policies) and IAM permissions that allow `cloudtrail:StopLogging` or `logs:DeleteLogGroup`.

## 2. STRIDE: Information Disclosure (Divulgação de Informação)
**Concept:** Exposing sensitive data to unauthorized users.
**Cloud Specifics:**
- **S3 Bucket Misconfiguration:** The most common AWS vulnerability. Buckets configured with "Public Access" or overly permissive Bucket Policies (e.g., `Principal: *`) allow anyone on the internet to read data.
- **Internet Gateway Exposure:** Resources in a public subnet with an Internet Gateway are directly addressable. If Security Groups open port 22 (SSH) or 3389 (RDP) to `0.0.0.0/0`, they will be brute-forced.
- **EBS Snapshots:** Unencrypted or publicly shared EBS snapshots can leak entire disk volumes.

## 3. STRIDE: Denial of Service (Negação de Serviço)
**Concept:** Making a service unavailable to legitimate users.
**Cloud Specifics:**
- **Resource Exhaustion (Compute):** Flooding an EC2 instance or Lambda function with requests to exhaust CPU/Memory limits.
- **Cost Denial of Service (Wallet Busting):** Triggering auto-scaling groups to spin up max instances or invoking Lambdas infinitely to generate a massive bill.
- **API Throttling:** Spamming API calls to hit AWS Service Quotas, causing legitimate operational calls to fail.

## 4. STRIDE: Elevation of Privilege (Elevação de Privilégio)
**Concept:** Gaining higher permissions than authorized.
**Cloud Specifics:**
- **IAM Role Assumption:** An attacker on a compromised EC2 instance allows the instance metadata service (IMDS) to request credentials for the attached IAM Role. If the role has `AdministratorAccess` or over-privileged policies (e.g., `iam:PassRole`), the attacker takes over the account.
- **Container Escape (EKS/ECS):** If running on Kubernetes (EKS), an attacker inside a container might exploit kernel vulnerabilities or misconfigured `privileged` pods to escape to the host node (EC2) and steal its IAM credentials.

## 5. STRIDE: Spoofing (Falsificação)
**Concept:** Impersonating another person or entity.
**Cloud Specifics:**
- **Pre-signed URLs:** Stealing a pre-signed URL to impersonate a legitimate user uploading/downloading objects.
- **Cross-Account Trust:** Exploiting overly broad cross-account IAM trust policies.

## 6. STRIDE: Tampering (Violação)
**Concept:** Modifying data or code.
**Cloud Specifics:**
- **Infrastructure as Code (IaC):** Modifying Terraform state files or CloudFormation templates in S3 to covertly add malicious resources.
- **Lambda Code Injection:** Modifying the code of a Lambda function to exfiltrate data on every execution.
