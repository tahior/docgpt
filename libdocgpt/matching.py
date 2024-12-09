
class ExperienceEntry(TypedDict):
    company: str
    role: str
    duration: str
    description: str

class EducationEntry(TypedDict):
    institution: str
    degree: str
    field_of_study: str
    year: str

class ProjectEntry(TypedDict):
    name: str
    description: str
    technologies: List[str]

class CVDict(TypedDict):
    name: str
    email: str
    phone: Optional[str]
    skills: List[str]
    job_title: str
    summary: str
    experience: List[ExperienceEntry]
    education: List[EducationEntry]
    certifications: Optional[List[str]]
    projects: Optional[List[ProjectEntry]]
    linkedin_profile: Optional[str]

class CompanyDict(TypedDict):
    name: str
    industry: str
    location: str
    size: Optional[str]  # e.g., "50-200 employees"
    mission: Optional[str]

class JobPostingDict(TypedDict):
    title: str
    company: CompanyDict
    job_title: str
    summary: str
    skills_required: List[str]
    responsibilities: List[str]
    qualifications: List[str]
    experience_required: Optional[str]
    education_required: Optional[str]
    location: Optional[str]
    employment_type: Optional[str]  # e.g., Full-time, Part-time, Contract
    salary_range: Optional[str]
    benefits: Optional[List[str]]
    application_deadline: Optional[str]
    remote_option: Optional[bool]