from pydantic import BaseModel, Field


class Contact(BaseModel):
    email: str
    linkedin: str
    github: str
    leetcode: str | None = None


class Education(BaseModel):
    institution: str
    degree: str
    start: str
    end: str
    cgpa: str | None = None
    current_status: str | None = None


class Experience(BaseModel):
    title: str
    organization: str
    period: str
    description: str


class Project(BaseModel):
    name: str
    period: str | None = None
    summary: str
    tech: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    limitations_and_notes: list[str] = Field(default_factory=list)
    repo_url: str | None = None


class Skills(BaseModel):
    programming: list[str] = Field(default_factory=list)
    libraries: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)



class LeetCodeStats(BaseModel):
    total_solved: int
    easy: int
    medium: int
    hard: int
    contest_rating: int | None = None
    contests_played: int | None = None
    active_days: int | None = None
    max_streak_days: int | None = None
    badges: list[str] = Field(default_factory=list)


class GrowthArea(BaseModel):
    area: str
    detail: str

class Profile(BaseModel):
    name: str
    overview: str
    contact: Contact
    education: list[Education]
    career_focus: list[str]
    experience: list[Experience]
    projects: list[Project]
    other_github_work: str | None = None
    skills: Skills
    leetcode: LeetCodeStats
    certifications: list[str]
    currently_learning: list[str]
    growth_areas: list[GrowthArea]

