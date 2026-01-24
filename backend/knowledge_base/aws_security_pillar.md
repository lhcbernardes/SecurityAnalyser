# AWS Well-Architected Framework: Security Pillar

## Design Principles
1.  **Implement a strong identity foundation:** Implement the principle of least privilege and enforce separation of duties with appropriate authorization for each interaction with your AWS resources. Centralize identity management, and aim to eliminate reliance on long-term static credentials.
2.  **Enable traceability:** Monitor, alert, and audit actions and changes to your environment in real time. Integrate log and metric collection with systems to automatically investigate and take action.
3.  **Apply security at all layers:** Apply a defense in depth approach with multiple security controls. Apply to all layers (e.g., edge of network, VPC, load balancing, every instance and compute service, operating system, application, and code).
4.  **Automate security best practices:** Automated software-based security mechanisms improve your ability to securely scale more rapidly and cost-effectively.
5.  **Protect data in transit and at rest:** Classify your data into sensitivity levels and use mechanisms, such as encryption, tokenization, and access control where appropriate.
6.  **Keep people away from data:** Use mechanisms and tools to reduce or eliminate the need for direct access or manual processing of data. This reduces the risk of mishandling or modification and human error when handling sensitive data.
7.  **Prepare for security events:** Prepare for an incident by having incident management and investigation policy and processes that align to your organizational requirements. Run incident response simulations and use tools with automation to increase your speed for detection, investigation, and recovery.

## Security in the Cloud
### Identity and Access Management (IAM)
- **Root User:** Never use the root user for daily tasks. Lock it away.
- **MFA:** Enforce MFA for all users, especially root.
- **Roles:** Use IAM Roles for applications (EC2, Lambda) instead of hardcoded access keys.
- **Least Privilege:** Start with zero permissions and grant only what is necessary.

### Infrastructure Protection
- **VPC:** Use Virtual Private Clouds (VPC) to isolate resources.
- **Subnets:** Place databases and private resources in Private Subnets (no direct internet access). Place Load Balancers and NAT Gateways in Public Subnets.
- **Security Groups:** Use Security Groups as a stateful firewall for instances (allow traffic only from specific sources, e.g., Load Balancer SG -> App SG -> DB SG).
- **WAF:** Use AWS WAF (Web Application Firewall) on CloudFront or ALB to protect against common web exploits (SQLi, XSS).

### Data Protection
- **Encryption at Rest:** Enable encryption on all storage (EBS volumes, S3 buckets, RDS instances, DynamoDB tables) using KMS (Key Management Service).
- **Encryption in Transit:** Use TLS (HTTPS) for all data in transit. Terminate TLS at the Load Balancer or API Gateway.
- **S3 Security:** Block Public Access on all buckets unless explicitly required for static website hosting. Use Bucket Policies to restrict access.

### Detection
- **CloudTrail:** Enable CloudTrail in all regions to log API calls for auditing.
- **CloudWatch:** Use CloudWatch for monitoring metrics and logs. Set alarms for suspicious activities.
- **GuardDuty:** Enable GuardDuty for intelligent threat detection (e.g., unusual API usage, compromised instances).

### Incident Response
- **Plan:** Have runbooks for common scenarios (e.g., "S3 Bucket made public", "EC2 instance compromised").
- **Automate:** Use Lambda functions triggered by CloudWatch Events (EventBridge) to automatically remediate issues (e.g., revoke security group rule).
