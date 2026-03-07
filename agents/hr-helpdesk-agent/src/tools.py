"""
HR Help Desk Tools for NovaTech Solutions.
These tools allow the agent to answer queries about the company.
"""
import json
from langchain_core.tools import tool

from company_data import (
    COMPANY_OVERVIEW,
    PRODUCTS_AND_SERVICES,
    POLICIES,
    CONTACTS,
    FAQS,
)


@tool
def search_company_info(query: str) -> str:
    """
    Search for general information about NovaTech Solutions — company overview,
    mission, vision, founding history, locations, industries served, certifications,
    number of employees, and website.

    Use this tool when someone asks:
    - "What does the company do?"
    - "Tell me about NovaTech"
    - "When was the company founded?"
    - "Where is the company located?"
    - "What industries do you serve?"

    Args:
        query: The user's query about the company.
    """
    try:
        # Return full company overview as a formatted string
        info = COMPANY_OVERVIEW
        result = (
            f"**{info['name']}** — {info['tagline']}\n\n"
            f"📍 Headquarters: {info['headquarters']}\n"
            f"📅 Founded: {info['founded']}\n"
            f"👥 Employees: {info['employees']}\n"
            f"🌐 Website: {info['website']}\n\n"
            f"**About:**\n{info['about']}\n\n"
            f"**Mission:** {info['mission']}\n\n"
            f"**Vision:** {info['vision']}\n\n"
            f"**Industries Served:** {', '.join(info['industries_served'])}\n\n"
            f"**Certifications:** {', '.join(info['certifications'])}"
        )
        return result
    except Exception as e:
        return f"Unable to retrieve company information: {str(e)}"


@tool
def search_products_and_services(query: str) -> str:
    """
    Search for information about NovaTech's products and services — including
    product names, descriptions, pricing, categories, and target audiences.

    Use this tool when someone asks:
    - "What products do you offer?"
    - "What services does NovaTech provide?"
    - "Tell me about NovaMind AI Platform"
    - "How much does CloudOps Suite cost?"
    - "Do you have a cybersecurity product?"

    Args:
        query: The user's query about products or services.
    """
    try:
        query_lower = query.lower()

        # Try to find a specific product match first
        for product in PRODUCTS_AND_SERVICES:
            if (product["name"].lower() in query_lower
                    or product["category"].lower() in query_lower):
                return (
                    f"**{product['name']}** ({product['category']})\n\n"
                    f"{product['description']}\n\n"
                    f"💰 Pricing: {product['pricing']}\n"
                    f"🎯 Best for: {product['target_audience']}"
                )

        # Otherwise return all products
        lines = ["Here are NovaTech's products and services:\n"]
        for i, product in enumerate(PRODUCTS_AND_SERVICES, 1):
            lines.append(
                f"**{i}. {product['name']}** ({product['category']})\n"
                f"   {product['description']}\n"
                f"   💰 {product['pricing']}\n"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Unable to retrieve product information: {str(e)}"


@tool
def get_policy(policy_topic: str) -> str:
    """
    Retrieve NovaTech's company HR and workplace policies.

    Available policy topics: leave, remote_work, code_of_conduct, benefits,
    performance_review, expense_policy.

    Use this tool when someone asks:
    - "What is the leave policy?"
    - "How many sick days do I get?"
    - "What are the remote work rules?"
    - "What benefits does NovaTech offer?"
    - "What is the code of conduct?"
    - "How does the performance review work?"
    - "How do I claim expenses?"

    Args:
        policy_topic: Topic of the policy. Must be one of: leave, remote_work,
                      code_of_conduct, benefits, performance_review, expense_policy.
    """
    try:
        # Normalize the key
        topic_map = {
            "leave": "leave",
            "annual leave": "leave",
            "sick leave": "leave",
            "vacation": "leave",
            "time off": "leave",
            "remote": "remote_work",
            "remote work": "remote_work",
            "work from home": "remote_work",
            "wfh": "remote_work",
            "hybrid": "remote_work",
            "conduct": "code_of_conduct",
            "code of conduct": "code_of_conduct",
            "ethics": "code_of_conduct",
            "benefits": "benefits",
            "perks": "benefits",
            "health insurance": "benefits",
            "401k": "benefits",
            "performance": "performance_review",
            "review": "performance_review",
            "appraisal": "performance_review",
            "expense": "expense_policy",
            "expenses": "expense_policy",
            "reimbursement": "expense_policy",
            "travel allowance": "expense_policy",
        }

        key = topic_map.get(policy_topic.lower().strip())

        if key and key in POLICIES:
            policy = POLICIES[key]
            # Format policy as readable text
            lines = [f"📋 **{policy['title']}**\n"]
            for field, value in policy.items():
                if field == "title":
                    continue
                if isinstance(value, list):
                    value = ", ".join(value)
                field_label = field.replace("_", " ").title()
                lines.append(f"**{field_label}:** {value}")
            return "\n".join(lines)

        # If no specific match, return all policy titles
        policy_list = ", ".join(POLICIES.keys())
        return (
            f"I couldn't find a policy for '{policy_topic}'. "
            f"Available policy topics are: {policy_list}. "
            f"Please ask about one of these topics."
        )
    except Exception as e:
        return f"Unable to retrieve policy information: {str(e)}"


@tool
def get_contact_info(department: str) -> str:
    """
    Get the contact details for a specific NovaTech department or team.

    Available departments: hr, it_support, finance, sales, support (customer support),
    legal, marketing.

    Use this tool when someone asks:
    - "How do I contact HR?"
    - "What is the IT helpdesk email?"
    - "Who should I call for billing?"
    - "How do I reach the sales team?"
    - "What is the customer support number?"

    Args:
        department: The department to look up. Must be one of: hr, it_support,
                    finance, sales, support, legal, marketing.
    """
    try:
        dept_map = {
            "hr": "hr",
            "human resources": "hr",
            "people": "hr",
            "it": "it_support",
            "it support": "it_support",
            "it helpdesk": "it_support",
            "helpdesk": "it_support",
            "tech support": "it_support",
            "finance": "finance",
            "accounting": "finance",
            "billing": "finance",
            "payroll": "finance",
            "sales": "sales",
            "business development": "sales",
            "support": "support",
            "customer support": "support",
            "customer service": "support",
            "legal": "legal",
            "compliance": "legal",
            "marketing": "marketing",
            "pr": "marketing",
        }

        key = dept_map.get(department.lower().strip())

        if key and key in CONTACTS:
            contact = CONTACTS[key]
            lines = [f"📞 **{contact['department']}**\n"]
            for field, value in contact.items():
                if field == "department":
                    continue
                if isinstance(value, list):
                    value = ", ".join(value)
                field_label = field.replace("_", " ").title()
                lines.append(f"**{field_label}:** {value}")
            return "\n".join(lines)

        # Return all departments
        dept_list = "\n".join(
            [f"• **{v['department']}** — {v.get('email', 'N/A')}"
             for v in CONTACTS.values()]
        )
        return (
            f"I couldn't find the department '{department}'. "
            f"Here are all available departments:\n\n{dept_list}"
        )
    except Exception as e:
        return f"Unable to retrieve contact information: {str(e)}"


@tool
def search_faqs(query: str) -> str:
    """
    Search through the company FAQ database to find answers to common questions.

    Use this tool when someone asks a general question that might already be
    covered in the frequently asked questions, such as:
    - Questions about jobs/careers
    - Questions about demos or trials
    - Questions about refunds, discounts, pricing
    - Questions about integrations
    - Questions about compliance and security
    - Questions about onboarding

    Args:
        query: The user's question or keywords to search FAQs.
    """
    try:
        query_lower = query.lower()
        matches = []

        for faq in FAQS:
            # Score by how many tags and question words match the query
            score = 0
            for tag in faq.get("tags", []):
                if tag in query_lower:
                    score += 2
            question_words = faq["question"].lower().split()
            for word in question_words:
                if len(word) > 3 and word in query_lower:
                    score += 1
            if score > 0:
                matches.append((score, faq))

        if not matches:
            return (
                "I couldn't find a specific FAQ matching your query. "
                "Please ask about company information, products/services, policies, or contact details "
                "and I'll do my best to help!"
            )

        # Sort by score, take top 3
        matches.sort(key=lambda x: x[0], reverse=True)
        top_matches = matches[:3]

        lines = []
        for _, faq in top_matches:
            lines.append(f"**Q: {faq['question']}**\nA: {faq['answer']}\n")

        return "\n".join(lines)
    except Exception as e:
        return f"Unable to search FAQs: {str(e)}"
