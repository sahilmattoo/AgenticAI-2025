# Resume Matcher — Coding Agent Brief

## Objective

Build a resume-matching workflow that analyzes a candidate profile and recommends the role that best fits the candidate's demonstrated experience, skills, and relevant certifications.

## Solution Overview

The workflow should:

1. Extract the candidate's professional experience.
2. Extract the candidate's skills and skill-specific experience.
3. Use the extracted information to identify the best-suited role.

## Implementation Plan

### Phase 1: Prompt Pipeline

Create three prompts:

1. **Experience Analysis Prompt** — Extract total experience, skill-specific experience, seniority, and supporting evidence.
2. **Skill Analysis Prompt** — Extract technical skills, tools, platforms, and relevant certifications.
3. **Role Matcher Prompt** — Use the structured outputs from the first two prompts to recommend the best-suited role.

Execute the experience and skill analyses first. Pass both structured results into the role matcher rather than asking the matcher to analyze the original profile again.

### Phase 2: Enhanced Matching Logic

Add explicit reasoning criteria to the prompts so recommendations reflect the depth, breadth, and relevance of the candidate's experience.

#### Experience Evaluation

Do not determine seniority from total years of employment alone. Consider how many years the candidate has used each relevant skill and how broadly that experience applies to the target role.

Examples:

- A candidate with 7 total years of experience, including 7 years of Python, 5 years of TypeScript, and 5 years of AWS, may be rated **High** for a role requiring those skills.
- A candidate with 10 total years of experience, but only 4 years of Python, 3 years of TypeScript, and 3 years of AWS, may be rated **Mid** for the same role.

The rating must be based on evidence in the candidate profile. Missing dates or durations must not be invented.

#### Skill Evaluation

Evaluate both skill depth and relevant skill breadth. A long duration in one skill should not automatically outweigh a well-aligned combination of complementary skills.

Examples:

- Ten years of Python alone indicates strong depth but limited breadth for a multidisciplinary role.
- Five years of Python, four years of AWS, and three years of Generative AI, LLM, or AI experience may indicate a stronger fit for a cloud-based AI engineering role.

This comparison is role-dependent: the matcher should favor the skill combination that best satisfies the recommended role's needs.

#### Certification Evaluation

- Consider certifications issued by AWS, Microsoft Azure, and Anthropic.
- Give additional weight to a certification only when it directly supports a required or preferred skill for the recommended role.
- Do not infer a certification that is not explicitly listed in the candidate profile.

## Prompt Design Requirements

Each prompt must contain these clearly labeled sections:

1. **Role** — Define the model's professional perspective.
2. **Instruction** — State the rules and constraints it must follow.
3. **Action** — Describe the analysis it must perform.
4. **Output Structure** — Define the required structured response.

## Development Constraints

1. Use LangChain to construct and execute the workflow.
2. Configure the notebook to use the registered `python(agents)` Jupyter kernel.
3. Load the OpenAI API key from a `.env` file. Never place the key directly in the notebook or commit it to source control.
4. Use structured, validated outputs between pipeline stages.
5. Keep Phase 1 deterministic: experience analysis and skill analysis must run before role matching.

## Expected Deliverable

Create a runnable Jupyter notebook named `resumeMatcher_v1.ipynb` that demonstrates the complete Phase 1 pipeline with a sample candidate profile and a readable final recommendation.
