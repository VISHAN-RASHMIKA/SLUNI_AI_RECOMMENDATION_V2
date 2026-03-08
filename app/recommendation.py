# #     # # # # # # from sqlalchemy.orm import Session
# # # # # # # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # # # # # # from sklearn.metrics.pairwise import cosine_similarity
# # # # # # # # import pandas as pd
# # # # # # # # import numpy as np
# # # # # # # # from typing import List, Dict, Tuple
# # # # # # # # import re
# # # # # # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor

# # # # # # # # class RecommendationEngine:
# # # # # # # #     def __init__(self, db: Session):
# # # # # # # #         self.db = db
# # # # # # # #         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
# # # # # # # #         self.kuppi_vectors = None
# # # # # # # #         self.kuppi_df = None
# # # # # # # #         self.student_vectors = None
# # # # # # # #         self.student_df = None
        
# # # # # # # #     def preprocess_text(self, text: str) -> str:
# # # # # # # #         """Basic text preprocessing"""
# # # # # # # #         if not text:
# # # # # # # #             return ""
# # # # # # # #         # Convert to lowercase
# # # # # # # #         text = text.lower()
# # # # # # # #         # Remove special characters and digits
# # # # # # # #         text = re.sub(r'[^a-zA-Z\s]', '', text)
# # # # # # # #         return text
    
# # # # # # # #     def build_kuppi_vectors(self):
# # # # # # # #         """Build TF-IDF vectors for all Kuppis"""
# # # # # # # #         # Get all approved kuppis
# # # # # # # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == 'APPROVED').all()
        
# # # # # # # #         if not kuppis:
# # # # # # # #             return
        
# # # # # # # #         # Create a DataFrame with kuppi data
# # # # # # # #         kuppi_data = []
# # # # # # # #         for kuppi in kuppis:
# # # # # # # #             # Get related information
# # # # # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # # # # #             # Combine text fields for content similarity
# # # # # # # #             combined_text = f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} {subject.description if subject else ''}"
            
# # # # # # # #             kuppi_data.append({
# # # # # # # #                 'id': kuppi.id,
# # # # # # # #                 'title': kuppi.title,
# # # # # # # #                 'description': kuppi.description,
# # # # # # # #                 'price': float(kuppi.price),
# # # # # # # #                 'university_id': kuppi.university_id,
# # # # # # # #                 'university_name': university.name if university else '',
# # # # # # # #                 'department_id': kuppi.department_id,
# # # # # # # #                 'department_name': department.name if department else '',
# # # # # # # #                 'degree_id': kuppi.degree_id,
# # # # # # # #                 'degree_name': degree.name if degree else '',
# # # # # # # #                 'subject_id': kuppi.subject_id,
# # # # # # # #                 'subject_name': subject.name if subject else '',
# # # # # # # #                 'tutor_id': kuppi.tutor_id,
# # # # # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # # # # #                 'combined_text': self.preprocess_text(combined_text)
# # # # # # # #             })
        
# # # # # # # #         self.kuppi_df = pd.DataFrame(kuppi_data)
        
# # # # # # # #         # Create TF-IDF vectors
# # # # # # # #         self.kuppi_vectors = self.tfidf_vectorizer.fit_transform(self.kuppi_df['combined_text'])
    
# # # # # # # #     def build_student_vectors(self):
# # # # # # # #         """Build interaction vectors for all students"""
# # # # # # # #         # Get all students
# # # # # # # #         students = self.db.query(Student).all()
        
# # # # # # # #         if not students:
# # # # # # # #             return
        
# # # # # # # #         student_data = []
        
# # # # # # # #         for student in students:
# # # # # # # #             # Get student's enrollments
# # # # # # # #             enrollments = self.db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
# # # # # # # #             enrolled_kuppi_ids = [e.kuppi_id for e in enrollments]
            
# # # # # # # #             # Get student's reviews
# # # # # # # #             reviews = self.db.query(Review).filter(Review.student_id == student.id).all()
# # # # # # # #             reviewed_kuppi_ids = [r.kuppi_id for r in reviews]
            
# # # # # # # #             # Get student's questions
# # # # # # # #             questions = self.db.query(Question).filter(Question.student_id == student.id).all()
# # # # # # # #             asked_kuppi_ids = [q.kuppi_id for q in questions]
            
# # # # # # # #             # Combine all interactions
# # # # # # # #             all_interacted_kuppi_ids = list(set(enrolled_kuppi_ids + reviewed_kuppi_ids + asked_kuppi_ids))
            
# # # # # # # #             # Get the kuppis the student interacted with
# # # # # # # #             interacted_kuppis = self.db.query(Kuppi).filter(Kuppi.id.in_(all_interacted_kuppi_ids)).all()
            
# # # # # # # #             # Create a profile based on the content of interacted kuppis
# # # # # # # #             profile_text = ""
# # # # # # # #             for kuppi in interacted_kuppis:
# # # # # # # #                 subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # # # #                 profile_text += f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} "
            
# # # # # # # #             student_data.append({
# # # # # # # #                 'id': student.id,
# # # # # # # #                 'university_id': student.university_id,
# # # # # # # #                 'department_id': student.department_id,
# # # # # # # #                 'degree_id': student.degree_id,
# # # # # # # #                 'academic_year': student.academic_year,
# # # # # # # #                 'enrolled_kuppi_ids': enrolled_kuppi_ids,
# # # # # # # #                 'reviewed_kuppi_ids': reviewed_kuppi_ids,
# # # # # # # #                 'asked_kuppi_ids': asked_kuppi_ids,
# # # # # # # #                 'profile_text': self.preprocess_text(profile_text)
# # # # # # # #             })
        
# # # # # # # #         self.student_df = pd.DataFrame(student_data)
        
# # # # # # # #         # Create TF-IDF vectors for student profiles
# # # # # # # #         if not self.student_df['profile_text'].str.strip().empty:
# # # # # # # #             self.student_vectors = self.tfidf_vectorizer.transform(self.student_df['profile_text'])
    
# # # # # # # #     def get_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # # # # #         """Get top-N recommendations for a student"""
# # # # # # # #         # Build vectors if not already built
# # # # # # # #         if self.kuppi_vectors is None:
# # # # # # # #             self.build_kuppi_vectors()
        
# # # # # # # #         if self.student_vectors is None:
# # # # # # # #             self.build_student_vectors()
        
# # # # # # # #         # Check if student exists
# # # # # # # #         student_row = self.student_df[self.student_df['id'] == student_id]
# # # # # # # #         if student_row.empty:
# # # # # # # #             return []
        
# # # # # # # #         student_idx = student_row.index[0]
# # # # # # # #         student_vector = self.student_vectors[student_idx]
        
# # # # # # # #         # Get student's enrolled kuppis to exclude them from recommendations
# # # # # # # #         enrolled_kuppi_ids = student_row.iloc[0]['enrolled_kuppi_ids']
        
# # # # # # # #         # Calculate cosine similarity between student and all kuppis
# # # # # # # #         similarity_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
# # # # # # # #         # Get indices of top similar kuppis
# # # # # # # #         top_indices = similarity_scores.argsort()[-top_n*2:][::-1]  # Get more to filter out enrolled ones
        
# # # # # # # #         # Filter out already enrolled kuppis and get top N
# # # # # # # #         recommendations = []
# # # # # # # #         for idx in top_indices:
# # # # # # # #             kuppi_id = self.kuppi_df.iloc[idx]['id']
# # # # # # # #             if kuppi_id not in enrolled_kuppi_ids:
# # # # # # # #                 kuppi_data = self.kuppi_df.iloc[idx].to_dict()
# # # # # # # #                 kuppi_data['similarity_score'] = float(similarity_scores[idx])
# # # # # # # #                 recommendations.append(kuppi_data)
                
# # # # # # # #                 if len(recommendations) >= top_n:
# # # # # # # #                     break
        
# # # # # # # #         return recommendations
    
# # # # # # # #     def refresh_models(self):
# # # # # # # #         """Refresh the recommendation models"""
# # # # # # # #         self.build_kuppi_vectors()
# # # # # # # #         self.build_student_vectors()

# # # # # # # from sqlalchemy.orm import Session
# # # # # # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # # # # # from sklearn.metrics.pairwise import cosine_similarity
# # # # # # # import pandas as pd
# # # # # # # import numpy as np
# # # # # # # from typing import List, Dict, Tuple
# # # # # # # import re
# # # # # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor

# # # # # # # class RecommendationEngine:
# # # # # # #     def __init__(self, db: Session):
# # # # # # #         self.db = db
# # # # # # #         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
# # # # # # #         self.kuppi_vectors = None
# # # # # # #         self.kuppi_df = None
# # # # # # #         self.student_vectors = None
# # # # # # #         self.student_df = None
        
# # # # # # #     def preprocess_text(self, text: str) -> str:
# # # # # # #         """Basic text preprocessing"""
# # # # # # #         if not text:
# # # # # # #             return ""
# # # # # # #         # Convert to lowercase
# # # # # # #         text = text.lower()
# # # # # # #         # Remove special characters and digits
# # # # # # #         text = re.sub(r'[^a-zA-Z\s]', '', text)
# # # # # # #         return text
    
# # # # # # #     def build_kuppi_vectors(self):
# # # # # # #         """Build TF-IDF vectors for all Kuppis"""
# # # # # # #         # Get all approved kuppis
# # # # # # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == 'APPROVED').all()
        
# # # # # # #         if not kuppis:
# # # # # # #             return
        
# # # # # # #         # Create a DataFrame with kuppi data
# # # # # # #         kuppi_data = []
# # # # # # #         for kuppi in kuppis:
# # # # # # #             # Get related information
# # # # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # # # #             # Combine text fields for content similarity
# # # # # # #             combined_text = f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} {subject.description if subject else ''}"
            
# # # # # # #             kuppi_data.append({
# # # # # # #                 'id': kuppi.id,
# # # # # # #                 'title': kuppi.title,
# # # # # # #                 'description': kuppi.description,
# # # # # # #                 'price': float(kuppi.price),
# # # # # # #                 'university_id': kuppi.university_id,
# # # # # # #                 'university_name': university.name if university else '',
# # # # # # #                 'department_id': kuppi.department_id,
# # # # # # #                 'department_name': department.name if department else '',
# # # # # # #                 'degree_id': kuppi.degree_id,
# # # # # # #                 'degree_name': degree.name if degree else '',
# # # # # # #                 'subject_id': kuppi.subject_id,
# # # # # # #                 'subject_name': subject.name if subject else '',
# # # # # # #                 'tutor_id': kuppi.tutor_id,
# # # # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # # # #                 'combined_text': self.preprocess_text(combined_text)
# # # # # # #             })
        
# # # # # # #         self.kuppi_df = pd.DataFrame(kuppi_data)
        
# # # # # # #         # Create TF-IDF vectors
# # # # # # #         self.kuppi_vectors = self.tfidf_vectorizer.fit_transform(self.kuppi_df['combined_text'])
    
# # # # # # #     def build_student_vectors(self):
# # # # # # #         """Build interaction vectors for all students"""
# # # # # # #         # Get all students
# # # # # # #         students = self.db.query(Student).all()
        
# # # # # # #         if not students:
# # # # # # #             return
        
# # # # # # #         student_data = []
        
# # # # # # #         for student in students:
# # # # # # #             # Get student's enrollments
# # # # # # #             enrollments = self.db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
# # # # # # #             enrolled_kuppi_ids = [e.kuppi_id for e in enrollments]
            
# # # # # # #             # Get student's reviews
# # # # # # #             reviews = self.db.query(Review).filter(Review.student_id == student.id).all()
# # # # # # #             reviewed_kuppi_ids = [r.kuppi_id for r in reviews]
            
# # # # # # #             # Get student's questions
# # # # # # #             questions = self.db.query(Question).filter(Question.student_id == student.id).all()
# # # # # # #             asked_kuppi_ids = [q.kuppi_id for q in questions]
            
# # # # # # #             # Combine all interactions
# # # # # # #             all_interacted_kuppi_ids = list(set(enrolled_kuppi_ids + reviewed_kuppi_ids + asked_kuppi_ids))
            
# # # # # # #             # Get the kuppis the student interacted with
# # # # # # #             interacted_kuppis = self.db.query(Kuppi).filter(Kuppi.id.in_(all_interacted_kuppi_ids)).all()
            
# # # # # # #             # Create a profile based on the content of interacted kuppis
# # # # # # #             profile_text = ""
# # # # # # #             for kuppi in interacted_kuppis:
# # # # # # #                 subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # # #                 profile_text += f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} "
            
# # # # # # #             student_data.append({
# # # # # # #                 'id': student.id,
# # # # # # #                 'university_id': student.university_id,
# # # # # # #                 'department_id': student.department_id,
# # # # # # #                 'degree_id': student.degree_id,
# # # # # # #                 'academic_year': student.academic_year,
# # # # # # #                 'enrolled_kuppi_ids': enrolled_kuppi_ids,
# # # # # # #                 'reviewed_kuppi_ids': reviewed_kuppi_ids,
# # # # # # #                 'asked_kuppi_ids': asked_kuppi_ids,
# # # # # # #                 'profile_text': self.preprocess_text(profile_text)
# # # # # # #             })
        
# # # # # # #         self.student_df = pd.DataFrame(student_data)
        
# # # # # # #         # Create TF-IDF vectors for student profiles
# # # # # # #         if not self.student_df['profile_text'].str.strip().empty:
# # # # # # #             self.student_vectors = self.tfidf_vectorizer.transform(self.student_df['profile_text'])
    
# # # # # # #     def get_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # # # #         """Get top-N recommendations for a student"""
# # # # # # #         # Build vectors if not already built
# # # # # # #         if self.kuppi_vectors is None:
# # # # # # #             self.build_kuppi_vectors()
        
# # # # # # #         if self.student_vectors is None:
# # # # # # #             self.build_student_vectors()
        
# # # # # # #         # Check if student exists
# # # # # # #         student_row = self.student_df[self.student_df['id'] == student_id]
# # # # # # #         if student_row.empty:
# # # # # # #             return []
        
# # # # # # #         student_idx = student_row.index[0]
# # # # # # #         student_vector = self.student_vectors[student_idx]
        
# # # # # # #         # Get student's enrolled kuppis to exclude them from recommendations
# # # # # # #         enrolled_kuppi_ids = student_row.iloc[0]['enrolled_kuppi_ids']
        
# # # # # # #         # Calculate cosine similarity between student and all kuppis
# # # # # # #         similarity_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
# # # # # # #         # Get indices of top similar kuppis
# # # # # # #         top_indices = similarity_scores.argsort()[-top_n*2:][::-1]  # Get more to filter out enrolled ones
        
# # # # # # #         # Filter out already enrolled kuppis and get top N
# # # # # # #         recommendations = []
# # # # # # #         for idx in top_indices:
# # # # # # #             kuppi_id = self.kuppi_df.iloc[idx]['id']
# # # # # # #             if kuppi_id not in enrolled_kuppi_ids:
# # # # # # #                 kuppi_data = self.kuppi_df.iloc[idx].to_dict()
# # # # # # #                 kuppi_data['similarity_score'] = float(similarity_scores[idx])
# # # # # # #                 recommendations.append(kuppi_data)
                
# # # # # # #                 if len(recommendations) >= top_n:
# # # # # # #                     break
        
# # # # # # #         return recommendations
    
# # # # # # #     def get_fallback_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # # # #         """Get fallback recommendations based on popular kuppis when student has no interaction history"""
# # # # # # #         # Get student's university, department, and degree
# # # # # # #         student = self.db.query(Student).filter(Student.id == student_id).first()
# # # # # # #         if not student:
# # # # # # #             return []
        
# # # # # # #         # Get popular kuppis from the same university/department/degree
# # # # # # #         kuppis = self.db.query(Kuppi).filter(
# # # # # # #             Kuppi.status == 'APPROVED',
# # # # # # #             Kuppi.university_id == student.university_id
# # # # # # #         ).limit(top_n * 2).all()
        
# # # # # # #         # If not enough kuppis from the same university, get from the same department
# # # # # # #         if len(kuppis) < top_n:
# # # # # # #             department_kuppis = self.db.query(Kuppi).filter(
# # # # # # #                 Kuppi.status == 'APPROVED',
# # # # # # #                 Kuppi.department_id == student.department_id,
# # # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # # #             kuppis.extend(department_kuppis)
        
# # # # # # #         # If still not enough, get from the same degree
# # # # # # #         if len(kuppis) < top_n:
# # # # # # #             degree_kuppis = self.db.query(Kuppi).filter(
# # # # # # #                 Kuppi.status == 'APPROVED',
# # # # # # #                 Kuppi.degree_id == student.degree_id,
# # # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # # #             kuppis.extend(degree_kuppis)
        
# # # # # # #         # If still not enough, get any approved kuppis
# # # # # # #         if len(kuppis) < top_n:
# # # # # # #             any_kuppis = self.db.query(Kuppi).filter(
# # # # # # #                 Kuppi.status == 'APPROVED',
# # # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # # #             kuppis.extend(any_kuppis)
        
# # # # # # #         # Convert to recommendation format
# # # # # # #         recommendations = []
# # # # # # #         for kuppi in kuppis[:top_n]:
# # # # # # #             # Get related information
# # # # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # # # #             recommendations.append({
# # # # # # #                 'id': kuppi.id,
# # # # # # #                 'title': kuppi.title,
# # # # # # #                 'description': kuppi.description,
# # # # # # #                 'price': float(kuppi.price),
# # # # # # #                 'university_id': kuppi.university_id,
# # # # # # #                 'university_name': university.name if university else '',
# # # # # # #                 'department_id': kuppi.department_id,
# # # # # # #                 'department_name': department.name if department else '',
# # # # # # #                 'degree_id': kuppi.degree_id,
# # # # # # #                 'degree_name': degree.name if degree else '',
# # # # # # #                 'subject_id': kuppi.subject_id,
# # # # # # #                 'subject_name': subject.name if subject else '',
# # # # # # #                 'tutor_id': kuppi.tutor_id,
# # # # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # # # #                 'similarity_score': 0.5  # Default similarity score for fallback recommendations
# # # # # # #             })
        
# # # # # # #         return recommendations
    
# # # # # # #     def refresh_models(self):
# # # # # # #         """Refresh the recommendation models"""
# # # # # # #         self.build_kuppi_vectors()
# # # # # # #         self.build_student_vectors()

# # # # # # from sqlalchemy.orm import Session
# # # # # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # # # # from sklearn.metrics.pairwise import cosine_similarity
# # # # # # import pandas as pd
# # # # # # import numpy as np
# # # # # # from typing import List, Dict, Tuple
# # # # # # import re
# # # # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor

# # # # # # class RecommendationEngine:
# # # # # #     def __init__(self, db: Session):
# # # # # #         self.db = db
# # # # # #         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
# # # # # #         self.kuppi_vectors = None
# # # # # #         self.kuppi_df = None
# # # # # #         self.student_vectors = None
# # # # # #         self.student_df = None
        
# # # # # #     def preprocess_text(self, text: str) -> str:
# # # # # #         """Basic text preprocessing"""
# # # # # #         if not text:
# # # # # #             return ""
# # # # # #         # Convert to lowercase
# # # # # #         text = text.lower()
# # # # # #         # Remove special characters and digits
# # # # # #         text = re.sub(r'[^a-zA-Z\s]', '', text)
# # # # # #         return text
    
# # # # # #     def build_kuppi_vectors(self):
# # # # # #         """Build TF-IDF vectors for all Kuppis"""
# # # # # #         # Get all approved kuppis
# # # # # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == 'APPROVED').all()
        
# # # # # #         if not kuppis:
# # # # # #             return
        
# # # # # #         # Create a DataFrame with kuppi data
# # # # # #         kuppi_data = []
# # # # # #         for kuppi in kuppis:
# # # # # #             # Get related information
# # # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # # #             # Combine text fields for content similarity
# # # # # #             combined_text = f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} {subject.description if subject else ''}"
            
# # # # # #             kuppi_data.append({
# # # # # #                 'id': kuppi.id,
# # # # # #                 'title': kuppi.title,
# # # # # #                 'description': kuppi.description,
# # # # # #                 'price': float(kuppi.price),
# # # # # #                 'university_id': kuppi.university_id,
# # # # # #                 'university_name': university.name if university else '',
# # # # # #                 'department_id': kuppi.department_id,
# # # # # #                 'department_name': department.name if department else '',
# # # # # #                 'degree_id': kuppi.degree_id,
# # # # # #                 'degree_name': degree.name if degree else '',
# # # # # #                 'subject_id': kuppi.subject_id,
# # # # # #                 'subject_name': subject.name if subject else '',
# # # # # #                 'tutor_id': kuppi.tutor_id,
# # # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # # #                 'combined_text': self.preprocess_text(combined_text)
# # # # # #             })
        
# # # # # #         self.kuppi_df = pd.DataFrame(kuppi_data)
        
# # # # # #         # Create TF-IDF vectors
# # # # # #         self.kuppi_vectors = self.tfidf_vectorizer.fit_transform(self.kuppi_df['combined_text'])
    
# # # # # #     def build_student_vectors(self):
# # # # # #         """Build interaction vectors for all students"""
# # # # # #         # Get all students
# # # # # #         students = self.db.query(Student).all()
        
# # # # # #         if not students:
# # # # # #             return
        
# # # # # #         student_data = []
        
# # # # # #         for student in students:
# # # # # #             # Get student's enrollments
# # # # # #             enrollments = self.db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
# # # # # #             enrolled_kuppi_ids = [e.kuppi_id for e in enrollments]
            
# # # # # #             # Get student's reviews
# # # # # #             reviews = self.db.query(Review).filter(Review.student_id == student.id).all()
# # # # # #             reviewed_kuppi_ids = [r.kuppi_id for r in reviews]
            
# # # # # #             # Get student's questions
# # # # # #             questions = self.db.query(Question).filter(Question.student_id == student.id).all()
# # # # # #             asked_kuppi_ids = [q.kuppi_id for q in questions]
            
# # # # # #             # Combine all interactions
# # # # # #             all_interacted_kuppi_ids = list(set(enrolled_kuppi_ids + reviewed_kuppi_ids + asked_kuppi_ids))
            
# # # # # #             # Get the kuppis the student interacted with
# # # # # #             interacted_kuppis = self.db.query(Kuppi).filter(Kuppi.id.in_(all_interacted_kuppi_ids)).all()
            
# # # # # #             # Create a profile based on the content of interacted kuppis
# # # # # #             profile_text = ""
# # # # # #             for kuppi in interacted_kuppis:
# # # # # #                 subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # #                 profile_text += f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} "
            
# # # # # #             student_data.append({
# # # # # #                 'id': student.id,
# # # # # #                 'university_id': student.university_id,
# # # # # #                 'department_id': student.department_id,
# # # # # #                 'degree_id': student.degree_id,
# # # # # #                 'academic_year': student.academic_year,
# # # # # #                 'enrolled_kuppi_ids': enrolled_kuppi_ids,
# # # # # #                 'reviewed_kuppi_ids': reviewed_kuppi_ids,
# # # # # #                 'asked_kuppi_ids': asked_kuppi_ids,
# # # # # #                 'profile_text': self.preprocess_text(profile_text)
# # # # # #             })
        
# # # # # #         self.student_df = pd.DataFrame(student_data)
        
# # # # # #         # Create TF-IDF vectors for student profiles
# # # # # #         if not self.student_df['profile_text'].str.strip().empty:
# # # # # #             self.student_vectors = self.tfidf_vectorizer.transform(self.student_df['profile_text'])
    
# # # # # #     def get_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # # #         """Get top-N recommendations for a student"""
# # # # # #         # Build vectors if not already built
# # # # # #         if self.kuppi_vectors is None:
# # # # # #             self.build_kuppi_vectors()
        
# # # # # #         if self.student_vectors is None:
# # # # # #             self.build_student_vectors()
        
# # # # # #         # Check if student exists
# # # # # #         student_row = self.student_df[self.student_df['id'] == student_id]
# # # # # #         if student_row.empty:
# # # # # #             return []
        
# # # # # #         student_idx = student_row.index[0]
# # # # # #         student_vector = self.student_vectors[student_idx]
        
# # # # # #         # Get student's enrolled kuppis to exclude them from recommendations
# # # # # #         enrolled_kuppi_ids = student_row.iloc[0]['enrolled_kuppi_ids']
        
# # # # # #         # Calculate cosine similarity between student and all kuppis
# # # # # #         similarity_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
# # # # # #         # Get indices of top similar kuppis
# # # # # #         top_indices = similarity_scores.argsort()[-top_n*2:][::-1]  # Get more to filter out enrolled ones
        
# # # # # #         # Filter out already enrolled kuppis and get top N
# # # # # #         recommendations = []
# # # # # #         for idx in top_indices:
# # # # # #             kuppi_id = self.kuppi_df.iloc[idx]['id']
# # # # # #             if kuppi_id not in enrolled_kuppi_ids:
# # # # # #                 kuppi_data = self.kuppi_df.iloc[idx].to_dict()
# # # # # #                 kuppi_data['similarity_score'] = float(similarity_scores[idx])
# # # # # #                 recommendations.append(kuppi_data)
                
# # # # # #                 if len(recommendations) >= top_n:
# # # # # #                     break
        
# # # # # #         return recommendations
    
# # # # # #     def get_fallback_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # # #         """Get fallback recommendations based on popular kuppis when student has no interaction history"""
# # # # # #         # Get student's university, department, and degree
# # # # # #         student = self.db.query(Student).filter(Student.id == student_id).first()
# # # # # #         if not student:
# # # # # #             return []
        
# # # # # #         # Get popular kuppis from the same university/department/degree
# # # # # #         kuppis = self.db.query(Kuppi).filter(
# # # # # #             Kuppi.status == 'APPROVED',
# # # # # #             Kuppi.university_id == student.university_id
# # # # # #         ).limit(top_n * 2).all()
        
# # # # # #         # If not enough kuppis from the same university, get from the same department
# # # # # #         if len(kuppis) < top_n:
# # # # # #             department_kuppis = self.db.query(Kuppi).filter(
# # # # # #                 Kuppi.status == 'APPROVED',
# # # # # #                 Kuppi.department_id == student.department_id,
# # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # #             kuppis.extend(department_kuppis)
        
# # # # # #         # If still not enough, get from the same degree
# # # # # #         if len(kuppis) < top_n:
# # # # # #             degree_kuppis = self.db.query(Kuppi).filter(
# # # # # #                 Kuppi.status == 'APPROVED',
# # # # # #                 Kuppi.degree_id == student.degree_id,
# # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # #             kuppis.extend(degree_kuppis)
        
# # # # # #         # If still not enough, get any approved kuppis
# # # # # #         if len(kuppis) < top_n:
# # # # # #             any_kuppis = self.db.query(Kuppi).filter(
# # # # # #                 Kuppi.status == 'APPROVED',
# # # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # # #             ).limit(top_n - len(kuppis)).all()
# # # # # #             kuppis.extend(any_kuppis)
        
# # # # # #         # Convert to recommendation format
# # # # # #         recommendations = []
# # # # # #         for kuppi in kuppis[:top_n]:
# # # # # #             # Get related information
# # # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # # #             recommendations.append({
# # # # # #                 'id': kuppi.id,
# # # # # #                 'title': kuppi.title,
# # # # # #                 'description': kuppi.description,
# # # # # #                 'price': float(kuppi.price),
# # # # # #                 'university_id': kuppi.university_id,
# # # # # #                 'university_name': university.name if university else '',
# # # # # #                 'department_id': kuppi.department_id,
# # # # # #                 'department_name': department.name if department else '',
# # # # # #                 'degree_id': kuppi.degree_id,
# # # # # #                 'degree_name': degree.name if degree else '',
# # # # # #                 'subject_id': kuppi.subject_id,
# # # # # #                 'subject_name': subject.name if subject else '',
# # # # # #                 'tutor_id': kuppi.tutor_id,
# # # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # # #                 'similarity_score': 0.5  # Default similarity score for fallback recommendations
# # # # # #             })
        
# # # # # #         return recommendations
    
# # # # # #     def refresh_models(self):
# # # # # #         """Refresh the recommendation models"""
# # # # # #         self.build_kuppi_vectors()
# # # # # #         self.build_student_vectors()

# # # # # from sqlalchemy.orm import Session
# # # # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # # # from sklearn.metrics.pairwise import cosine_similarity
# # # # # import pandas as pd
# # # # # import numpy as np
# # # # # from typing import List, Dict, Tuple
# # # # # import re
# # # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor

# # # # # class RecommendationEngine:
# # # # #     def __init__(self, db: Session):
# # # # #         self.db = db
# # # # #         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
# # # # #         self.kuppi_vectors = None
# # # # #         self.kuppi_df = None
# # # # #         self.student_vectors = None
# # # # #         self.student_df = None
        
# # # # #     def preprocess_text(self, text: str) -> str:
# # # # #         """Basic text preprocessing"""
# # # # #         if not text:
# # # # #             return ""
# # # # #         # Convert to lowercase
# # # # #         text = text.lower()
# # # # #         # Remove special characters and digits
# # # # #         text = re.sub(r'[^a-zA-Z\s]', '', text)
# # # # #         return text
    
# # # # #     def build_kuppi_vectors(self):
# # # # #         """Build TF-IDF vectors for all Kuppis"""
# # # # #         # Get all approved kuppis
# # # # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == 'APPROVED').all()
        
# # # # #         if not kuppis:
# # # # #             return
        
# # # # #         # Create a DataFrame with kuppi data
# # # # #         kuppi_data = []
# # # # #         for kuppi in kuppis:
# # # # #             # Get related information
# # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # #             # Combine text fields for content similarity
# # # # #             combined_text = f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} {subject.description if subject else ''}"
            
# # # # #             kuppi_data.append({
# # # # #                 'id': kuppi.id,
# # # # #                 'title': kuppi.title,
# # # # #                 'description': kuppi.description,
# # # # #                 'price': float(kuppi.price),
# # # # #                 'university_id': kuppi.university_id,
# # # # #                 'university_name': university.name if university else '',
# # # # #                 'department_id': kuppi.department_id,
# # # # #                 'department_name': department.name if department else '',
# # # # #                 'degree_id': kuppi.degree_id,
# # # # #                 'degree_name': degree.name if degree else '',
# # # # #                 'subject_id': kuppi.subject_id,
# # # # #                 'subject_name': subject.name if subject else '',
# # # # #                 'tutor_id': kuppi.tutor_id,
# # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # #                 'combined_text': self.preprocess_text(combined_text)
# # # # #             })
        
# # # # #         self.kuppi_df = pd.DataFrame(kuppi_data)
        
# # # # #         # Create TF-IDF vectors
# # # # #         self.kuppi_vectors = self.tfidf_vectorizer.fit_transform(self.kuppi_df['combined_text'])
    
# # # # #     def build_student_vectors(self):
# # # # #         """Build interaction vectors for all students"""
# # # # #         # Get all students
# # # # #         students = self.db.query(Student).all()
        
# # # # #         if not students:
# # # # #             return
        
# # # # #         student_data = []
        
# # # # #         for student in students:
# # # # #             # Get student's enrollments
# # # # #             enrollments = self.db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
# # # # #             enrolled_kuppi_ids = [e.kuppi_id for e in enrollments]
            
# # # # #             # Get student's reviews
# # # # #             reviews = self.db.query(Review).filter(Review.student_id == student.id).all()
# # # # #             reviewed_kuppi_ids = [r.kuppi_id for r in reviews]
            
# # # # #             # Get student's questions
# # # # #             questions = self.db.query(Question).filter(Question.student_id == student.id).all()
# # # # #             asked_kuppi_ids = [q.kuppi_id for q in questions]
            
# # # # #             # Combine all interactions
# # # # #             all_interacted_kuppi_ids = list(set(enrolled_kuppi_ids + reviewed_kuppi_ids + asked_kuppi_ids))
            
# # # # #             # Get the kuppis the student interacted with
# # # # #             interacted_kuppis = self.db.query(Kuppi).filter(Kuppi.id.in_(all_interacted_kuppi_ids)).all()
            
# # # # #             # Create a profile based on the content of interacted kuppis
# # # # #             profile_text = ""
# # # # #             for kuppi in interacted_kuppis:
# # # # #                 subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # #                 profile_text += f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} "
            
# # # # #             student_data.append({
# # # # #                 'id': student.id,
# # # # #                 'university_id': student.university_id,
# # # # #                 'department_id': student.department_id,
# # # # #                 'degree_id': student.degree_id,
# # # # #                 'academic_year': student.academic_year,
# # # # #                 'enrolled_kuppi_ids': enrolled_kuppi_ids,
# # # # #                 'reviewed_kuppi_ids': reviewed_kuppi_ids,
# # # # #                 'asked_kuppi_ids': asked_kuppi_ids,
# # # # #                 'profile_text': self.preprocess_text(profile_text)
# # # # #             })
        
# # # # #         self.student_df = pd.DataFrame(student_data)
        
# # # # #         # Create TF-IDF vectors for student profiles
# # # # #         if not self.student_df['profile_text'].str.strip().empty:
# # # # #             self.student_vectors = self.tfidf_vectorizer.transform(self.student_df['profile_text'])
    
# # # # #     def get_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # #         """Get top-N recommendations for a student"""
# # # # #         # Build vectors if not already built
# # # # #         if self.kuppi_vectors is None:
# # # # #             self.build_kuppi_vectors()
        
# # # # #         if self.student_vectors is None:
# # # # #             self.build_student_vectors()
        
# # # # #         # Check if student exists
# # # # #         student_row = self.student_df[self.student_df['id'] == student_id]
# # # # #         if student_row.empty:
# # # # #             return []
        
# # # # #         student_idx = student_row.index[0]
# # # # #         student_vector = self.student_vectors[student_idx]
        
# # # # #         # Get student's enrolled kuppis to exclude them from recommendations
# # # # #         enrolled_kuppi_ids = student_row.iloc[0]['enrolled_kuppi_ids']
        
# # # # #         # Calculate cosine similarity between student and all kuppis
# # # # #         similarity_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
# # # # #         # Get indices of top similar kuppis
# # # # #         top_indices = similarity_scores.argsort()[-top_n*2:][::-1]  # Get more to filter out enrolled ones
        
# # # # #         # Filter out already enrolled kuppis and get top N
# # # # #         recommendations = []
# # # # #         for idx in top_indices:
# # # # #             kuppi_id = self.kuppi_df.iloc[idx]['id']
# # # # #             if kuppi_id not in enrolled_kuppi_ids:
# # # # #                 kuppi_data = self.kuppi_df.iloc[idx].to_dict()
# # # # #                 kuppi_data['similarity_score'] = float(similarity_scores[idx])
# # # # #                 recommendations.append(kuppi_data)
                
# # # # #                 if len(recommendations) >= top_n:
# # # # #                     break
        
# # # # #         return recommendations
    
# # # # #     def get_fallback_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # # #         """Get fallback recommendations based on popular kuppis when student has no interaction history"""
# # # # #         # Get student's university, department, and degree
# # # # #         student = self.db.query(Student).filter(Student.id == student_id).first()
# # # # #         if not student:
# # # # #             return []
        
# # # # #         # Get popular kuppis from the same university/department/degree
# # # # #         kuppis = self.db.query(Kuppi).filter(
# # # # #             Kuppi.status == 'APPROVED',
# # # # #             Kuppi.university_id == student.university_id
# # # # #         ).limit(top_n * 2).all()
        
# # # # #         # If not enough kuppis from the same university, get from the same department
# # # # #         if len(kuppis) < top_n:
# # # # #             department_kuppis = self.db.query(Kuppi).filter(
# # # # #                 Kuppi.status == 'APPROVED',
# # # # #                 Kuppi.department_id == student.department_id,
# # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # #             ).limit(top_n - len(kuppis)).all()
# # # # #             kuppis.extend(department_kuppis)
        
# # # # #         # If still not enough, get from the same degree
# # # # #         if len(kuppis) < top_n:
# # # # #             degree_kuppis = self.db.query(Kuppi).filter(
# # # # #                 Kuppi.status == 'APPROVED',
# # # # #                 Kuppi.degree_id == student.degree_id,
# # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # #             ).limit(top_n - len(kuppis)).all()
# # # # #             kuppis.extend(degree_kuppis)
        
# # # # #         # If still not enough, get any approved kuppis
# # # # #         if len(kuppis) < top_n:
# # # # #             any_kuppis = self.db.query(Kuppi).filter(
# # # # #                 Kuppi.status == 'APPROVED',
# # # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # # #             ).limit(top_n - len(kuppis)).all()
# # # # #             kuppis.extend(any_kuppis)
        
# # # # #         # Convert to recommendation format
# # # # #         recommendations = []
# # # # #         for kuppi in kuppis[:top_n]:
# # # # #             # Get related information
# # # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # # #             recommendations.append({
# # # # #                 'id': kuppi.id,
# # # # #                 'title': kuppi.title,
# # # # #                 'description': kuppi.description,
# # # # #                 'price': float(kuppi.price),
# # # # #                 'university_id': kuppi.university_id,
# # # # #                 'university_name': university.name if university else '',
# # # # #                 'department_id': kuppi.department_id,
# # # # #                 'department_name': department.name if department else '',
# # # # #                 'degree_id': kuppi.degree_id,
# # # # #                 'degree_name': degree.name if degree else '',
# # # # #                 'subject_id': kuppi.subject_id,
# # # # #                 'subject_name': subject.name if subject else '',
# # # # #                 'tutor_id': kuppi.tutor_id,
# # # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # # #                 'similarity_score': 0.5  # Default similarity score for fallback recommendations
# # # # #             })
        
# # # # #         return recommendations
    
# # # # #     def refresh_models(self):
# # # # #         """Refresh the recommendation models"""
# # # # #         self.build_kuppi_vectors()
# # # # #         self.build_student_vectors()

# # # # from sqlalchemy.orm import Session
# # # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor, Question

# # # # from sklearn.metrics.pairwise import cosine_similarity
# # # # import pandas as pd
# # # # import numpy as np
# # # # from typing import List, Dict, Tuple
# # # # import re
# # # # from decimal import Decimal
# # # # from .database import Kuppi, User, Student, Enrollment, Review, University, Department, Degree, Subject, Tutor

# # # # class RecommendationEngine:
# # # #     def __init__(self, db: Session):
# # # #         self.db = db
# # # #         self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
# # # #         self.kuppi_vectors = None
# # # #         self.kuppi_df = None
# # # #         self.student_vectors = None
# # # #         self.student_df = None
        
# # # #     def preprocess_text(self, text: str) -> str:
# # # #         """Basic text preprocessing"""
# # # #         if not text:
# # # #             return ""
# # # #         # Convert to lowercase
# # # #         text = text.lower()
# # # #         # Remove special characters and digits
# # # #         text = re.sub(r'[^a-zA-Z\s]', '', text)
# # # #         return text
    
# # # #     def build_kuppi_vectors(self):
# # # #         """Build TF-IDF vectors for all Kuppis"""
# # # #         # Get all approved kuppis
# # # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == 'APPROVED').all()
        
# # # #         if not kuppis:
# # # #             return
        
# # # #         # Create a DataFrame with kuppi data
# # # #         kuppi_data = []
# # # #         for kuppi in kuppis:
# # # #             # Get related information
# # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # #             # Combine text fields for content similarity
# # # #             combined_text = f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} {subject.description if subject else ''}"
            
# # # #             kuppi_data.append({
# # # #                 'id': kuppi.id,
# # # #                 'title': kuppi.title,
# # # #                 'description': kuppi.description,
# # # #                 'price': float(kuppi.price) if kuppi.price else 0.0,  # Convert Decimal to float
# # # #                 'university_id': kuppi.university_id,
# # # #                 'university_name': university.name if university else '',
# # # #                 'department_id': kuppi.department_id,
# # # #                 'department_name': department.name if department else '',
# # # #                 'degree_id': kuppi.degree_id,
# # # #                 'degree_name': degree.name if degree else '',
# # # #                 'subject_id': kuppi.subject_id,
# # # #                 'subject_name': subject.name if subject else '',
# # # #                 'tutor_id': kuppi.tutor_id,
# # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # #                 'combined_text': self.preprocess_text(combined_text)
# # # #             })
        
# # # #         self.kuppi_df = pd.DataFrame(kuppi_data)
        
# # # #         # Create TF-IDF vectors
# # # #         self.kuppi_vectors = self.tfidf_vectorizer.fit_transform(self.kuppi_df['combined_text'])
    
# # # #     def build_student_vectors(self):
# # # #         """Build interaction vectors for all students"""
# # # #         # Get all students
# # # #         students = self.db.query(Student).all()
        
# # # #         if not students:
# # # #             return
        
# # # #         student_data = []
        
# # # #         for student in students:
# # # #             # Get student's enrollments
# # # #             enrollments = self.db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
# # # #             enrolled_kuppi_ids = [e.kuppi_id for e in enrollments]
            
# # # #             # Get student's reviews
# # # #             reviews = self.db.query(Review).filter(Review.student_id == student.id).all()
# # # #             reviewed_kuppi_ids = [r.kuppi_id for r in reviews]
            
# # # #             # Get student's questions
# # # #             questions = self.db.query(Question).filter(Question.student_id == student.id).all()
# # # #             asked_kuppi_ids = [q.kuppi_id for q in questions]
            
# # # #             # Combine all interactions
# # # #             all_interacted_kuppi_ids = list(set(enrolled_kuppi_ids + reviewed_kuppi_ids + asked_kuppi_ids))
            
# # # #             # Get the kuppis the student interacted with
# # # #             interacted_kuppis = self.db.query(Kuppi).filter(Kuppi.id.in_(all_interacted_kuppi_ids)).all()
            
# # # #             # Create a profile based on the content of interacted kuppis
# # # #             profile_text = ""
# # # #             for kuppi in interacted_kuppis:
# # # #                 subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # #                 profile_text += f"{kuppi.title} {kuppi.description} {subject.name if subject else ''} "
            
# # # #             student_data.append({
# # # #                 'id': student.id,
# # # #                 'university_id': student.university_id,
# # # #                 'department_id': student.department_id,
# # # #                 'degree_id': student.degree_id,
# # # #                 'academic_year': student.academic_year,
# # # #                 'enrolled_kuppi_ids': enrolled_kuppi_ids,
# # # #                 'reviewed_kuppi_ids': reviewed_kuppi_ids,
# # # #                 'asked_kuppi_ids': asked_kuppi_ids,
# # # #                 'profile_text': self.preprocess_text(profile_text)
# # # #             })
        
# # # #         self.student_df = pd.DataFrame(student_data)
        
# # # #         # Create TF-IDF vectors for student profiles
# # # #         if not self.student_df['profile_text'].str.strip().empty:
# # # #             self.student_vectors = self.tfidf_vectorizer.transform(self.student_df['profile_text'])
    
# # # #     def get_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # #         """Get top-N recommendations for a student"""
# # # #         # Build vectors if not already built
# # # #         if self.kuppi_vectors is None:
# # # #             self.build_kuppi_vectors()
        
# # # #         if self.student_vectors is None:
# # # #             self.build_student_vectors()
        
# # # #         # Check if student exists
# # # #         student_row = self.student_df[self.student_df['id'] == student_id]
# # # #         if student_row.empty:
# # # #             return []
        
# # # #         student_idx = student_row.index[0]
# # # #         student_vector = self.student_vectors[student_idx]
        
# # # #         # Get student's enrolled kuppis to exclude them from recommendations
# # # #         enrolled_kuppi_ids = student_row.iloc[0]['enrolled_kuppi_ids']
        
# # # #         # Calculate cosine similarity between student and all kuppis
# # # #         similarity_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
# # # #         # Get indices of top similar kuppis
# # # #         top_indices = similarity_scores.argsort()[-top_n*2:][::-1]  # Get more to filter out enrolled ones
        
# # # #         # Filter out already enrolled kuppis and get top N
# # # #         recommendations = []
# # # #         for idx in top_indices:
# # # #             kuppi_id = self.kuppi_df.iloc[idx]['id']
# # # #             if kuppi_id not in enrolled_kuppi_ids:
# # # #                 kuppi_data = self.kuppi_df.iloc[idx].to_dict()
# # # #                 kuppi_data['similarity_score'] = float(similarity_scores[idx])
# # # #                 recommendations.append(kuppi_data)
                
# # # #                 if len(recommendations) >= top_n:
# # # #                     break
        
# # # #         return recommendations
    
# # # #     def get_fallback_recommendations(self, student_id: int, top_n: int = 5) -> List[Dict]:
# # # #         """Get fallback recommendations based on popular kuppis when student has no interaction history"""
# # # #         # Get student's university, department, and degree
# # # #         student = self.db.query(Student).filter(Student.id == student_id).first()
# # # #         if not student:
# # # #             return []
        
# # # #         # Get popular kuppis from the same university/department/degree
# # # #         kuppis = self.db.query(Kuppi).filter(
# # # #             Kuppi.status == 'APPROVED',
# # # #             Kuppi.university_id == student.university_id
# # # #         ).limit(top_n * 2).all()
        
# # # #         # If not enough kuppis from the same university, get from the same department
# # # #         if len(kuppis) < top_n:
# # # #             department_kuppis = self.db.query(Kuppi).filter(
# # # #                 Kuppi.status == 'APPROVED',
# # # #                 Kuppi.department_id == student.department_id,
# # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # #             ).limit(top_n - len(kuppis)).all()
# # # #             kuppis.extend(department_kuppis)
        
# # # #         # If still not enough, get from the same degree
# # # #         if len(kuppis) < top_n:
# # # #             degree_kuppis = self.db.query(Kuppi).filter(
# # # #                 Kuppi.status == 'APPROVED',
# # # #                 Kuppi.degree_id == student.degree_id,
# # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # #             ).limit(top_n - len(kuppis)).all()
# # # #             kuppis.extend(degree_kuppis)
        
# # # #         # If still not enough, get any approved kuppis
# # # #         if len(kuppis) < top_n:
# # # #             any_kuppis = self.db.query(Kuppi).filter(
# # # #                 Kuppi.status == 'APPROVED',
# # # #                 Kuppi.id.notin_([k.id for k in kuppis])
# # # #             ).limit(top_n - len(kuppis)).all()
# # # #             kuppis.extend(any_kuppis)
        
# # # #         # Convert to recommendation format
# # # #         recommendations = []
# # # #         for kuppi in kuppis[:top_n]:
# # # #             # Get related information
# # # #             university = self.db.query(University).filter(University.id == kuppi.university_id).first()
# # # #             department = self.db.query(Department).filter(Department.id == kuppi.department_id).first()
# # # #             degree = self.db.query(Degree).filter(Degree.id == kuppi.degree_id).first()
# # # #             subject = self.db.query(Subject).filter(Subject.id == kuppi.subject_id).first()
# # # #             tutor = self.db.query(User).filter(User.id == kuppi.tutor_id).first()
            
# # # #             recommendations.append({
# # # #                 'id': kuppi.id,
# # # #                 'title': kuppi.title,
# # # #                 'description': kuppi.description,
# # # #                 'price': float(kuppi.price) if kuppi.price else 0.0,  # Convert Decimal to float
# # # #                 'university_id': kuppi.university_id,
# # # #                 'university_name': university.name if university else '',
# # # #                 'department_id': kuppi.department_id,
# # # #                 'department_name': department.name if department else '',
# # # #                 'degree_id': kuppi.degree_id,
# # # #                 'degree_name': degree.name if degree else '',
# # # #                 'subject_id': kuppi.subject_id,
# # # #                 'subject_name': subject.name if subject else '',
# # # #                 'tutor_id': kuppi.tutor_id,
# # # #                 'tutor_name': tutor.full_name if tutor else '',
# # # #                 'similarity_score': 0.5  # Default similarity score for fallback recommendations
# # # #             })
        
# # # #         return recommendations
    
# # # #     def refresh_models(self):
# # # #         """Refresh the recommendation models"""
# # # #         self.build_kuppi_vectors()
# # # #         self.build_student_vectors()

# # # from sqlalchemy.orm import Session
# # # from sklearn.feature_extraction.text import TfidfVectorizer
# # # from sklearn.metrics.pairwise import cosine_similarity
# # # import pandas as pd
# # # import re

# # # from .database import (
# # #     User, Student, Enrollment, Review, University,
# # #     Department, Degree, Subject, Tutor, Kuppi, Question
# # # )

# # # class RecommendationEngine:
# # #     def __init__(self, db: Session):
# # #         self.db = db
# # #         self.vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
# # #         self.kuppi_df = None
# # #         self.kuppi_vectors = None
# # #         self.student_df = None
# # #         self.student_vectors = None

# # #     def preprocess(self, text: str) -> str:
# # #         if not text:
# # #             return ""
# # #         text = text.lower()
# # #         return re.sub(r"[^a-z\s]", "", text)

# # #     def build_kuppi_vectors(self):
# # #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == "APPROVED").all()
# # #         if not kuppis:
# # #             return

# # #         data = []
# # #         for k in kuppis:
# # #             subject = self.db.query(Subject).get(k.subject_id)
# # #             tutor = self.db.query(User).get(k.tutor_id)
# # #             university = self.db.query(University).get(k.university_id)
# # #             department = self.db.query(Department).get(k.department_id)
# # #             degree = self.db.query(Degree).get(k.degree_id)

# # #             text = f"{k.title} {k.description} {subject.name if subject else ''}"

# # #             data.append({
# # #                 "id": k.id,
# # #                 "title": k.title,
# # #                 "description": k.description,
# # #                 "price": float(k.price or 0),
# # #                 "university_name": university.name if university else "",
# # #                 "department_name": department.name if department else "",
# # #                 "degree_name": degree.name if degree else "",
# # #                 "subject_name": subject.name if subject else "",
# # #                 "tutor_name": tutor.full_name if tutor else "",
# # #                 "combined_text": self.preprocess(text)
# # #             })

# # #         self.kuppi_df = pd.DataFrame(data)
# # #         self.kuppi_vectors = self.vectorizer.fit_transform(self.kuppi_df["combined_text"])

# # #     def build_student_vectors(self):
# # #         students = self.db.query(Student).all()
# # #         profiles = []

# # #         for s in students:
# # #             enrollments = self.db.query(Enrollment).filter_by(student_id=s.id).all()
# # #             reviews = self.db.query(Review).filter_by(student_id=s.id).all()
# # #             questions = self.db.query(Question).filter_by(student_id=s.id).all()

# # #             kuppi_ids = list(set(
# # #                 [e.kuppi_id for e in enrollments] +
# # #                 [r.kuppi_id for r in reviews] +
# # #                 [q.kuppi_id for q in questions]
# # #             ))

# # #             text = ""
# # #             for kid in kuppi_ids:
# # #                 k = self.db.query(Kuppi).get(kid)
# # #                 if k:
# # #                     text += f"{k.title} {k.description} "

# # #             profiles.append({
# # #                 "id": s.id,
# # #                 "profile_text": self.preprocess(text),
# # #                 "enrolled_ids": [e.kuppi_id for e in enrollments]
# # #             })

# # #         self.student_df = pd.DataFrame(profiles)
# # #         self.student_vectors = self.vectorizer.transform(self.student_df["profile_text"])

# # #     def get_recommendations(self, student_id: int, top_n: int = 5):
# # #         if self.kuppi_vectors is None:
# # #             self.build_kuppi_vectors()
# # #         if self.student_vectors is None:
# # #             self.build_student_vectors()

# # #         student_row = self.student_df[self.student_df["id"] == student_id]
# # #         if student_row.empty:
# # #             return []

# # #         idx = student_row.index[0]
# # #         student_vector = self.student_vectors[idx]
# # #         enrolled_ids = student_row.iloc[0]["enrolled_ids"]

# # #         scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
# # #         top_indices = scores.argsort()[::-1]

# # #         results = []
# # #         for i in top_indices:
# # #             if self.kuppi_df.iloc[i]["id"] in enrolled_ids:
# # #                 continue
# # #             item = self.kuppi_df.iloc[i].to_dict()
# # #             item["similarity_score"] = float(scores[i])
# # #             results.append(item)
# # #             if len(results) >= top_n:
# # #                 break

# # #         return results

# # #     def refresh_models(self):
# # #         self.build_kuppi_vectors()
# # #         self.build_student_vectors()


# # from sqlalchemy.orm import Session
# # from sklearn.feature_extraction.text import TfidfVectorizer
# # from sklearn.metrics.pairwise import cosine_similarity
# # import pandas as pd
# # import numpy as np
# # import re
# # from datetime import datetime

# # from .database import (
# #     User, Student, Enrollment, Review, University,
# #     Department, Degree, Subject, Tutor, Kuppi, Question
# # )

# # class RecommendationEngine:
# #     def __init__(self, db: Session):
# #         self.db = db
# #         self.vectorizer = TfidfVectorizer(
# #             stop_words="english",
# #             max_features=8000,
# #             ngram_range=(1, 2)  # bigrams for better text understanding
# #         )
# #         self.kuppi_df = None
# #         self.kuppi_vectors = None
# #         self.student_df = None
# #         self.student_vectors = None
# #         self.student_enrollments = {}  # student_id (user_id) → set of enrolled kuppi_ids

# #     def preprocess(self, text: str) -> str:
# #         if not text:
# #             return ""
# #         text = text.lower()
# #         text = re.sub(r"[^a-z\s]", "", text)
# #         return text

# #     def build_kuppi_vectors(self):
# #         kuppis = self.db.query(Kuppi).filter(Kuppi.status == "APPROVED").all()
# #         if not kuppis:
# #             return

# #         data = []
# #         for k in kuppis:
# #             subject = self.db.query(Subject).get(k.subject_id)
# #             tutor = self.db.query(User).get(k.tutor_id)
# #             university = self.db.query(University).get(k.university_id)
# #             department = self.db.query(Department).get(k.department_id)
# #             degree = self.db.query(Degree).get(k.degree_id)

# #             # Enhanced text representation
# #             text_parts = [
# #                 k.title or "",
# #                 k.description or "",
# #                 subject.name if subject else "",
# #                 subject.subject_code if subject else "",
# #                 tutor.full_name if tutor else "",
# #                 university.name if university else "",
# #                 department.name if department else "",
# #                 degree.name if degree else "",
# #             ]
# #             combined_text = " ".join(text_parts)
# #             processed_text = self.preprocess(combined_text)

# #             # Metadata for scoring
# #             avg_rating = self._get_average_rating(k)
# #             enrollment_count = self._get_enrollment_count(k)
# #             days_old = (datetime.utcnow() - k.created_at).days if k.created_at else 9999

# #             data.append({
# #                 "id": k.id,
# #                 "title": k.title,
# #                 "description": k.description,
# #                 "price": float(k.price or 0),
# #                 "university_name": university.name if university else "",
# #                 "department_name": department.name if department else "",
# #                 "degree_name": degree.name if degree else "",
# #                 "subject_name": subject.name if subject else "",
# #                 "tutor_name": tutor.full_name if tutor else "",
# #                 "tutor_id": tutor.id if tutor else None,
# #                 "avg_rating": avg_rating,
# #                 "enrollment_count": enrollment_count,
# #                 "days_old": days_old,
# #                 "combined_text": processed_text,
# #                 "university_id": k.university_id,
# #                 "department_id": k.department_id,
# #                 "degree_id": k.degree_id,
# #                 "academic_year": k.academic_year,
# #             })

# #         self.kuppi_df = pd.DataFrame(data)
# #         self.kuppi_vectors = self.vectorizer.fit_transform(self.kuppi_df["combined_text"])

# #     def _get_average_rating(self, kuppi: Kuppi) -> float:
# #         reviews = self.db.query(Review).filter(Review.kuppi_id == kuppi.id).all()
# #         if not reviews:
# #             return 3.0  # neutral default
# #         return sum(r.rating for r in reviews) / len(reviews)

# #     def _get_enrollment_count(self, kuppi: Kuppi) -> int:
# #         return self.db.query(Enrollment).filter(Enrollment.kuppi_id == kuppi.id).count()

# #     def build_student_vectors(self):
# #         students = self.db.query(Student).all()
# #         profiles = []
# #         self.student_enrollments = {}

# #         for s in students:
# #             # FIXED: Use s.id instead of s.user_id (Student.id == User.id)
# #             enrollments = self.db.query(Enrollment).filter_by(student_id=s.id).all()
# #             questions = self.db.query(Question).filter_by(student_id=s.id).all()
# #             reviews = self.db.query(Review).filter_by(student_id=s.id).all()

# #             kuppi_ids = set()
# #             text_parts = []

# #             for e in enrollments:
# #                 k = self.db.query(Kuppi).get(e.kuppi_id)
# #                 if k:
# #                     text_parts.append(f"{k.title} {k.description}")
# #                     kuppi_ids.add(k.id)

# #             for q in questions:
# #                 k = self.db.query(Kuppi).get(q.kuppi_id)
# #                 if k:
# #                     text_parts.append(f"{k.title} {k.description}")
# #                     kuppi_ids.add(k.id)

# #             for r in reviews:
# #                 k = self.db.query(Kuppi).get(r.kuppi_id)
# #                 if k:
# #                     text_parts.append(f"{k.title} {k.description}")
# #                     kuppi_ids.add(k.id)

# #             profile_text = " ".join(text_parts)
# #             processed_text = self.preprocess(profile_text)

# #             profiles.append({
# #                 "id": s.id,  # FIXED: Use s.id (which is the user's ID)
# #                 "profile_text": processed_text,
# #                 "university_id": s.university_id,
# #                 "department_id": s.department_id,
# #                 "degree_id": s.degree_id,
# #                 "academic_year": s.academic_year,
# #             })

# #             self.student_enrollments[s.id] = kuppi_ids  # FIXED: s.id

# #         self.student_df = pd.DataFrame(profiles)
# #         if not self.student_df.empty:
# #             self.student_vectors = self.vectorizer.transform(self.student_df["profile_text"])

# #     def get_recommendations(self, student_id: int, top_n: int = 8):
# #         if self.kuppi_df is None or self.kuppi_vectors is None:
# #             self.build_kuppi_vectors()
# #         if self.student_df is None or self.student_vectors is None:
# #             self.build_student_vectors()

# #         student_row = self.student_df[self.student_df["id"] == student_id]
# #         if student_row.empty:
# #             return self._get_cold_start_recommendations(student_id, top_n)

# #         idx = student_row.index[0]
# #         student_vector = self.student_vectors[idx]
# #         enrolled_ids = self.student_enrollments.get(student_id, set())

# #         # 1. Content similarity
# #         content_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()

# #         # 2. Metadata boost
# #         metadata_boost = np.ones(len(self.kuppi_df)) * 0.3
# #         student = student_row.iloc[0]
# #         for i, row in self.kuppi_df.iterrows():
# #             score = 0.0
# #             if row["university_id"] == student["university_id"]:
# #                 score += 0.6
# #             if row["department_id"] == student["department_id"]:
# #                 score += 0.5
# #             if row["degree_id"] == student["degree_id"]:
# #                 score += 0.4
# #             if row["academic_year"] == student["academic_year"]:
# #                 score += 0.35
# #             metadata_boost[i] = score

# #         # 3. Quality & popularity boost
# #         quality_boost = np.array([
# #             (row["avg_rating"] / 5.0) * 0.4 + 
# #             min(row["enrollment_count"] / 50, 1.0) * 0.3
# #             for _, row in self.kuppi_df.iterrows()
# #         ])

# #         # 4. Recency penalty
# #         recency_penalty = np.array([
# #             max(0, 1 - (row["days_old"] / 365)) * 0.25
# #             for _, row in self.kuppi_df.iterrows()
# #         ])

# #         # Final combined score
# #         final_scores = (
# #             content_scores * 0.55 +
# #             metadata_boost * 0.25 +
# #             quality_boost * 0.15 +
# #             recency_penalty * 0.05
# #         )

# #         top_indices = final_scores.argsort()[::-1]

# #         results = []
# #         seen_subjects = set()

# #         for i in top_indices:
# #             kuppi_id = int(self.kuppi_df.iloc[i]["id"])
# #             if kuppi_id in enrolled_ids:
# #                 continue

# #             subject = self.kuppi_df.iloc[i]["subject_name"]
# #             if subject in seen_subjects and len(results) > 3:
# #                 continue
# #             seen_subjects.add(subject)

# #             item = self.kuppi_df.iloc[i].to_dict()
# #             item["similarity_score"] = float(final_scores[i])
# #             results.append(item)

# #             if len(results) >= top_n:
# #                 break

# #         if len(results) < top_n:
# #             cold_results = self._get_cold_start_recommendations(student_id, top_n - len(results))
# #             results.extend(cold_results)

# #         return results[:top_n]

# #     def _get_cold_start_recommendations(self, student_id: int, top_n: int):
# #         # FIXED: Use Student.id instead of Student.user_id
# #         student = self.db.query(Student).filter(Student.id == student_id).first()
# #         if not student:
# #             popular = self.kuppi_df.sort_values("enrollment_count", ascending=False).head(top_n)
# #             return popular.to_dict(orient="records")

# #         same_uni = self.kuppi_df[self.kuppi_df["university_id"] == student.university_id]
# #         if len(same_uni) >= top_n:
# #             return same_uni.sort_values("enrollment_count", ascending=False).head(top_n).to_dict(orient="records")

# #         same_degree = self.kuppi_df[self.kuppi_df["degree_id"] == student.degree_id]
# #         candidates = pd.concat([same_uni, same_degree]).drop_duplicates()
# #         return candidates.sort_values("enrollment_count", ascending=False).head(top_n).to_dict(orient="records")

# #     def refresh_models(self):
# #         self.build_kuppi_vectors()
# #         self.build_student_vectors()




# from sqlalchemy.orm import Session
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity
# import pandas as pd
# import numpy as np
# import re
# from datetime import datetime

# from .database import (
#     User, Student, Enrollment, Review, University,
#     Department, Degree, Subject, Tutor, Kuppi, Question
# )

# class RecommendationEngine:
#     def __init__(self, db: Session):
#         self.db = db
#         self.vectorizer = TfidfVectorizer(
#             stop_words="english",
#             max_features=8000,
#             ngram_range=(1, 2)  # bigrams for better text understanding
#         )
#         self.kuppi_df = None
#         self.kuppi_vectors = None
#         self.student_df = None
#         self.student_vectors = None
#         self.student_enrollments = {}  # student_id (user_id) → set of enrolled kuppi_ids

#     def preprocess(self, text: str) -> str:
#         if not text:
#             return ""
#         text = text.lower()
#         text = re.sub(r"[^a-z\s]", "", text)
#         return text

#     def build_kuppi_vectors(self):
#         kuppis = self.db.query(Kuppi).filter(Kuppi.status == "APPROVED").all()
#         if not kuppis:
#             return

#         data = []
#         for k in kuppis:
#             subject = self.db.query(Subject).get(k.subject_id)
#             tutor = self.db.query(User).get(k.tutor_id)
#             university = self.db.query(University).get(k.university_id)
#             department = self.db.query(Department).get(k.department_id)
#             degree = self.db.query(Degree).get(k.degree_id)

#             # Enhanced text representation
#             text_parts = [
#                 k.title or "",
#                 k.description or "",
#                 subject.name if subject else "",
#                 subject.subject_code if subject else "",
#                 tutor.full_name if tutor else "",
#                 university.name if university else "",
#                 department.name if department else "",
#                 degree.name if degree else "",
#             ]
#             combined_text = " ".join(text_parts)
#             processed_text = self.preprocess(combined_text)

#             # Metadata for scoring
#             avg_rating = self._get_average_rating(k)
#             enrollment_count = self._get_enrollment_count(k)
#             days_old = (datetime.utcnow() - k.created_at).days if k.created_at else 9999

#             data.append({
#                 "id": k.id,
#                 "title": k.title,
#                 "description": k.description,
#                 "price": float(k.price or 0),
#                 "university_name": university.name if university else "",
#                 "department_name": department.name if department else "",
#                 "degree_name": degree.name if degree else "",
#                 "subject_name": subject.name if subject else "",
#                 "tutor_name": tutor.full_name if tutor else "",
#                 "tutor_id": tutor.id if tutor else None,
#                 "avg_rating": avg_rating,
#                 "enrollment_count": enrollment_count,
#                 "days_old": days_old,
#                 "combined_text": processed_text,
#                 "university_id": k.university_id,
#                 "department_id": k.department_id,
#                 "degree_id": k.degree_id,
#                 "academic_year": k.academic_year
#                 # Note: similarity_score is NOT stored in the DataFrame
#             })

#         self.kuppi_df = pd.DataFrame(data)
#         if not self.kuppi_df.empty:
#             self.kuppi_vectors = self.vectorizer.fit_transform(self.kuppi_df["combined_text"])

#     def _get_average_rating(self, kuppi: Kuppi) -> float:
#         reviews = self.db.query(Review).filter(Review.kuppi_id == kuppi.id).all()
#         if not reviews:
#             return 3.0  # neutral default
#         return sum(r.rating for r in reviews) / len(reviews)

#     def _get_enrollment_count(self, kuppi: Kuppi) -> int:
#         return self.db.query(Enrollment).filter(Enrollment.kuppi_id == kuppi.id).count()

#     def build_student_vectors(self):
#         students = self.db.query(Student).all()
#         profiles = []
#         self.student_enrollments = {}

#         for s in students:
#             # Get enrollments, questions, reviews for this student
#             enrollments = self.db.query(Enrollment).filter_by(student_id=s.id).all()
#             questions = self.db.query(Question).filter_by(student_id=s.id).all()
#             reviews = self.db.query(Review).filter_by(student_id=s.id).all()

#             kuppi_ids = set()
#             text_parts = []

#             for e in enrollments:
#                 k = self.db.query(Kuppi).get(e.kuppi_id)
#                 if k:
#                     text_parts.append(f"{k.title} {k.description}")
#                     kuppi_ids.add(k.id)

#             for q in questions:
#                 k = self.db.query(Kuppi).get(q.kuppi_id)
#                 if k:
#                     text_parts.append(f"{k.title} {k.description}")
#                     kuppi_ids.add(k.id)

#             for r in reviews:
#                 k = self.db.query(Kuppi).get(r.kuppi_id)
#                 if k:
#                     text_parts.append(f"{k.title} {k.description}")
#                     kuppi_ids.add(k.id)

#             # If student has no interactions, use their academic info as profile
#             if not text_parts:
#                 # Get degree, department, university names for better matching
#                 degree = self.db.query(Degree).get(s.degree_id) if s.degree_id else None
#                 department = self.db.query(Department).get(s.department_id) if s.department_id else None
#                 university = self.db.query(University).get(s.university_id) if s.university_id else None
                
#                 text_parts = [
#                     f"Year {s.academic_year}" if s.academic_year else "",
#                     degree.name if degree else "",
#                     department.name if department else "",
#                     university.name if university else ""
#                 ]

#             profile_text = " ".join(text_parts)
#             processed_text = self.preprocess(profile_text)

#             profiles.append({
#                 "id": s.id,
#                 "profile_text": processed_text,
#                 "university_id": s.university_id,
#                 "department_id": s.department_id,
#                 "degree_id": s.degree_id,
#                 "academic_year": s.academic_year,
#                 "has_interactions": len(kuppi_ids) > 0
#             })

#             self.student_enrollments[s.id] = kuppi_ids

#         self.student_df = pd.DataFrame(profiles)
#         if not self.student_df.empty and len(self.student_df) > 0:
#             # Only transform if we have text data
#             texts = self.student_df["profile_text"].fillna("").tolist()
#             self.student_vectors = self.vectorizer.transform(texts)

#     def get_recommendations(self, student_id: int, top_n: int = 8):
#         # Always rebuild models to ensure fresh data
#         self.build_kuppi_vectors()
#         self.build_student_vectors()
        
#         # Check if kuppi_df is empty (no approved kuppis)
#         if self.kuppi_df is None or self.kuppi_df.empty:
#             return []
        
#         # Check if student exists in student_df
#         if self.student_df is None or self.student_df.empty:
#             return self._get_academic_based_recommendations(student_id, top_n)
        
#         student_row = self.student_df[self.student_df["id"] == student_id]
#         if student_row.empty:
#             return self._get_academic_based_recommendations(student_id, top_n)

#         # Check if student has any interactions
#         has_interactions = student_row.iloc[0]["has_interactions"]
        
#         # If no interactions, use academic-based recommendations
#         if not has_interactions:
#             return self._get_academic_based_recommendations(student_id, top_n)

#         # Proceed with content-based recommendations for students with interactions
#         idx = student_row.index[0]
#         student_vector = self.student_vectors[idx]
#         enrolled_ids = self.student_enrollments.get(student_id, set())

#         # 1. Content similarity
#         content_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()

#         # 2. Metadata boost
#         metadata_boost = np.ones(len(self.kuppi_df)) * 0.3
#         student = student_row.iloc[0]
#         for i, row in self.kuppi_df.iterrows():
#             score = 0.0
#             if row["university_id"] == student["university_id"]:
#                 score += 0.6
#             if row["department_id"] == student["department_id"]:
#                 score += 0.5
#             if row["degree_id"] == student["degree_id"]:
#                 score += 0.4
#             if row["academic_year"] == student["academic_year"]:
#                 score += 0.35
#             metadata_boost[i] = score

#         # 3. Quality & popularity boost
#         quality_boost = np.array([
#             (row["avg_rating"] / 5.0) * 0.4 + 
#             min(row["enrollment_count"] / 50, 1.0) * 0.3
#             for _, row in self.kuppi_df.iterrows()
#         ])

#         # 4. Recency penalty
#         recency_penalty = np.array([
#             max(0, 1 - (row["days_old"] / 365)) * 0.25
#             for _, row in self.kuppi_df.iterrows()
#         ])

#         # Final combined score
#         final_scores = (
#             content_scores * 0.55 +
#             metadata_boost * 0.25 +
#             quality_boost * 0.15 +
#             recency_penalty * 0.05
#         )

#         top_indices = final_scores.argsort()[::-1]

#         results = []
#         seen_subjects = set()

#         for i in top_indices:
#             kuppi_id = int(self.kuppi_df.iloc[i]["id"])
#             if kuppi_id in enrolled_ids:
#                 continue

#             subject = self.kuppi_df.iloc[i]["subject_name"]
#             if subject in seen_subjects and len(results) > 3:
#                 continue
#             seen_subjects.add(subject)

#             # Create a copy of the row to avoid modifying the DataFrame
#             item = self.kuppi_df.iloc[i].to_dict()
#             item["similarity_score"] = float(final_scores[i])
#             results.append(item)

#             if len(results) >= top_n:
#                 break

#         if len(results) < top_n:
#             cold_results = self._get_academic_based_recommendations(student_id, top_n - len(results))
#             results.extend(cold_results)

#         return results[:top_n]

#     def _get_academic_based_recommendations(self, student_id: int, top_n: int):
#         """Get recommendations based on student's academic profile (university, degree, department, year)"""
#         student = self.db.query(Student).filter(Student.id == student_id).first()
        
#         if not student or self.kuppi_df is None or self.kuppi_df.empty:
#             # Fallback to popular kuppis
#             if self.kuppi_df is not None and not self.kuppi_df.empty:
#                 popular = self.kuppi_df.sort_values("enrollment_count", ascending=False).head(top_n)
#                 results = popular.to_dict(orient="records")
#                 # Add similarity scores
#                 for i, item in enumerate(results):
#                     item["similarity_score"] = max(0.3 - (i * 0.05), 0.1)
#                 return results
#             return []

#         # Score kuppis based on academic match (using a COPY of the DataFrame)
#         kuppi_copy = self.kuppi_df.copy()
#         scores = []
        
#         for _, row in kuppi_copy.iterrows():
#             score = 0.0
            
#             # University match (highest weight)
#             if row["university_id"] == student.university_id:
#                 score += 0.5
            
#             # Degree match
#             if row["degree_id"] == student.degree_id:
#                 score += 0.3
            
#             # Department match
#             if row["department_id"] == student.department_id:
#                 score += 0.15
            
#             # Academic year match
#             if row["academic_year"] == student.academic_year:
#                 score += 0.05
            
#             # Popularity boost (small factor)
#             enrollment_count = row["enrollment_count"] if "enrollment_count" in row else 0
#             popularity_boost = min(enrollment_count / 100, 0.2)
            
#             final_score = score + popularity_boost
#             scores.append(final_score)

#         # Add scores to the copy and sort
#         kuppi_copy["similarity_score"] = scores
#         top_kuppis = kuppi_copy.sort_values("similarity_score", ascending=False).head(top_n)
        
#         results = top_kuppis.to_dict(orient="records")
        
#         # Ensure all results have similarity_score
#         for item in results:
#             if "similarity_score" not in item:
#                 item["similarity_score"] = 0.1
        
#         return results

#     def _get_cold_start_recommendations(self, student_id: int, top_n: int):
#         """Legacy method - now redirects to academic-based recommendations"""
#         return self._get_academic_based_recoSmmendations(student_id, top_n)

#     def refresh_models(self):
#         self.build_kuppi_vectors()
#         self.build_student_vectors()




from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np
import re
from datetime import datetime, timedelta

from .database import (
    User, Student, Enrollment, Review, University,
    Department, Degree, Subject, Tutor, Kuppi, Question
)

class RecommendationEngine:
    def __init__(self, db: Session):
        self.db = db
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=8000,
            ngram_range=(1, 2)
        )
        self.kuppi_df = None
        self.kuppi_vectors = None
        self.student_df = None
        self.student_vectors = None
        self.student_enrollments = {}  # student_id → set of enrolled kuppi_ids
        self.student_interactions = {}  # student_id → dict with interaction details

    def preprocess(self, text: str) -> str:
        """Clean and preprocess text for TF-IDF"""
        if not text or not isinstance(text, str):
            return ""
        text = text.lower()
        text = re.sub(r"[^a-z\s]", "", text)
        return text.strip()

    def build_kuppi_vectors(self):
        """Build TF-IDF vectors for all APPROVED kuppis"""
        kuppis = self.db.query(Kuppi).filter(Kuppi.status == "APPROVED").all()
        if not kuppis:
            self.kuppi_df = pd.DataFrame()
            self.kuppi_vectors = None
            return
        
        data = []
        for k in kuppis:
            # Get related entities
            subject = self.db.query(Subject).filter(Subject.id == k.subject_id).first()
            tutor = self.db.query(User).filter(User.id == k.tutor_id).first()
            university = self.db.query(University).filter(University.id == k.university_id).first()
            department = self.db.query(Department).filter(Department.id == k.department_id).first()
            degree = self.db.query(Degree).filter(Degree.id == k.degree_id).first()
            
            # Enhanced text representation for better content matching
            text_parts = [
                str(k.title or ""),
                str(k.description or ""),
                str(subject.name if subject else ""),
                str(subject.subject_code if subject else ""),
                str(tutor.full_name if tutor else ""),
                str(university.name if university else ""),
                str(department.name if department else ""),
                str(degree.name if degree else ""),
            ]
            
            # Add subject area keywords for better topic matching
            if subject and subject.name:
                # Split subject name into keywords
                text_parts.extend(subject.name.lower().split())
            
            combined_text = " ".join(text_parts)
            processed_text = self.preprocess(combined_text)
            
            # Calculate metrics
            avg_rating = self._get_average_rating(k)
            enrollment_count = self._get_enrollment_count(k)
            days_old = (datetime.utcnow() - k.created_at).days if k.created_at else 9999
            
            data.append({
                "id": k.id,
                "title": k.title,
                "description": k.description,
                "price": float(k.price or 0),
                "university_name": university.name if university else "",
                "university_id": k.university_id,
                "department_name": department.name if department else "",
                "department_id": k.department_id,
                "degree_name": degree.name if degree else "",
                "degree_id": k.degree_id,
                "subject_name": subject.name if subject else "",
                "subject_id": k.subject_id,
                "tutor_name": tutor.full_name if tutor else "",
                "tutor_id": tutor.id if tutor else None,
                "academic_year": k.academic_year,
                "avg_rating": avg_rating,
                "enrollment_count": enrollment_count,
                "days_old": days_old,
                "combined_text": processed_text,
                "image_url": getattr(k, 'image_url', None),
                "created_at": k.created_at
            })
        
        self.kuppi_df = pd.DataFrame(data)
        if not self.kuppi_df.empty:
            # Filter out empty texts
            valid_texts = self.kuppi_df["combined_text"].fillna("").tolist()
            self.kuppi_vectors = self.vectorizer.fit_transform(valid_texts)
            
        print(f"Built vectors for {len(self.kuppi_df)} kuppis")

    def _get_average_rating(self, kuppi: Kuppi) -> float:
        """Get average rating for a kuppi"""
        reviews = self.db.query(Review).filter(Review.kuppi_id == kuppi.id).all()
        if not reviews:
            return 3.0  # neutral default
        return sum(r.rating for r in reviews) / len(reviews)

    def _get_enrollment_count(self, kuppi: Kuppi) -> int:
        """Get number of enrollments for a kuppi"""
        return self.db.query(Enrollment).filter(Enrollment.kuppi_id == kuppi.id).count()

    def build_student_vectors(self):
        """Build student profiles based on their interactions"""
        students = self.db.query(Student).all()
        profiles = []
        self.student_enrollments = {}
        self.student_interactions = {}

        for s in students:
            # Get all interactions for this student
            enrollments = self.db.query(Enrollment).filter_by(student_id=s.id).all()
            questions = self.db.query(Question).filter_by(student_id=s.id).all()
            reviews = self.db.query(Review).filter_by(student_id=s.id).all()

            enrolled_kuppi_ids = set()
            interaction_texts = []
            subject_interests = {}
            tutor_preferences = {}

            # Process enrollments
            for e in enrollments:
                k = self.db.query(Kuppi).filter(Kuppi.id == e.kuppi_id).first()
                if k:
                    enrolled_kuppi_ids.add(k.id)
                    subject = self.db.query(Subject).filter(Subject.id == k.subject_id).first()
                    if subject:
                        subject_interests[subject.name] = subject_interests.get(subject.name, 0) + 1
                    
                    tutor_preferences[k.tutor_id] = tutor_preferences.get(k.tutor_id, 0) + 1
                    
                    # Add kuppi content to interaction text
                    interaction_texts.append(f"{k.title} {k.description}")
                    
                    # Also add subject name multiple times to boost its importance
                    if subject:
                        interaction_texts.extend([subject.name] * 3)

            # Process questions
            for q in questions:
                k = self.db.query(Kuppi).filter(Kuppi.id == q.kuppi_id).first()
                if k:
                    enrolled_kuppi_ids.add(k.id)
                    interaction_texts.append(f"{k.title} {k.description} {q.question}")
                    
                    subject = self.db.query(Subject).filter(Subject.id == k.subject_id).first()
                    if subject:
                        subject_interests[subject.name] = subject_interests.get(subject.name, 0) + 2

            # Process reviews
            for r in reviews:
                k = self.db.query(Kuppi).filter(Kuppi.id == r.kuppi_id).first()
                if k and r.rating >= 4:  # Only highly-rated reviews
                    enrolled_kuppi_ids.add(k.id)
                    interaction_texts.append(f"{k.title} {k.description}")
                    
                    subject = self.db.query(Subject).filter(Subject.id == k.subject_id).first()
                    if subject:
                        subject_interests[subject.name] = subject_interests.get(subject.name, 0) + 2

            # Store enrollment info
            self.student_enrollments[s.id] = enrolled_kuppi_ids
            
            # Get student's academic info
            degree = self.db.query(Degree).filter(Degree.id == s.degree_id).first() if s.degree_id else None
            department = self.db.query(Department).filter(Department.id == s.department_id).first() if s.department_id else None
            university = self.db.query(University).filter(University.id == s.university_id).first() if s.university_id else None

            # Build student profile
            has_interactions = len(interaction_texts) > 0
            
            if has_interactions:
                # For students with history, use their interactions as profile
                profile_text = " ".join(interaction_texts)
                
                # Store interaction summary for later use
                self.student_interactions[s.id] = {
                    'subjects': subject_interests,
                    'tutors': tutor_preferences,
                    'enrollment_count': len(enrollments)
                }
            else:
                # For cold start, use academic info
                profile_parts = [
                    f"year {s.academic_year}" if s.academic_year else "",
                    degree.name if degree else "",
                    department.name if department else "",
                    university.name if university else ""
                ]
                # Add subject names for the student's academic year
                year_subjects = self.db.query(Subject).filter(
                    Subject.academic_year == s.academic_year,
                    Subject.degree_id == s.degree_id
                ).all()
                for subj in year_subjects[:5]:  # Limit to 5 subjects
                    profile_parts.append(subj.name)
                
                profile_text = " ".join(profile_parts)

            processed_text = self.preprocess(profile_text)

            profiles.append({
                "id": s.id,
                "profile_text": processed_text,
                "university_id": s.university_id,
                "department_id": s.department_id,
                "degree_id": s.degree_id,
                "academic_year": s.academic_year,
                "has_interactions": has_interactions
            })

        self.student_df = pd.DataFrame(profiles)
        if not self.student_df.empty and len(self.student_df) > 0:
            texts = self.student_df["profile_text"].fillna("").tolist()
            if any(texts):  # Only transform if we have text
                self.student_vectors = self.vectorizer.transform(texts)
            
        print(f"Built profiles for {len(self.student_df)} students")

    def get_recommendations(self, student_id: int, top_n: int = 8):
        """Get personalized recommendations for a student"""
        # Always rebuild models for fresh data
        self.build_kuppi_vectors()
        self.build_student_vectors()
        
        # Check if we have any kuppis
        if self.kuppi_df is None or self.kuppi_df.empty:
            print("No approved kuppis found")
            return []
        
        # Get student info
        student = self.db.query(Student).filter(Student.id == student_id).first()
        if not student:
            print(f"Student {student_id} not found")
            return self._get_popular_kuppis(top_n)
        
        print(f"\n--- Getting recommendations for Student ID: {student_id} (Year {student.academic_year}) ---")
        
        # Get enrolled kuppis to exclude
        enrolled_ids = self.student_enrollments.get(student_id, set())
        print(f"Enrolled in {len(enrolled_ids)} kuppis: {enrolled_ids}")
        
        # Check if student has interactions
        has_interactions = False
        if self.student_df is not None and not self.student_df.empty:
            student_row = self.student_df[self.student_df["id"] == student_id]
            if not student_row.empty:
                has_interactions = student_row.iloc[0]["has_interactions"]
        
        print(f"Student has interactions: {has_interactions}")
        
        if has_interactions:
            # Use content-based recommendations for students with history
            recommendations = self._get_content_based_recommendations(
                student_id, enrolled_ids, top_n
            )
        else:
            # Use academic-based recommendations for cold start
            recommendations = self._get_academic_based_recommendations(
                student_id, enrolled_ids, top_n
            )
        
        # Filter out any enrolled kuppis just in case
        recommendations = [r for r in recommendations if r["id"] not in enrolled_ids]
        
        # Ensure we have enough recommendations
        if len(recommendations) < top_n:
            print(f"Only got {len(recommendations)} recommendations, adding popular kuppis")
            popular = self._get_popular_kuppis(top_n - len(recommendations))
            # Filter out duplicates and enrolled
            popular = [p for p in popular if p["id"] not in enrolled_ids 
                      and p["id"] not in [r["id"] for r in recommendations]]
            recommendations.extend(popular)
        
        return recommendations[:top_n]

    def _get_content_based_recommendations(self, student_id: int, enrolled_ids: set, top_n: int):
        """Get recommendations based on content similarity for students with history"""
        if self.kuppi_df is None or self.kuppi_df.empty:
            return []
        
        # Get student vector
        student_idx = self.student_df[self.student_df["id"] == student_id].index
        if len(student_idx) == 0:
            return self._get_academic_based_recommendations(student_id, enrolled_ids, top_n)
        
        student_vector = self.student_vectors[student_idx[0]]
        
        # Calculate content similarity
        content_scores = cosine_similarity(student_vector, self.kuppi_vectors).flatten()
        
        # Get student's academic info for boosting
        student = self.db.query(Student).filter(Student.id == student_id).first()
        
        # Calculate final scores
        final_scores = []
        for i, row in self.kuppi_df.iterrows():
            if row["id"] in enrolled_ids:
                final_scores.append(-1)  # Exclude enrolled
                continue
            
            score = content_scores[i] * 0.6  # Base content similarity
            
            # Academic year boost (prefer same year or adjacent years)
            year_diff = abs(row["academic_year"] - student.academic_year)
            if year_diff == 0:
                score += 0.25
            elif year_diff == 1:
                score += 0.15
            elif year_diff == 2:
                score += 0.05
            
            # University boost
            if row["university_id"] == student.university_id:
                score += 0.15
            
            # Degree boost
            if row["degree_id"] == student.degree_id:
                score += 0.1
            
            # Quality boost (ratings and popularity)
            quality_boost = (row["avg_rating"] / 5.0) * 0.1
            quality_boost += min(row["enrollment_count"] / 100, 0.1)
            score += quality_boost
            
            final_scores.append(score)
        
        # Sort by score
        top_indices = np.argsort(final_scores)[::-1]
        
        recommendations = []
        seen_subjects = set()
        
        for i in top_indices:
            if final_scores[i] <= 0:
                continue
                
            kuppi_id = int(self.kuppi_df.iloc[i]["id"])
            
            # Limit to 2 per subject for diversity
            subject = self.kuppi_df.iloc[i]["subject_name"]
            if subject in seen_subjects and len([r for r in recommendations if r.get("subject_name") == subject]) >= 2:
                continue
            
            item = self.kuppi_df.iloc[i].to_dict()
            item["similarity_score"] = float(final_scores[i])
            recommendations.append(item)
            seen_subjects.add(subject)
            
            if len(recommendations) >= top_n:
                break
        
        return recommendations

    def _get_academic_based_recommendations(self, student_id: int, enrolled_ids: set, top_n: int):
        """Get recommendations based on academic profile (for cold start)"""
        if self.kuppi_df is None or self.kuppi_df.empty:
            return []
        
        student = self.db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return self._get_popular_kuppis(top_n)
        
        print(f"Academic-based recommendations for Year {student.academic_year} student")
        
        # Score kuppis based on academic match
        recommendations = []
        
        for _, row in self.kuppi_df.iterrows():
            if row["id"] in enrolled_ids:
                continue
            
            score = 0.0
            
            # Academic year match (highest priority)
            if row["academic_year"] == student.academic_year:
                score += 0.5
            elif abs(row["academic_year"] - student.academic_year) == 1:
                score += 0.3
            elif abs(row["academic_year"] - student.academic_year) == 2:
                score += 0.1
            
            # University match
            if row["university_id"] == student.university_id:
                score += 0.2
            
            # Degree match
            if row["degree_id"] == student.degree_id:
                score += 0.15
            
            # Department match
            if row["department_id"] == student.department_id:
                score += 0.1
            
            # Popularity boost
            popularity_boost = min(row["enrollment_count"] / 100, 0.15)
            score += popularity_boost
            
            # Only include if minimum relevance
            if score > 0.3:
                item = row.to_dict()
                item["similarity_score"] = float(score)
                recommendations.append(item)
        
        # Sort by score
        recommendations.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        # If not enough recommendations, add some popular ones
        if len(recommendations) < top_n:
            popular = self._get_popular_kuppis(top_n - len(recommendations))
            popular = [p for p in popular if p["id"] not in [r["id"] for r in recommendations]]
            recommendations.extend(popular)
        
        return recommendations[:top_n]

    def _get_popular_kuppis(self, limit: int = 5):
        """Get popular kuppis as fallback"""
        if self.kuppi_df is None or self.kuppi_df.empty:
            return []
        
        # Sort by enrollment count and rating
        popular = self.kuppi_df.copy()
        popular["popularity_score"] = (
            popular["enrollment_count"] * 0.7 + 
            popular["avg_rating"] * 10  # Convert rating to comparable scale
        )
        popular = popular.sort_values("popularity_score", ascending=False)
        
        results = []
        for _, row in popular.head(limit).iterrows():
            item = row.to_dict()
            item["similarity_score"] = 0.1  # Low base score for popular
            results.append(item)
        
        return results

    def refresh_models(self):
        """Refresh all models"""
        self.build_kuppi_vectors()
        self.build_student_vectors()