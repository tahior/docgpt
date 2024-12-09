from typing import Protocol

from libdocgpt.models import CV, JobPosting
#
#
# class MatchingAlgorithmProtocol(Protocol):
#     def match(self, cv: CV, job_posting: JobPosting, ) -> float:
#         """
#         Determines the compatibility between a candidate's CV and a job posting.
#
#         Args:
#             cv (CVDict): The candidate's structured CV data.
#             job_posting (JobPostingDict): The job posting's structured data.
#
#         Returns:
#             float: A tuple containing the match score (0.0-1.0)
#         """
#         ...
#
#
# class SimpleKeywordMatcher:
#     def __init__(self, *keywords: str):
#         self.keywords = set([keyword.lower() for keyword in keywords])
#
#     def match(self, cv: CV, job_posting: JobPosting, ) -> float:
#         cv_skills = set([skill.lower() for skill in cv.get("skills", [])])
#         cv_job_title = cv.get("job_title", "").lower()
#         cv_summary = cv.get("summary", "").lower()
#
#         cv_words = cv_skills.union(set(cv_job_title.split()), set(cv_summary.split()))
#
#         job_skills = set([skill.lower() for skill in job_posting.get("skills_required", [])])
#         job_job_title = job_posting.get("job_title", "").lower()
#         job_summary = job_posting.get("summary", "").lower()
#
#         job_words = job_skills.union(set(job_job_title.split()), set(job_summary.split()))
#
#         matched_keywords = self.keywords.intersection(cv_words).intersection(job_words)
#         matched_count = len(matched_keywords)
#
#         total_keywords = len(self.keywords.intersection(job_words))
#         return min(matched_count / total_keywords, 1.0) if total_keywords > 0 else 0.0
#
#
# from sentence_transformers import SentenceTransformer
# from sklearn.metrics.pairwise import cosine_similarity
#
#
# class SemanticMatching(AdvancedMatchingAlgorithmProtocol):
#     def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
#         self.model = SentenceTransformer(model_name)
#
#     def preprocess(self, document: Dict[str, Any]) -> str:
#         text = " ".join(document.get("skills", []) +
#                         [document.get("job_title", ""),
#                          document.get("summary", "")])
#         return text.lower()
#
#     def vectorize(self, text: str) -> Any:
#         return self.model.encode(text)
#
#     def match(self, cv: Dict[str, Any], job_posting: Dict[str, Any], threshold: float = 70.0) -> Tuple[float, bool]:
#         cv_text = self.preprocess(cv)
#         job_text = self.preprocess(job_posting)
#
#         cv_vector = self.vectorize(cv_text)
#         job_vector = self.vectorize(job_text)
#
#         similarity = cosine_similarity([cv_vector], [job_vector])[0][0]
#         return similarity
