# OWASP Top 10:2021 - Web Application Security Risks

## A01:2021-Broken Access Control
Moves up from the fifth position to the category with the most serious web application security risk; the contributed data shows that on average, 3.81% of applications tested had one or more Common Weakness Enumerations (CWEs) with more than 318k occurrences of CWEs in this risk category.
**Mitigation:**
- Deny by default.
- Implement access control mechanisms once and reuse them throughout the application.
- Model access controls should enforce record ownership rather than accepting that the user can create, read, update, or delete any record.
- Disable web server directory listing and ensure file metadata (e.g., .git) and backup files are not present within web roots.
- Log access control failures, alert admins when appropriate (e.g., repeated failures).

## A02:2021-Cryptographic Failures
Shifts up one position to #2, previously known as Sensitive Data Exposure, which was broad of a symptom rather than a root cause. The renewed focus is on failures related to cryptography which often leads to sensitive data exposure or system compromise.
**Mitigation:**
- Classify data processed, stored, or transmitted by an application. Identify which data is sensitive according to privacy laws, regulatory requirements, or business needs.
- Don’t store sensitive data unnecessarily. Discard it as soon as possible. Data that is not retained cannot be stolen.
- Make sure to encrypt all sensitive data at rest.
- Ensure up-to-date and strong standard algorithms, protocols, and keys are in use; use proper key management.
- Encrypt all data in transit with secure protocols such as TLS with forward secrecy (FS) ciphers, cipher prioritization by the server, and secure parameters. enforce encryption using directives like HTTP Strict Transport Security (HSTS).

## A03:2021-Injection
Slides down to the third position. 94% of the applications were tested for some form of injection, with a max incidence rate of 19%, an average incidence rate of 3.37%, and the 33 CWEs mapped into this category have the second most occurrences in applications. Cross-site Scripting is now part of this category in this edition.
**Mitigation:**
- The preferred option is to use a safe API, which avoids the use of the interpreter entirely or provides a parameterized interface, or migrate to use Object Relational Mapping Tools (ORMs).
- Use positive server-side input validation. This is not a complete defense as many applications require special characters, such as text areas or APIs for mobile applications.
- For any residual dynamic queries, escape special characters using the specific escape syntax for that interpreter.
- Use LIMIT and other SQL controls within queries to prevent mass disclosure of records in case of SQL injection.

## A04:2021-Insecure Design
A new category for 2021, with a focus on risks related to design flaws. If we genuinely want to "move left" as an industry, it calls for more use of threat modeling, secure design patterns, and reference architectures.
**Mitigation:**
- Establish and use a secure development lifecycle with AppSec professionals to help evaluate and design security and privacy-related controls.
- Establish and use a library of secure design patterns or paved road ready-to-use components.
- Use thread modeling for critical authentication, access control, business logic, and key flows.
- Integrate security language and controls into user stories.
- Write unit and integration tests to validate that all critical flows differ from the threat model.

## A05:2021-Security Misconfiguration
Moves up from #6 in the previous edition; 90% of applications were tested for some form of misconfiguration, with an average incidence rate of 4.5%, and over 208k occurrences of CWEs mapped to this risk category. With more shifts into highly configurable software, it's not surprising to see this category move up.
**Mitigation:**
- A repeatable hardening process that makes it fast and easy to deploy another environment that is properly locked down. Development, QA, and production environments should all be configured identically, with different credentials used in each environment. This process should be automated using scripts or infrastructure as code.
- A minimal platform without any unnecessary features, components, documentation, and samples. Remove or do not install unused features and frameworks.
- A task to review and update the configurations appropriate to the security notes, updates, and patches as part of the patch management process.
- An automated process to verify the effectiveness of the configurations and settings in all environments.

## A06:2021-Vulnerable and Outdated Components
Was #9 in 2017, Known Vulnerabilities, and is the only category that doesn't have any Common Vulnerability and Exposures (CVEs) mapped to the included CWEs, so a default exploit and impact weights of 5.0 were factored into their scores.
**Mitigation:**
- Remove unused dependencies, unnecessary features, components, files, and documentation.
- Continuously inventory the versions of both client-side and server-side components (e.g., frameworks, libraries) and their dependencies using tools like OWASP Dependency Check, retire.js, etc. Monitor for sources like CVE and NVD for component vulnerabilities. Use software composition analysis tools to automate the process.

## A07:2021-Identification and Authentication Failures
Was Broken Authentication and slid down from the second position, and now includes CWEs that are more related to identification failures. This category is still an integral part of the Top 10, but the increased availability of standardized frameworks seems to be helping.
**Mitigation:**
- Multi-factor authentication is globally deployed to all users.
- Do not deploy with default credentials, particularly for admin users.
- Enforce weak-password checks.
- Align password length, complexity, and rotation policies with NIST 800-63b's guidelines.
- Limit or increasingly delay failed login attempts.

## A08:2021-Software and Data Integrity Failures
A new category for 2021, focusing on making assumptions related to software updates, critical data, and CI/CD pipelines without verifying integrity. One of the highest weighted impacts from Common Vulnerability Scoring System (CVSS) data maps to this category. Insecure Deserialization is now a part of this category.
**Mitigation:**
- Use digital signatures or similar mechanisms to verify the software or data is from the expected source and has not been altered.
- Ensure libraries and dependencies, such as npm or maven, are consuming trusted repositories.
- Ensure that a software supply chain security tool, such as OWASP Dependency Check or OWASP CycloneDX, is used to verify that components do not contain known vulnerabilities.
- Ensure that there is a review process for code and configuration changes to minimize the chance that malicious code or configuration could be introduced into your software pipeline.

## A09:2021-Security Logging and Monitoring Failures
This category helps to detect, escalate, and respond to active breaches. Without logging and monitoring, breaches cannot be detected.
**Mitigation:**
- Ensure all login, access control, and server-side input validation failures can be logged with sufficient user context to identify suspicious or malicious accounts and held for sufficient time to allow delayed forensic analysis.
- Ensure that logs are generated in a format that can be easily consumed by a centralized log management solutions.
- Ensure high-value transactions have an audit trail with integrity controls to prevent tampering or deletion, such as append-only database tables or similar.

## A10:2021-Server-Side Request Forgery (SSRF)
This category is added from the Top 10 community survey (#1). SSRF flaws occur whenever a web application is fetching a remote resource without validating the user-supplied URL.
**Mitigation:**
- Enforce "deny by default" firewall policies or network access control rules to block all but essential intranet traffic.
- Sanitize and validate all client-supplied input data.
- Do not send raw responses to clients.
- Disable HTTP redirections.
