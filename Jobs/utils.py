def parse_skills(value):
    if not value:
        return []
    return [s.strip().lower() for s in value.split(",") if s.strip()]


def calculate_match_score(candidate_skills, required_skills):
    c = set(parse_skills(candidate_skills))
    r = set(parse_skills(required_skills))
    if not r:
        return 100.0
    return round((len(c & r) / len(r)) * 100, 2)