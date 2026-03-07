"""
Company Knowledge Base for the HR Help Desk Agent.
Edit this file to update company information, policies, FAQs, and contacts.
"""

# ─────────────────────────────────────────────────────────────────────────────
# COMPANY OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────

COMPANY_OVERVIEW = {
    "name": "NovaTech Solutions",
    "tagline": "Innovating the Future, One Solution at a Time",
    "founded": "2015",
    "headquarters": "San Francisco, California, USA",
    "website": "https://www.novatechsolutions.com",
    "employees": "500+",
    "mission": (
        "To deliver cutting-edge AI and software solutions that empower businesses "
        "to achieve operational excellence and accelerated growth."
    ),
    "vision": (
        "To be the most trusted technology partner for enterprises worldwide, "
        "transforming industries through intelligent automation and innovation."
    ),
    "about": (
        "NovaTech Solutions is a global technology company specializing in AI-powered "
        "enterprise software, cloud infrastructure, and digital transformation services. "
        "Founded in 2015, we serve clients across finance, healthcare, retail, and logistics "
        "in over 30 countries. Our team of 500+ engineers, designers, and strategists "
        "works at the forefront of AI, machine learning, and cloud computing."
    ),
    "industries_served": [
        "Finance & Banking",
        "Healthcare",
        "Retail & E-Commerce",
        "Logistics & Supply Chain",
        "Manufacturing",
        "Education",
    ],
    "certifications": ["ISO 27001", "SOC 2 Type II", "GDPR Compliant"],
}

# ─────────────────────────────────────────────────────────────────────────────
# PRODUCTS & SERVICES
# ─────────────────────────────────────────────────────────────────────────────

PRODUCTS_AND_SERVICES = [
    {
        "name": "NovaMind AI Platform",
        "category": "Artificial Intelligence",
        "description": (
            "An enterprise-grade AI platform that enables businesses to build, train, "
            "and deploy machine learning models at scale. Includes AutoML, model monitoring, "
            "and a REST API gateway."
        ),
        "pricing": "Starting at $2,000/month (Enterprise plan available)",
        "target_audience": "Data Science teams, AI startups, Large enterprises",
    },
    {
        "name": "CloudOps Suite",
        "category": "Cloud Infrastructure",
        "description": (
            "A comprehensive cloud management suite offering multi-cloud orchestration, "
            "cost optimization, automated scaling, and 99.99% uptime SLA."
        ),
        "pricing": "Starting at $500/month per environment",
        "target_audience": "DevOps teams, CTOs, Cloud architects",
    },
    {
        "name": "DataSense Analytics",
        "category": "Business Intelligence",
        "description": (
            "Real-time business intelligence and analytics dashboard with AI-powered insights, "
            "custom reports, and integration with 50+ data sources."
        ),
        "pricing": "Starting at $300/month (Free 14-day trial)",
        "target_audience": "Business analysts, Marketing teams, C-Suite executives",
    },
    {
        "name": "SecureShield Cybersecurity",
        "category": "Security",
        "description": (
            "End-to-end cybersecurity solution covering threat detection, vulnerability scanning, "
            "compliance reporting, and 24/7 SOC monitoring."
        ),
        "pricing": "Custom pricing based on organization size",
        "target_audience": "CISOs, IT Security teams, Compliance officers",
    },
    {
        "name": "FlowBot RPA",
        "category": "Automation",
        "description": (
            "Robotic Process Automation tool that automates repetitive business workflows "
            "with no-code bots, reducing manual effort by up to 80%."
        ),
        "pricing": "Starting at $150/bot/month",
        "target_audience": "Operations teams, Finance departments, HR teams",
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# HR POLICIES
# ─────────────────────────────────────────────────────────────────────────────

POLICIES = {
    "leave": {
        "title": "Leave Policy",
        "annual_leave": "21 working days per year (accrued monthly)",
        "sick_leave": "10 days per year, no carry-forward",
        "casual_leave": "5 days per year",
        "maternity_leave": "26 weeks (paid) for primary caregiver",
        "paternity_leave": "2 weeks (paid)",
        "carry_forward": "Up to 5 unused annual leave days can be carried to the next year",
        "approval": "Leave must be approved by the direct manager at least 3 days in advance (except emergency sick leave)",
        "how_to_apply": "Submit a leave request through the HR portal at portal.novatechsolutions.com or email hr@novatechsolutions.com",
    },
    "remote_work": {
        "title": "Remote Work Policy",
        "hybrid_model": "3 days in-office, 2 days remote per week (standard)",
        "fully_remote": "Available for approved roles — check with HR for eligibility",
        "equipment": "Company provides laptop and necessary peripherals; stipend of $500/year for home office setup",
        "internet_allowance": "$50/month internet reimbursement for full-remote employees",
        "time_zone": "Core hours 10 AM – 3 PM (local headquarters time) for overlap; otherwise flexible",
        "security": "VPN mandatory when accessing company resources remotely",
    },
    "code_of_conduct": {
        "title": "Code of Conduct",
        "summary": (
            "All employees must act with integrity, respect, and professionalism. "
            "Discrimination, harassment, or bullying of any kind is strictly prohibited. "
            "Confidential company information must never be shared externally without authorization."
        ),
        "reporting": "Report violations to ethics@novatechsolutions.com or anonymously via the Ethics Hotline: 1-800-NOVA-ETH",
        "zero_tolerance": ["Discrimination", "Sexual harassment", "Workplace violence", "Fraud", "Data theft"],
    },
    "benefits": {
        "title": "Employee Benefits",
        "health_insurance": "Comprehensive medical, dental, and vision coverage for employee and dependents",
        "life_insurance": "2x annual salary life insurance coverage",
        "retirement": "401(k) with 4% company match (US); equivalent plans available in other regions",
        "learning": "$1,500/year learning & development budget per employee for courses, certifications, and conferences",
        "wellness": "Monthly $100 wellness allowance (gym, meditation apps, etc.)",
        "stock_options": "ESOP available for all full-time employees after 1 year",
        "food": "Free lunch on in-office days at HQ; $15/day meal allowance for other offices",
        "referral_bonus": "$2,000 referral bonus for successful hires",
    },
    "performance_review": {
        "title": "Performance Review Policy",
        "frequency": "Bi-annual (June and December)",
        "process": "360-degree feedback from peers, direct reports, and managers",
        "rating_scale": "Exceeds Expectations / Meets Expectations / Needs Improvement",
        "promotion_cycle": "Promotions are evaluated annually in December",
        "pip": "Performance Improvement Plan (PIP) issued if performance is below expectations for 2 consecutive reviews",
    },
    "expense_policy": {
        "title": "Expense Reimbursement Policy",
        "travel": "Economy class for flights under 6 hours; business class for longer flights with prior approval",
        "accommodation": "Up to $200/night for hotels; $250/night in high-cost cities (NYC, London, Singapore)",
        "meals": "Up to $75/day when traveling",
        "submission": "Expenses must be submitted within 30 days via expenses.novatechsolutions.com",
        "approval": "Expenses under $500 auto-approved; above $500 require manager sign-off",
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# DEPARTMENTS & CONTACTS
# ─────────────────────────────────────────────────────────────────────────────

CONTACTS = {
    "hr": {
        "department": "Human Resources",
        "email": "hr@novatechsolutions.com",
        "phone": "+1-415-555-0101",
        "head": "Sarah Johnson, VP of Human Resources",
        "working_hours": "Monday–Friday, 9 AM – 6 PM PST",
        "responsibilities": ["Recruitment", "Employee relations", "Benefits", "Payroll", "Compliance"],
    },
    "it_support": {
        "department": "IT Support / Helpdesk",
        "email": "itsupport@novatechsolutions.com",
        "phone": "+1-415-555-0199",
        "service_desk": "https://itdesk.novatechsolutions.com",
        "head": "Michael Torres, Director of IT",
        "working_hours": "24/7 for critical issues; 8 AM – 8 PM PST for standard support",
        "responsibilities": ["Hardware/Software support", "Account management", "VPN access", "Security"],
    },
    "finance": {
        "department": "Finance & Accounting",
        "email": "finance@novatechsolutions.com",
        "phone": "+1-415-555-0150",
        "head": "Linda Park, CFO",
        "working_hours": "Monday–Friday, 9 AM – 5 PM PST",
        "responsibilities": ["Payroll", "Expense reimbursements", "Budgeting", "Invoicing"],
    },
    "sales": {
        "department": "Sales",
        "email": "sales@novatechsolutions.com",
        "phone": "+1-415-555-0120",
        "head": "James Carter, Chief Revenue Officer",
        "working_hours": "Monday–Friday, 8 AM – 7 PM PST",
        "responsibilities": ["New business", "Account management", "Pricing", "Partnerships"],
    },
    "support": {
        "department": "Customer Support",
        "email": "support@novatechsolutions.com",
        "phone": "+1-800-668-2832",
        "live_chat": "Available on the website (9 AM – 9 PM PST)",
        "head": "Priya Sharma, Head of Customer Success",
        "working_hours": "Monday–Friday, 9 AM – 9 PM PST; Emergency line 24/7",
        "responsibilities": ["Product support", "Bug reports", "Onboarding", "SLA management"],
    },
    "legal": {
        "department": "Legal & Compliance",
        "email": "legal@novatechsolutions.com",
        "phone": "+1-415-555-0175",
        "head": "David Kim, General Counsel",
        "working_hours": "Monday–Friday, 9 AM – 6 PM PST",
        "responsibilities": ["Contracts", "Compliance", "Intellectual property", "Privacy"],
    },
    "marketing": {
        "department": "Marketing",
        "email": "marketing@novatechsolutions.com",
        "head": "Emma Wilson, CMO",
        "working_hours": "Monday–Friday, 9 AM – 6 PM PST",
        "responsibilities": ["Brand", "Campaigns", "Content", "Events", "PR"],
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# FREQUENTLY ASKED QUESTIONS
# ─────────────────────────────────────────────────────────────────────────────

FAQS = [
    {
        "question": "What does NovaTech Solutions do?",
        "answer": (
            "NovaTech Solutions is a global AI and enterprise software company. We build AI platforms, "
            "cloud infrastructure tools, business analytics solutions, cybersecurity products, and "
            "robotic process automation tools. We serve 500+ enterprise clients in 30+ countries."
        ),
        "tags": ["company", "overview", "what"],
    },
    {
        "question": "How do I apply for a job at NovaTech?",
        "answer": (
            "Visit our careers page at careers.novatechsolutions.com to view open positions and submit your application. "
            "You can also send your resume directly to hr@novatechsolutions.com with the position title in the subject line."
        ),
        "tags": ["jobs", "careers", "apply", "hiring"],
    },
    {
        "question": "How do I request a demo of your products?",
        "answer": (
            "You can request a free product demo at novatechsolutions.com/demo or contact our sales team at "
            "sales@novatechsolutions.com or +1-415-555-0120. A sales engineer will schedule a personalized demo within 24–48 hours."
        ),
        "tags": ["demo", "product", "sales", "trial"],
    },
    {
        "question": "What is the refund policy?",
        "answer": (
            "NovaTech offers a 30-day money-back guarantee on all monthly subscription plans. "
            "Annual plans are refundable within the first 14 days. Enterprise contracts follow custom SLA terms. "
            "Contact finance@novatechsolutions.com for refund requests."
        ),
        "tags": ["refund", "money back", "cancellation", "billing"],
    },
    {
        "question": "Do you offer discounts for startups or nonprofits?",
        "answer": (
            "Yes! NovaTech offers a 30% discount for qualifying startups (under 3 years old, <50 employees) "
            "and a 40% discount for registered nonprofit organizations. "
            "Contact sales@novatechsolutions.com with proof of eligibility."
        ),
        "tags": ["discount", "startup", "nonprofit", "pricing"],
    },
    {
        "question": "Where is NovaTech headquartered?",
        "answer": (
            "Our global headquarters is in San Francisco, California, USA. "
            "We also have regional offices in New York, London, Singapore, Bangalore, and Sydney."
        ),
        "tags": ["location", "office", "headquarters", "address"],
    },
    {
        "question": "How do I report a technical issue or bug?",
        "answer": (
            "Report technical issues through our support portal at support.novatechsolutions.com, "
            "email support@novatechsolutions.com, or call +1-800-668-2832. "
            "For critical production issues, use the 24/7 emergency hotline."
        ),
        "tags": ["bug", "issue", "technical", "support", "report"],
    },
    {
        "question": "What integrations does NovaTech support?",
        "answer": (
            "Our products integrate with Salesforce, SAP, Microsoft 365, Google Workspace, Slack, Jira, "
            "AWS, Azure, GCP, Snowflake, Databricks, Tableau, and 50+ other popular enterprise tools. "
            "Custom integrations are available via our REST API and webhooks."
        ),
        "tags": ["integrations", "api", "connections", "third-party"],
    },
    {
        "question": "Is NovaTech GDPR compliant?",
        "answer": (
            "Yes. NovaTech Solutions is fully GDPR compliant, ISO 27001 certified, and SOC 2 Type II audited. "
            "We take data privacy seriously. Our Data Processing Agreement (DPA) is available on request from legal@novatechsolutions.com."
        ),
        "tags": ["gdpr", "compliance", "security", "privacy", "data"],
    },
    {
        "question": "How long does onboarding take for new clients?",
        "answer": (
            "Standard onboarding takes 2–4 weeks depending on the product and complexity of the integration. "
            "Enterprise clients get a dedicated Customer Success Manager and a customized onboarding plan. "
            "Contact support@novatechsolutions.com to begin the onboarding process."
        ),
        "tags": ["onboarding", "setup", "implementation", "new client", "getting started"],
    },
    {
        "question": "What is the leave policy?",
        "answer": (
            "Employees receive 21 days annual leave, 10 days sick leave, and 5 days casual leave per year. "
            "Maternity leave is 26 weeks (paid); paternity leave is 2 weeks (paid). "
            "Apply via the HR portal or email hr@novatechsolutions.com."
        ),
        "tags": ["leave", "vacation", "time off", "sick", "holiday"],
    },
    {
        "question": "How do I submit an expense claim?",
        "answer": (
            "Submit expense claims through expenses.novatechsolutions.com within 30 days of incurring the expense. "
            "Claims under $500 are auto-approved; above $500 require manager sign-off. "
            "For questions, contact finance@novatechsolutions.com."
        ),
        "tags": ["expense", "reimbursement", "claim", "travel"],
    },
]
