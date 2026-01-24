# MITRE ATT&CK Cloud Matrix

The MITRE ATT&CK Cloud Matrix covers tactics and techniques adversaries use to attack cloud environments (AWS, Azure, GCP, SaaS).

## Tactics and Common Techniques

### 1. Initial Access
The adversary is trying to get into your network.
- **T1078 - Valid Accounts:** Attackers steal or guess credentials (default accounts, weak passwords) to gain access.
- **T1190 - Exploit Public-Facing Application:** Exploiting vulnerabilities in web servers, databases, or other services exposed to the internet (e.g., unpatched software, SQL injection).
- **T1566 - Phishing:** Sending emails to trick users into revealing credentials or running malware.

### 2. Execution
The adversary is trying to run malicious code.
- **T1059 - Command and Scripting Interpreter:** Using Cloud Shell, Serverless functions (Lambda), or User Data scripts to execute commands.
- **T1204 - User Execution:** Tricking a user into performing a malicious action (e.g., clicking a link).

### 3. Persistence
The adversary is trying to maintain their foothold.
- **T1098 - Account Manipulation:** creating new IAM users, adding keys to existing users, or modifying permissions to maintain access.
- **T1136 - Create Account:** Creating a new cloud account or instance to persist.
- **T1546 - Event Triggered Execution:** Modifying Lambda functions or other event triggers to run malicious code whenever a specific event occurs.

### 4. Privilege Escalation
The adversary is trying to gain higher-level permissions.
- **T1078 - Valid Accounts:** Logging in as a higher-privileged user.
- **T1484 - Domain Policy Modification:** Modifying group policies or IAM policies to grant more permissions.

### 5. Defense Evasion
The adversary is trying to avoid being detected.
- **T1562 - Impair Defenses:** Disabling CloudTrail logging, deleting logs, or turning off antivirus/EDR tools.
- **T1027 - Obfuscated Files or Information:** Encoding data or scripts to hide their intent.
- **T1578 - Modify Cloud Compute Infrastructure:** e.g., turning off a firewall or security group rule.

### 6. Credential Access
The adversary is trying to steal account names and passwords.
- **T1552 - Unsecured Credentials:** Finding credentials stored in plain text in code (hardcoded secrets), config files, or S3 buckets.
- **T1555 - Credentials from Password Stores:** Stealing secrets from Secrets Manager or Systems Manager Parameter Store.

### 7. Discovery
The adversary is trying to figure out your environment.
- **T1087 - Account Discovery:** Listing IAM users, roles, and groups to understand the organization.
- **T1069 - Permission Groups Discovery:** Listing permissions to find potential escalation paths.
- **T1526 - Cloud Service Discovery:** Enumerating S3 buckets, instances, and other resources.

### 8. Lateral Movement
The adversary is trying to move through your environment.
- **T1021 - Remote Services:** Using SSH, RDP, or SSM Session Manager to move between instances.
- **T1534 - Internal Spearphishing:** Phishing internal users from a compromised account.

### 9. Exfiltration
The adversary is trying to steal data.
- **T1537 - Transfer Data to Cloud Account:** Copying data from the victim's S3 bucket to the attacker's S3 bucket.
- **T1020 - Automated Exfiltration:** Setting up a script to automatically copy data out.

### 10. Impact
The adversary is trying to manipulate, interrupt, or destroy your systems and data.
- **T1485 - Data Destruction:** Deleting S3 buckets, terminating instances, or wiping databases.
- **T1490 - Inhibit System Recovery:** Deleting snapshots or backups.
- **T1496 - Resource Hijacking:** Using the victim's cloud resources for cryptomining (very common in cloud).
