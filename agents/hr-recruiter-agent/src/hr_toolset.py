"""
HR Recruiter Toolset for the TalentFlow AI agent.
Provides JD drafting, posting, resume parsing, scoring, shortlisting, and interview scheduling.
"""
import json
from typing import Any
from datetime import datetime, timedelta


# ---------------------------------------------------------------------------
# In-memory stores (simulates external services – swap with real APIs later)
# ---------------------------------------------------------------------------
_active_jd: dict[str, Any] = {}
_posted_jds: list[dict[str, Any]] = []
_candidates: list[dict[str, Any]] = []
_scheduled_interviews: list[dict[str, Any]] = []


class HRToolset:
    """HR recruiting toolset for the complete hiring pipeline"""

    def generate_jd(
        self,
        role_title: str,
        required_skills: str,
        experience_years: str,
        additional_requirements: str = "",
    ) -> str:
        """Draft a professional Job Description based on the recruiter's requirements.

        Args:
            role_title: The job title, e.g. "Senior Backend Developer"
            required_skills: Comma-separated list of must-have skills, e.g. "Python, Django, PostgreSQL"
            experience_years: Minimum years of experience required, e.g. "5+"
            additional_requirements: Any extra notes such as location, remote policy, or nice-to-haves

        Returns:
            A structured Job Description in markdown that the recruiter can review and approve.
        """
        jd = {
            "role_title": role_title,
            "required_skills": [s.strip() for s in required_skills.split(",")],
            "experience_years": experience_years,
            "additional_requirements": additional_requirements,
            "status": "draft",
            "created_at": datetime.now().isoformat(),
        }
        _active_jd.update(jd)

        jd_text = f"""
# Job Description – {role_title}

## About the Role
We are looking for a **{role_title}** with **{experience_years} years** of relevant experience to join our team.

## Required Skills
{chr(10).join(f"- {skill}" for skill in jd["required_skills"])}

## Experience
- Minimum **{experience_years} years** of professional experience in a related role.

## Additional Requirements
{additional_requirements if additional_requirements else "- No additional requirements specified."}

## How to Apply
Submit your resume and a brief cover letter through our application portal.

---
*Status: DRAFT – awaiting recruiter approval.*
"""
        return jd_text.strip()

    def post_jd_to_form(self, approved_jd_text: str) -> str:
        """Post the approved Job Description to the job application form / job board.
        Call this ONLY after the recruiter has explicitly approved the JD.

        Args:
            approved_jd_text: The final, approved Job Description text to publish.

        Returns:
            A confirmation message with a reference ID.
        """
        posting = {
            "id": f"JD-{len(_posted_jds) + 1001}",
            "role_title": _active_jd.get("role_title", "Unknown Role"),
            "jd_text": approved_jd_text,
            "posted_at": datetime.now().isoformat(),
            "status": "live",
        }
        _posted_jds.append(posting)
        _active_jd["status"] = "posted"

        return (
            f"✅ Job Description posted successfully!\n"
            f"- **Posting ID**: {posting['id']}\n"
            f"- **Role**: {posting['role_title']}\n"
            f"- **Posted at**: {posting['posted_at']}\n"
            f"- **Status**: LIVE – accepting applications.\n\n"
            f"The JD is now visible on the application form and candidates can start applying."
        )

    def parse_resume(self, resume_text: str) -> str:
        """Extract structured information from a candidate's resume text.
        Call this for each resume the recruiter provides.

        Args:
            resume_text: The full raw text of the candidate's resume (copy-pasted or extracted from PDF).

        Returns:
            A prompt for the LLM to extract structured fields from the resume.
        """
        candidate_id = f"CAND-{len(_candidates) + 1}"
        candidate = {
            "candidate_id": candidate_id,
            "raw_resume": resume_text[:3000],
            "parsed": True,
            "received_at": datetime.now().isoformat(),
        }
        _candidates.append(candidate)

        return (
            f"Resume received and registered as **{candidate_id}**.\n\n"
            f"Now parse the following resume text and extract these fields into a structured JSON format:\n"
            f"- name\n- email\n- phone\n- top_skills (list)\n- years_of_experience\n- education\n- previous_roles (list)\n\n"
            f"Resume text:\n```\n{resume_text[:2000]}\n```"
        )

    def score_candidate(self, candidate_name: str, candidate_skills: str, candidate_experience: str) -> str:
        """Score a candidate against the active Job Description requirements.
        Call this after parsing each resume to evaluate the candidate's fit.

        Args:
            candidate_name: The candidate's full name.
            candidate_skills: Comma-separated list of the candidate's key skills.
            candidate_experience: The candidate's total years of relevant experience.

        Returns:
            Instructions for the LLM to produce a score (0-100) with detailed reasoning.
        """
        jd_skills = _active_jd.get("required_skills", [])
        jd_experience = _active_jd.get("experience_years", "0")
        role = _active_jd.get("role_title", "the role")

        return (
            f"**Scoring {candidate_name} for: {role}**\n\n"
            f"JD Required Skills: {', '.join(jd_skills)}\n"
            f"JD Required Experience: {jd_experience} years\n\n"
            f"Candidate Skills: {candidate_skills}\n"
            f"Candidate Experience: {candidate_experience} years\n\n"
            f"Evaluate and return:\n"
            f"1. **Match Score** (0-100) using: Skills match (50%), Experience match (30%), Overall fit (20%)\n"
            f"2. **Reasoning** – a paragraph explaining the score\n"
            f"3. **Recommendation**: SHORTLIST (score ≥ 75) | REVIEW (70-74) | REJECT (< 70)"
        )

    def rank_and_shortlist(self, scored_candidates_json: str) -> str:
        """Rank all scored candidates and return the top 5 for interviews.
        Call this after ALL candidates have been scored.

        Args:
            scored_candidates_json: A JSON array of objects, each with keys: "name", "score", "reasoning", "recommendation".

        Returns:
            A formatted leaderboard of the top 5 candidates with their scores and reasoning.
        """
        try:
            candidates = json.loads(scored_candidates_json)
        except json.JSONDecodeError:
            return "❌ Error: Could not parse the candidates JSON. Please provide valid JSON."

        ranked = sorted(candidates, key=lambda c: c.get("score", 0), reverse=True)
        top_5 = ranked[:5]

        lines = ["# 🏆 Top 5 Shortlisted Candidates\n"]
        for i, c in enumerate(top_5, 1):
            lines.append(
                f"### {i}. {c.get('name', 'Unknown')}\n"
                f"- **Score**: {c.get('score', 'N/A')}/100\n"
                f"- **Recommendation**: {c.get('recommendation', 'N/A')}\n"
                f"- **Reasoning**: {c.get('reasoning', 'N/A')}\n"
            )

        if len(ranked) > 5:
            lines.append(f"\n*{len(ranked) - 5} additional candidate(s) not shortlisted.*\n")

        lines.append("\n✅ Ready to schedule interviews for these candidates.")
        return "\n".join(lines)

    def schedule_interview(self, candidate_name: str, candidate_email: str, proposed_slots: str) -> str:
        """Schedule an interview for a shortlisted candidate.
        Call this for each of the top 5 shortlisted candidates.

        Args:
            candidate_name: Full name of the candidate.
            candidate_email: Email address of the candidate.
            proposed_slots: Comma-separated proposed date/time slots, e.g. "2026-03-10 10:00 AM, 2026-03-11 2:00 PM".

        Returns:
            A confirmation with the scheduled interview details.
        """
        slots = [s.strip() for s in proposed_slots.split(",")]

        interview = {
            "id": f"INT-{len(_scheduled_interviews) + 1}",
            "candidate_name": candidate_name,
            "candidate_email": candidate_email,
            "proposed_slots": slots,
            "selected_slot": slots[0] if slots else "TBD",
            "status": "scheduled",
            "meeting_link": f"https://meet.google.com/hr-interview-{len(_scheduled_interviews) + 1}",
            "created_at": datetime.now().isoformat(),
        }
        _scheduled_interviews.append(interview)

        return (
            f"📅 **Interview Scheduled!**\n\n"
            f"- **Interview ID**: {interview['id']}\n"
            f"- **Candidate**: {candidate_name}\n"
            f"- **Email**: {candidate_email}\n"
            f"- **Scheduled Slot**: {interview['selected_slot']}\n"
            f"- **Meeting Link**: {interview['meeting_link']}\n"
            f"- **Status**: Confirmed ✅\n\n"
            f"A calendar invite and confirmation email will be sent to {candidate_email}."
        )

    def get_tools(self) -> dict[str, Any]:
        """Return dictionary of available tools for OpenAI function calling"""
        return {
            'generate_jd': self,
            'post_jd_to_form': self,
            'parse_resume': self,
            'score_candidate': self,
            'rank_and_shortlist': self,
            'schedule_interview': self,
        }
