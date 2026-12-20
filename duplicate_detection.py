from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def find_similar_complaints(new_complaint, old_complaints):

    if not old_complaints:
        return []

    all_complaints = old_complaints + [new_complaint]

    vectorizer = TfidfVectorizer(stop_words='english')

    tfidf_matrix = vectorizer.fit_transform(all_complaints)

    similarity = cosine_similarity(
        tfidf_matrix[-1],
        tfidf_matrix[:-1]
    )

    similar_complaints = []

    for i, score in enumerate(similarity[0]):

        if score >= 0.30:
            similar_complaints.append({
                "complaint": old_complaints[i],
                "similarity": round(score * 100, 2)
            })

    return similar_complaints