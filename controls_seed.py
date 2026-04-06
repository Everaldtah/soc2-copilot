"""
SOC 2 Trust Service Criteria - Pre-seeded control definitions.

Covers Security (CC), Availability (A), Confidentiality (C),
Processing Integrity (PI), and Privacy (P) categories based on
the AICPA 2017 Trust Services Criteria.
"""

SOC2_CONTROLS = [
    # -------------------------------------------------------------------------
    # SECURITY (Common Criteria - CC)
    # -------------------------------------------------------------------------
    {
        "id": "CC1.1",
        "name": "COSO Principle 1 - Commitment to Integrity and Ethical Values",
        "description": "The entity demonstrates a commitment to integrity and ethical values.",
        "category": "Security",
        "requirement": (
            "Management establishes a tone at the top that supports the commitment to "
            "integrity and ethical values through policies, communications, and actions. "
            "A code of conduct exists, is communicated to all personnel, and acknowledgment "
            "is obtained annually."
        ),
    },
    {
        "id": "CC2.1",
        "name": "CC2.1 - Internal Communication of Information",
        "description": "The entity internally communicates information, including objectives and responsibilities for internal control, necessary to support the functioning of internal control.",
        "category": "Security",
        "requirement": (
            "The entity communicates information about internal control responsibilities "
            "to personnel through policies, procedures, and training. Information security "
            "policies are reviewed at least annually and communicated to all employees."
        ),
    },
    {
        "id": "CC6.1",
        "name": "CC6.1 - Logical Access Controls",
        "description": "The entity implements logical access security software, infrastructure, and architectures over protected information assets to protect them from security events to meet the entity's objectives.",
        "category": "Security",
        "requirement": (
            "Access to information systems and data is restricted to authorized users, "
            "software, and hardware through the use of access control lists, user IDs, "
            "passwords, tokens, or other authentication methods. Principle of least privilege "
            "is enforced. Access is reviewed at least quarterly."
        ),
    },
    {
        "id": "CC6.2",
        "name": "CC6.2 - User Registration and De-provisioning",
        "description": "Prior to issuing system credentials and granting system access, the entity registers and authorizes new internal and external users whose access is administered by the entity.",
        "category": "Security",
        "requirement": (
            "A formal user registration and de-registration process exists for granting "
            "and revoking access to information systems. Access requests require manager "
            "approval. Terminated employee access is revoked within 24 hours of separation."
        ),
    },
    {
        "id": "CC6.3",
        "name": "CC6.3 - Role-Based Access and Least Privilege",
        "description": "The entity authorizes, modifies, or removes access to data, software, functions, and other protected information assets based on roles, responsibilities, or the system design and changes.",
        "category": "Security",
        "requirement": (
            "Access rights are granted based on job function using role-based access control "
            "(RBAC). Privileged access is limited to authorized administrators. Access roles "
            "are reviewed semi-annually and adjusted when responsibilities change."
        ),
    },
    {
        "id": "CC6.6",
        "name": "CC6.6 - Security Measures Against External Threats",
        "description": "The entity implements logical access security measures to protect against threats from sources outside its system boundaries.",
        "category": "Security",
        "requirement": (
            "Network security controls including firewalls, intrusion detection/prevention "
            "systems (IDS/IPS), and web application firewalls (WAF) are deployed. External "
            "network access is restricted and monitored. Vulnerability scans are conducted "
            "at least quarterly."
        ),
    },
    {
        "id": "CC6.7",
        "name": "CC6.7 - Data Transmission and Movement Controls",
        "description": "The entity restricts the transmission, movement, and removal of information to authorized internal and external users and processes, and protects it during transmission, movement, or removal.",
        "category": "Security",
        "requirement": (
            "All data in transit is encrypted using TLS 1.2 or higher. Data at rest is "
            "encrypted using AES-256 or equivalent. Removable media policies exist and "
            "are enforced. Data transfer to third parties requires authorization."
        ),
    },
    {
        "id": "CC6.8",
        "name": "CC6.8 - Malicious Software Prevention",
        "description": "The entity implements controls to prevent or detect and act upon the introduction of unauthorized or malicious software.",
        "category": "Security",
        "requirement": (
            "Anti-malware software is deployed on all endpoints and servers. Definitions "
            "are updated automatically. Email filtering and web filtering controls are in "
            "place. Security awareness training covers phishing and social engineering annually."
        ),
    },
    {
        "id": "CC7.1",
        "name": "CC7.1 - Configuration Management",
        "description": "To meet its objectives, the entity uses detection and monitoring procedures to identify changes to configurations that result in the introduction of new vulnerabilities.",
        "category": "Security",
        "requirement": (
            "A configuration management process is established and maintained. Baseline "
            "security configurations are documented for all system components. Changes to "
            "configurations are tracked and reviewed. CIS Benchmarks or equivalent standards "
            "are used as configuration baselines."
        ),
    },
    {
        "id": "CC7.2",
        "name": "CC7.2 - System Monitoring",
        "description": "The entity monitors system components and the operation of those components for anomalies that are indicative of malicious acts, natural disasters, and errors affecting the entity's ability to meet its objectives.",
        "category": "Security",
        "requirement": (
            "Centralized logging is implemented (SIEM or equivalent). Security events are "
            "monitored 24/7. Alerts are configured for critical events including failed login "
            "attempts, privilege escalation, and unauthorized access. Logs are retained for "
            "a minimum of 12 months."
        ),
    },
    {
        "id": "CC7.3",
        "name": "CC7.3 - Security Incident Evaluation",
        "description": "The entity evaluates security events to determine whether they could or have resulted in a failure of the entity to meet its objectives and, if so, takes actions to prevent or address such failures.",
        "category": "Security",
        "requirement": (
            "A security incident response plan (IRP) is documented and tested at least "
            "annually. Incidents are classified by severity. Response times are defined "
            "for each severity level. Post-incident reviews are conducted and findings "
            "are documented and tracked to resolution."
        ),
    },
    {
        "id": "CC7.4",
        "name": "CC7.4 - Incident Response",
        "description": "The entity responds to identified security incidents by executing a defined incident response program to understand, contain, remediate, and communicate security incidents.",
        "category": "Security",
        "requirement": (
            "An incident response team is designated with clear roles and responsibilities. "
            "Incident response procedures cover identification, containment, eradication, "
            "recovery, and lessons learned phases. Customer notification procedures comply "
            "with contractual and regulatory obligations."
        ),
    },
    {
        "id": "CC8.1",
        "name": "CC8.1 - Change Management",
        "description": "The entity authorizes, designs, develops or acquires, configures, documents, tests, approves, and implements changes to infrastructure, data, software, and procedures to meet its change management objectives.",
        "category": "Security",
        "requirement": (
            "A formal change management process is documented and followed for all "
            "changes to production systems. Changes require documented approval from "
            "appropriate stakeholders. Emergency changes are tracked and reviewed. "
            "Rollback procedures are defined for all significant changes."
        ),
    },
    {
        "id": "CC9.1",
        "name": "CC9.1 - Risk Mitigation and Business Disruption",
        "description": "The entity identifies, selects, and develops risk mitigation activities for risks arising from potential business disruptions.",
        "category": "Security",
        "requirement": (
            "A business continuity plan (BCP) is documented, reviewed annually, and "
            "tested at least annually. Recovery time objectives (RTO) and recovery point "
            "objectives (RPO) are defined for critical systems. Business impact analysis "
            "(BIA) is conducted and updated annually."
        ),
    },
    {
        "id": "CC9.2",
        "name": "CC9.2 - Vendor and Third-Party Risk Management",
        "description": "The entity assesses and manages risks associated with vendors and business partners.",
        "category": "Security",
        "requirement": (
            "A vendor risk management program is established. Critical vendors undergo "
            "security assessments prior to onboarding and annually thereafter. Contracts "
            "with vendors include security requirements and data protection obligations. "
            "SOC 2 reports or equivalent are obtained from critical service providers."
        ),
    },
    # -------------------------------------------------------------------------
    # AVAILABILITY (A)
    # -------------------------------------------------------------------------
    {
        "id": "A1.1",
        "name": "A1.1 - Capacity and Performance Management",
        "description": "The entity maintains, monitors, and evaluates current processing capacity and use of system components to manage capacity demand and to enable the implementation of additional capacity to help meet its objectives.",
        "category": "Availability",
        "requirement": (
            "System capacity is monitored and forecasted. Thresholds are defined and "
            "alerts trigger when utilization exceeds defined limits. Capacity planning "
            "reviews are conducted quarterly. Infrastructure can scale to meet peak "
            "demand as defined in SLAs."
        ),
    },
    {
        "id": "A1.2",
        "name": "A1.2 - Environmental Protections and Redundancy",
        "description": "The entity authorizes, designs, develops or acquires, implements, operates, approves, maintains, and monitors environmental protections, software, data backup processes, and recovery infrastructure to meet its availability commitments and system requirements.",
        "category": "Availability",
        "requirement": (
            "Data backups are performed daily (or more frequently). Backups are tested "
            "for recoverability at least quarterly. Data is replicated across multiple "
            "availability zones or geographic regions. Environmental controls (power, "
            "cooling, fire suppression) are in place for on-premises infrastructure."
        ),
    },
    {
        "id": "A1.3",
        "name": "A1.3 - Recovery Plan Testing",
        "description": "The entity tests recovery plan procedures supporting system recovery to meet its availability commitments and system requirements.",
        "category": "Availability",
        "requirement": (
            "Disaster recovery (DR) tests are conducted at least annually. Test results "
            "are documented including actual vs. target RTO/RPO. Deficiencies identified "
            "during testing are tracked and remediated. DR runbooks are maintained and "
            "updated after each test or significant infrastructure change."
        ),
    },
    # -------------------------------------------------------------------------
    # CONFIDENTIALITY (C)
    # -------------------------------------------------------------------------
    {
        "id": "C1.1",
        "name": "C1.1 - Confidential Information Identification and Protection",
        "description": "The entity identifies and maintains confidential information to meet the entity's objectives related to confidentiality.",
        "category": "Confidentiality",
        "requirement": (
            "Confidential information is identified and classified according to a data "
            "classification policy. Data classification labels are applied to all sensitive "
            "data. Access to confidential information is restricted to authorized personnel "
            "with a documented business need."
        ),
    },
    {
        "id": "C1.2",
        "name": "C1.2 - Confidential Information Disposal",
        "description": "The entity disposes of confidential information to meet the entity's objectives related to confidentiality.",
        "category": "Confidentiality",
        "requirement": (
            "A data retention and disposal policy is documented and enforced. Confidential "
            "data is securely deleted or destroyed when no longer needed using NIST 800-88 "
            "or equivalent methods. Media sanitization is documented. Customer data is "
            "deleted per contractual and regulatory requirements."
        ),
    },
    # -------------------------------------------------------------------------
    # PROCESSING INTEGRITY (PI)
    # -------------------------------------------------------------------------
    {
        "id": "PI1.1",
        "name": "PI1.1 - Processing Completeness and Accuracy",
        "description": "The entity obtains or generates, uses, and communicates relevant, quality information to support the functioning of internal control.",
        "category": "Processing Integrity",
        "requirement": (
            "Input validation controls ensure data completeness and accuracy. Processing "
            "errors are logged and investigated. Reconciliation procedures verify that "
            "all transactions are processed completely and accurately. Exception reports "
            "are reviewed and resolved in a timely manner."
        ),
    },
    {
        "id": "PI1.2",
        "name": "PI1.2 - System Processing Monitoring",
        "description": "The entity implements policies and procedures over system inputs, including controls over completeness and accuracy.",
        "category": "Processing Integrity",
        "requirement": (
            "Automated controls verify data integrity at each processing stage. Transaction "
            "logs record all data inputs, modifications, and outputs. Checksums or hash "
            "validation is used for critical data transfers. Discrepancies trigger alerts "
            "and investigation procedures."
        ),
    },
    # -------------------------------------------------------------------------
    # PRIVACY (P)
    # -------------------------------------------------------------------------
    {
        "id": "P1.1",
        "name": "P1.1 - Privacy Notice and Communication",
        "description": "The entity provides notice to data subjects about its privacy practices.",
        "category": "Privacy",
        "requirement": (
            "A privacy notice is published and describes what personal information is "
            "collected, how it is used, with whom it is shared, and how data subjects "
            "can exercise their rights. The privacy notice is updated when practices change "
            "and at least annually. User consent is obtained where required."
        ),
    },
    {
        "id": "P4.1",
        "name": "P4.1 - Personal Information Use Limitation",
        "description": "The entity limits the use of personal information to the purposes identified in the entity's privacy commitments.",
        "category": "Privacy",
        "requirement": (
            "Personal information is used only for the purposes disclosed to data subjects. "
            "Secondary use of personal information requires additional consent where required. "
            "Data minimization principles are applied; only data necessary for stated purposes "
            "is collected and retained."
        ),
    },
    {
        "id": "P6.1",
        "name": "P6.1 - Third-Party Personal Information Disclosure",
        "description": "The entity discloses personal information to third parties only for the purposes identified in the privacy commitments or with explicit consent.",
        "category": "Privacy",
        "requirement": (
            "Personal information is shared with third parties only under data processing "
            "agreements (DPAs) that require equivalent privacy protections. A register of "
            "third-party data processors is maintained. Data sharing with third parties "
            "is logged and auditable."
        ),
    },
]
